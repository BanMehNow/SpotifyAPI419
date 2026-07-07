import os
import requests
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from urllib.parse import urlencode


load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

spotifyClientId = os.getenv("SPOTIFY_CLIENT_ID")
spotifyRedirectUri = os.getenv("SPOTIFY_REDIRECT_URI")
frontendUri = os.getenv("FRONTEND_URI", "http://localhost:5173")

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