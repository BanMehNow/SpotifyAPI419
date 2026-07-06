import os

from dotenv import load_dotenv
from fastapi import FastAPI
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