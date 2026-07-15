import os
import requests
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode
from models import  CleanTrack,  ImportTracksRequest
from database import create_database, insert_clean_tracks, get_clean_tracks

app = FastAPI()

create_database()

load_dotenv()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

spotifyClientId = os.getenv("SPOTIFY_CLIENT_ID")
spotifyRedirectUri = os.getenv("SPOTIFY_REDIRECT_URI")
frontendUri = os.getenv("FRONTEND_URI", "http://localhost:5173")
lfmApi = os.getenv("LASTFM_API_KEY")
lfmUsername = os.getenv("LASTFM_USERNAME")

@app.get("/")
def checkBackendStatus():
    return {"message": "Backend is running"}

@app.get("/login")
def redirectToSpotifyLogin():
    spotifyAuthorisationUrl = "https://accounts.spotify.com/authorize"

    spotifyLoginParams = {
        "client_id": spotifyClientId,
        "response_type": "code",
        "redirect_uri": spotifyRedirectUri,
        "scope": "user-top-read",
    }

    spotifyLoginUrl = spotifyAuthorisationUrl + "?" + urlencode(spotifyLoginParams)

    return RedirectResponse(spotifyLoginUrl)

@app.get("/callback")
def spotifyCallback(code: str):
    tokenResponse = requests.post(
        "https://accounts.spotify.com/api/token",
        data={
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": spotifyRedirectUri,
            "client_id": spotifyClientId,
            "client_secret": os.getenv("SPOTIFY_CLIENT_SECRET"),
        },
    )
    if not tokenResponse.ok:
        raise HTTPException(status_code=400, detail="Spotify token exchange failed")

    accessToken = tokenResponse.json()["access_token"]

    callbackParams = {"access_token": accessToken}
    frontendRedirectUrl = frontendUri + "/#" + urlencode(callbackParams)

    return RedirectResponse(frontendRedirectUrl)

@app.post("/tracks/import")
def import_tracks(request: ImportTracksRequest):
    spotify_url = (
        "https://api.spotify.com/v1/me/top/tracks"
        + "?limit="
        + str(request.limit)
        + "&time_range="
        + request.time_range
    )

    spotify_headers = {
        "Authorization": "Bearer " + request.access_token
    }

    spotify_response = requests.get(spotify_url, headers=spotify_headers)
    spotify_data = spotify_response.json()

    if not spotify_response.ok:
        raise HTTPException(status_code=400, detail=spotify_data)

    if "items" not in spotify_data:
        raise HTTPException(status_code=400, detail=spotify_data)

    clean_tracks = []

    for track_index in range(len(spotify_data["items"])):
        spotify_track = spotify_data["items"][track_index]

        track_name = spotify_track["name"]
        artist_name = spotify_track["artists"][0]["name"]
        release_date = spotify_track["album"]["release_date"]
        release_year = int(release_date[0:4])

        lastfm_url = "https://ws.audioscrobbler.com/2.0/"

        lastfm_params = {
            "method": "artist.gettoptags",
            "artist": artist_name,
            "api_key": lfmApi,
            "format": "json"
        }

        lastfm_response = requests.get(lastfm_url, params=lastfm_params)
        lastfm_data = lastfm_response.json()

        tags = []

        if "toptags" in lastfm_data:
            if "tag" in lastfm_data["toptags"]:
                tag_list = lastfm_data["toptags"]["tag"]

                for tag_index in range(len(tag_list)):
                    if tag_index < 5:
                        tags.append(tag_list[tag_index]["name"])

        clean_track = CleanTrack(
            track_name=track_name,
            artist_name=artist_name,
            release_year=release_year,
            tags=tags
        )

        clean_tracks.append(clean_track)

    insert_clean_tracks(clean_tracks)

    return {
        "message": "Tracks imported",
        "count": len(clean_tracks),
        "tracks": clean_tracks
    }

@app.get("/tracks", response_model=list[CleanTrack])
def get_tracks():
    tracks = get_clean_tracks()
    return tracks

