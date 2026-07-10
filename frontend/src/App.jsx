import { useEffect, useState } from "react";
import "./App.css";

function App() {
  const [accessToken, setAccessToken] = useState("");
  const [artistText, setArtistText] = useState("");
  const [trackYearText, setTrackYearText] = useState("");

  useEffect(() => {
    const urlHash = window.location.hash;

if (urlHash.startsWith("#access_token=")) {
  let tokenPart = urlHash.split("&")[0];
  let token = tokenPart.replace("#access_token=", "");
  setAccessToken(token);
}
  }, []);

  function loginWithSpotify() {
    window.location.href = "http://127.0.0.1:8000/login";
  }

  async function getShortTermArtists() {
  setArtistText("Loading artists...");

  const response = await fetch("https://api.spotify.com/v1/me/top/artists?limit=50&time_range=short_term", {
    headers: {
      Authorization: "Bearer " + accessToken,
    },
  });

  const data = await response.json();

  if (data.items === undefined) {
    setArtistText("Could not get artists.\n\n" + JSON.stringify(data, null, 2));
    return;
  }

  let artistNames = "";

  for (let i = 0; i < data.items.length; i++) {
    artistNames = artistNames + data.items[i].name + "\n";
  }

  setArtistText(artistNames);
}

  async function getTopTracksWithYears() {
    setTrackYearText("Loading...");

    const response = await fetch("https://api.spotify.com/v1/me/top/tracks?limit=10&time_range=short_term", {
      headers: {
        Authorization: "Bearer " + accessToken,
      },
    });

    const data = await response.json();

    let trackText = "";

    for (let i = 0; i < data.items.length; i++) {
      let trackName = data.items[i].name;
      let artistName = data.items[i].artists[0].name;
      let albumDate = data.items[i].album.release_date;
      let year = albumDate.substring(0, 4);

      const tagResponse = await fetch("http://127.0.0.1:8000/lastfm/artist-tags?artist=" + encodeURIComponent(artistName));

      const tagData = await tagResponse.json();

      let genreText = "";

      if (tagData.tags === undefined) {
        genreText = "Unknown genre";
      } else if (tagData.tags.length === 0) {
        genreText = "Unknown genre";
      } else {
        for (let j = 0; j < tagData.tags.length; j++) {
          genreText = genreText + tagData.tags[j];

          if (j < tagData.tags.length - 1) {
            genreText = genreText + ", ";
          }
        }
      }

      trackText = trackText + trackName + " - " + artistName + " - " + year + " - " + genreText + "\n";

      setTrackYearText(trackText);
    }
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
          Get Top Tracks With Years + Genres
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