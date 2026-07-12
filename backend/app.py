import os
import requests
import json
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from urllib.parse import urlencode
from models import ArtistTags, CleanTrack, GenreCount
from database import create_database, insert_clean_tracks, get_clean_tracks, get_genre_counts
from pathlib import Path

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

@app.get("/lastfm/artist-tags", response_model=ArtistTags)
def get_lastfm_artist_tags(artist: str):
    response = requests.get(
        "https://ws.audioscrobbler.com/2.0/",
        params={
            "method": "artist.gettoptags",
            "artist": artist,
            "api_key": lfmApi,
            "format": "json"
        }
    )

    data = response.json()

    tags = []

    if "toptags" in data:
        if "tag" in data["toptags"]:
            for i in range(len(data["toptags"]["tag"])):
                tag = data["toptags"]["tag"][i]

                if i < 5:
                    tags.append(tag["name"])

    return {
        "artist": artist,
        "tags": tags
    }

@app.post("/tracks/store")
def store_tracks(tracks: list[CleanTrack]):
    insert_clean_tracks(tracks)

    return {
        "message": "Tracks stored",
        "count": len(tracks)
    }

@app.get("/charts/genre-counts", response_model=list[GenreCount])
def get_genre_count_chart_data():
    genre_counts = get_genre_counts()

    return genre_counts

@app.get("/tracks/stored", response_model=list[CleanTrack])
def get_stored_tracks():
    tracks = get_clean_tracks()

    return tracks
    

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