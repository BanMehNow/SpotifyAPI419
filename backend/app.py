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


client_id = os.getenv("SPOTIFY_CLIENT_ID")
redirect_uri = os.getenv("SPOTIFY_REDIRECT_URI")


@app.get("/")
def home():
    return {"message": "Backend is running"}


@app.get("/login")
def login():
    spotify_url = "https://accounts.spotify.com/authorize"

    print("Redirect URI:", redirect_uri)

    params = {
        "client_id": client_id,
        "response_type": "code",
        "redirect_uri": redirect_uri,
        "scope": "user-top-read",
    }

    login_url = spotify_url + "?" + urlencode(params)

    return RedirectResponse(login_url)