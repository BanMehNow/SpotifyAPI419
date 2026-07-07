import { useEffect, useState } from "react";
import "./App.css";

function App() {
  const [accessToken, setAccessToken] = useState("");
  const [artistText, setArtistText] = useState("");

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