@app.get("/listening-days")
def get_listening_days():
    if lfmUsername is None:
         raise HTTPException(status_code=400, detail="Last.fm username missing")

    today = datetime.now(timezone.utc).date()

    last_seven_days_start = today - timedelta(days=6)
    last_seven_days_end = today + timedelta(days=1)

    previous_seven_days_start = today - timedelta(days=13)
    previous_seven_days_end = today - timedelta(days=6)

    last_seven_days = getListeningDaysForRange(
        last_seven_days_start,
        last_seven_days_end
    )

    previous_seven_days = getListeningDaysForRange(
        previous_seven_days_start,
        previous_seven_days_end
    )

    return {
        "last_7_days": last_seven_days,
        "previous_7_days": previous_seven_days
    }


def getListeningDaysForRange(start_date, end_date):
    start_datetime = datetime.combine(
        start_date,
        datetime.min.time(),
        tzinfo=timezone.utc
    )

    end_datetime = datetime.combine(
        end_date,
        datetime.min.time(),
        tzinfo=timezone.utc
    )

    start_timestamp = int(start_datetime.timestamp())
    end_timestamp = int(end_datetime.timestamp())

    lastfm_response = requests.get(
        "https://ws.audioscrobbler.com/2.0/",
        params={
            "method": "user.getrecenttracks",
            "user": lfmUsername,
            "api_key": lfmApi,
            "format": "json",
            "from": start_timestamp,
            "to": end_timestamp,
            "limit": 200
        }
    )

    lastfm_data = lastfm_response.json()

    if not lastfm_response.ok:
        raise HTTPException(status_code=400, detail=lastfm_data)

    if "recenttracks" not in lastfm_data:
        raise HTTPException(status_code=400, detail=lastfm_data)

    day_counts = {}

    current_date = start_date

    while current_date < end_date:
        day_counts[str(current_date)] = 0
        current_date = current_date + timedelta(days=1)

    recent_tracks = lastfm_data["recenttracks"]["track"]

    if isinstance(recent_tracks, dict):
        recent_tracks = [recent_tracks]

    for track_index in range(len(recent_tracks)):
        recent_track = recent_tracks[track_index]

        if "date" in recent_track:
            if "uts" in recent_track["date"]:
                played_timestamp = int(recent_track["date"]["uts"])
                played_datetime = datetime.fromtimestamp(
                    played_timestamp,
                    timezone.utc
                )
                played_date = str(played_datetime.date())

                if played_date in day_counts:
                    day_counts[played_date] = day_counts[played_date] + 1

    listening_days = []

    for day in day_counts:
        listening_days.append({
            "date": day,
            "plays": day_counts[day]
        })

    return listening_days

# @app.get("/lastfm/artist-tags", response_model=ArtistTags)
# def get_lastfm_artist_tags(artist: str):
#     response = requests.get(
#         "https://ws.audioscrobbler.com/2.0/",
#         params={
#             "method": "artist.gettoptags",
#             "artist": artist,
#             "api_key": lfmApi,
#             "format": "json"
#         }
#     )

#     data = response.json()

#     tags = []

#     if "toptags" in data:
#         if "tag" in data["toptags"]:
#             for i in range(len(data["toptags"]["tag"])):
#                 tag = data["toptags"]["tag"][i]

#                 if i < 5:
#                     tags.append(tag["name"])

#     return {
#         "artist": artist,
#         "tags": tags
#     }

# @app.post("/tracks/store")
# def store_tracks(tracks: list[CleanTrack]):
#     insert_clean_tracks(tracks)

#     return {
#         "message": "Tracks stored",
#         "count": len(tracks)
#     }

# @app.get("/charts/genre-counts", response_model=list[GenreCount])
# def get_genre_count_chart_data():
#     genre_counts = get_genre_counts()

#     return genre_counts

# @app.get("/tracks/stored", response_model=list[CleanTrack])
# def get_stored_tracks():
#     tracks = get_clean_tracks()

#     return tracks