import { useEffect, useState } from "react";
import "./App.css";

function App() {
  const [accessToken, setAccessToken] = useState("");
  const [artistText, setArtistText] = useState("");
  const [trackYearText, setTrackYearText] = useState("");

  useEffect(() => {
    const urlHash = window.location.hash;

    if (urlHash.startsWith("#access_token=")) {
      const token = urlHash.replace("#access_token=", "");
      setAccessToken(token);
    }
  }, []);

  function loginWithSpotify() {
    window.location.href = "http://127.0.0.1:8000/login";
  }

  async function getShortTermArtists() {
    const response = await fetch("https://api.spotify.com/v1/me/top/artists?limit=50&time_range=short_term", {
      headers: {
        Authorization: "Bearer " + accessToken,
      },
    });

    const data = await response.json();

    let artistNames = "";

    for (let i = 0; i < data.items.length; i++) {
      artistNames = artistNames + data.items[i].name + "\n";
    }

    setArtistText(artistNames);
  }

  async function getTopTracksWithYears() {
    setTrackYearText("Loading...");

    const response = await fetch("https://api.spotify.com/v1/me/top/tracks?limit=50&time_range=short_term", {
      headers: {
        Authorization: "Bearer " + accessToken,
      },
    });

    const data = await response.json();

    let trackText = "";

    for (let i = 0; i < data.items.length; i++) {
      let trackName = data.items[i].name;
      let albumDate = data.items[i].album.release_date;
      let year = albumDate.substring(0, 4);

      trackText = trackText + trackName + " - " + year + "\n";
    }

    setTrackYearText(trackText);
  }

  let pageContent;

  if (accessToken === "") {
    pageContent = (
      <button onClick={loginWithSpotify}>
        Login with Spotify
      </button>
    );
  } else {
    pageContent = (
      <div>
        <p>Spotify login successful.</p>

        <button onClick={getShortTermArtists}>
          Get Short Term Artists
        </button>

        <pre>{artistText}</pre>

        <button onClick={getTopTracksWithYears}>
          Get Top Tracks With Years
        </button>

        <pre>{trackYearText}</pre>
      </div>
    );
  }

  return (
    <main>
      <h1>Spotify API Visualiser</h1>

      {pageContent}
    </main>
  );
}

export default App;