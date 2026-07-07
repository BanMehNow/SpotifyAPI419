import { useEffect, useState } from "react";
import "./App.css";

function App() {
  const [accessToken, setAccessToken] = useState("");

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

  let pageContent;

  if (accessToken === "") {
    pageContent = (
      <button onClick={loginWithSpotify}>
        Login with Spotify
      </button>
    );
  } else {
    pageContent = (
      <p>Spotify login successful.</p>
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