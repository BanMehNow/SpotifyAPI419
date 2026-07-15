import { useEffect, useState } from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  PieChart,
  Pie,
  Cell,
  LineChart,
  Line,
} from "recharts";
import "./App.css";

function App() {
  const [accessToken, setAccessToken] = useState("");
  const [storedTrackText, setStoredTrackText] = useState("");
  const [importText, setImportText] = useState("");
  const [yearPieData, setYearPieData] = useState([]);
  const [selectedYear, setSelectedYear] = useState(null);
  const [barChoice, setBarChoice] = useState("genres");
  const [barChartData, setBarChartData] = useState([]);
  const [barChartTitle, setBarChartTitle] = useState("");
  const [selectedListeningRange, setSelectedListeningRange] =
    useState("last_7_days");
  const [lastSevenDaysData, setLastSevenDaysData] = useState([]);
  const [previousSevenDaysData, setPreviousSevenDaysData] = useState([]);
  const [listeningLineChartData, setListeningLineChartData] = useState([]);
  const [listeningLineChartTitle, setListeningLineChartTitle] = useState("");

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

  async function importTracks() {
    setImportText("Importing tracks...");

    const response = await fetch("http://127.0.0.1:8000/tracks/import", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        access_token: accessToken,
        limit: 50,
        time_range: "short_term",
      }),
    });

    const data = await response.json();

    if (data.count === undefined) {
      setImportText("Import failed.\n\n" + JSON.stringify(data, null, 2));
      return;
    }

    setImportText("Imported " + data.count + " tracks into the database.");

    getStoredTracks();
  }

  async function getStoredTracks() {
    const response = await fetch("http://127.0.0.1:8000/tracks");

    const data = await response.json();

    let outputText = "";

    for (let i = 0; i < data.length; i++) {
      outputText = outputText + data[i].track_name + " - ";
      outputText = outputText + data[i].artist_name + " - ";
      outputText = outputText + data[i].release_year + " - ";

      for (let j = 0; j < data[i].tags.length; j++) {
        outputText = outputText + data[i].tags[j];

        if (j < data[i].tags.length - 1) {
          outputText = outputText + ", ";
        }
      }

      outputText = outputText + "\n";
    }

    setStoredTrackText(outputText);
  }

  async function getYearPieChart() {
    const response = await fetch("http://127.0.0.1:8000/tracks");

    const tracks = await response.json();

    let yearCounts = {};

    for (let i = 0; i < tracks.length; i++) {
      let year = tracks[i].release_year;

      if (yearCounts[year] === undefined) {
        yearCounts[year] = 1;
      } else {
        yearCounts[year] = yearCounts[year] + 1;
      }
    }

    let chartData = [];

    for (let year in yearCounts) {
      chartData.push({
        year: year,
        count: yearCounts[year],
      });
    }

    setYearPieData(chartData);
  }

  let pageContent;

  async function getBarChart() {
    const response = await fetch("http://127.0.0.1:8000/tracks");

    const tracks = await response.json();

    let counts = {};

    for (let i = 0; i < tracks.length; i++) {
      if (String(tracks[i].release_year) !== String(selectedYear)) {
        continue;
      }

      if (barChoice === "artists") {
        let itemName = tracks[i].artist_name;

        if (counts[itemName] === undefined) {
          counts[itemName] = 1;
        } else {
          counts[itemName] = counts[itemName] + 1;
        }
      }

      if (barChoice === "genres") {
        for (let j = 0; j < tracks[i].tags.length; j++) {
          let tag = tracks[i].tags[j];

          if (counts[tag] === undefined) {
            counts[tag] = 1;
          } else {
            counts[tag] = counts[tag] + 1;
          }
        }
      }
    }

    let chartData = [];

    for (let item in counts) {
      chartData.push({
        name: item,
        count: counts[item],
      });
    }

    setBarChartData(chartData);
  }

  async function getListeningDays() {
    const response = await fetch("http://127.0.0.1:8000/listening-days");

    const listeningData = await response.json();

    setLastSevenDaysData(listeningData.last_7_days);
    setPreviousSevenDaysData(listeningData.previous_7_days);

    if (selectedListeningRange === "last_7_days") {
      setListeningLineChartData(listeningData.last_7_days);
      setListeningLineChartTitle("Listening Activity - Last 7 Days");
    }

    if (selectedListeningRange === "previous_7_days") {
      setListeningLineChartData(listeningData.previous_7_days);
      setListeningLineChartTitle("Listening Activity - Previous 7 Days");
    }
  }

  function changeListeningRange(event) {
    let selectedRange = event.target.value;

    setSelectedListeningRange(selectedRange);

    if (selectedRange === "last_7_days") {
      setListeningLineChartData(lastSevenDaysData);
      setListeningLineChartTitle("Listening Activity - Last 7 Days");
    }

    if (selectedRange === "previous_7_days") {
      setListeningLineChartData(previousSevenDaysData);
      setListeningLineChartTitle("Listening Activity - Previous 7 Days");
    }
  }

  if (accessToken === "") {
    pageContent = (
      <button onClick={loginWithSpotify}>Login with Spotify</button>
    );
  } else {
    pageContent = (
      <div>
        <p>Spotify login successful.</p>

        <button onClick={importTracks}>Import Tracks Into Database</button>
        <pre>{importText}</pre>
        <button onClick={getStoredTracks}>Show Stored Tracks</button>
        <pre>{storedTrackText}</pre>

        <div>
          <button onClick={getYearPieChart}>Show Release Year Pie Chart</button>

          {yearPieData.length > 0 && (
            <div>
              <h2>Songs by Release Year</h2>

              <PieChart width={700} height={560}>
                <Pie
                  data={yearPieData}
                  dataKey="count"
                  nameKey="year"
                  cx="50%"
                  cy="55%"
                  outerRadius={150}
                  label
                  onClick={(data) => setSelectedYear(data.year)}
                />

                <Tooltip />

                <Legend verticalAlign="bottom" height={100} />
              </PieChart>
            </div>
          )}
        </div>
        <div>
          <p>Selected year: {selectedYear}</p>
          <h2>Choice Bar Chart</h2>

          <select
            value={barChoice}
            onChange={(event) => setBarChoice(event.target.value)}
          >
            <option value="artists">Artists</option>
            <option value="genres">Genres</option>
          </select>

          <button onClick={getBarChart}>Show Bar Chart</button>

          {barChartData.length > 0 && (
            <div>
              <h2>{barChartTitle}</h2>

              <BarChart
                width={800}
                height={400}
                data={barChartData}
                layout="vertical"
              >
                <XAxis type="number" />
                <YAxis dataKey="name" type="category" width={160} />
                <Tooltip />
                <Legend />
                <Bar dataKey="count" fill="#8884d8" />
              </BarChart>
            </div>
          )}
        </div>
        <div>
          <h2>Listening Activity Line Chart</h2>

          <select
            value={selectedListeningRange}
            onChange={changeListeningRange}
          >
            <option value="last_7_days">Last 7 Days</option>
            <option value="previous_7_days">Previous 7 Days</option>
          </select>

          <button onClick={getListeningDays}>Load Listening Days</button>

          {listeningLineChartData.length > 0 && (
            <div>
              <h2>{listeningLineChartTitle}</h2>

              <LineChart width={800} height={400} data={listeningLineChartData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Line type="monotone" dataKey="plays" stroke="#8884d8" />
              </LineChart>
            </div>
          )}
        </div>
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

// Old code that is no longer needed:
{
  /* <button onClick={getShortTermArtists}>Get Short Term Artists</button>

        <pre>{artistText}</pre>

        <button onClick={getTopTracksWithYears}>
          Get Top Tracks With Years + Genres
        </button> */
}
{
  /* <pre>{trackYearText}</pre> */
}
// async function getGenreCounts() {
//   const response = await fetch("http://127.0.0.1:8000/charts/genre-counts");

//   const data = await response.json();

//   let outputText = "";
//   let chartData = [];

//   for (let i = 0; i < data.length; i++) {
//     outputText = outputText + data[i].genre + ": " + data[i].count + "\n";

//     chartData.push({
//       genre: data[i].genre,
//       count: data[i].count,
//     });
//   }

//   setGenreCountText(outputText);
//   setGenreChartData(chartData);
// }

// async function getShortTermArtists() {
//   setArtistText("Loading artists...");

//   const response = await fetch(
//     "https://api.spotify.com/v1/me/top/artists?limit=50&time_range=short_term",
//     {
//       headers: {
//         Authorization: "Bearer " + accessToken,
//       },
//     },
//   );

//   const data = await response.json();

//   if (data.items === undefined) {
//     setArtistText(
//       "Could not get artists.\n\n" + JSON.stringify(data, null, 2),
//     );
//     return;
//   }

//   let artistNames = "";

//   for (let i = 0; i < data.items.length; i++) {
//     artistNames = artistNames + data.items[i].name + "\n";
//   }

//   setArtistText(artistNames);
// }

// async function getTopTracksWithYears() {
//   setTrackYearText("Loading...");

//   const response = await fetch(
//     "https://api.spotify.com/v1/me/top/tracks?limit=50&time_range=short_term",
//     {
//       headers: {
//         Authorization: "Bearer " + accessToken,
//       },
//     },
//   );

//   const data = await response.json();

//   let trackText = "";
//   let cleanTracks = [];

//   for (let i = 0; i < data.items.length; i++) {
//     let trackName = data.items[i].name;
//     let artistName = data.items[i].artists[0].name;
//     let albumDate = data.items[i].album.release_date;
//     let year = albumDate.substring(0, 4);

//     const tagResponse = await fetch(
//       "http://127.0.0.1:8000/lastfm/artist-tags?artist=" +
//         encodeURIComponent(artistName),
//     );

//     const tagData = await tagResponse.json();

//     let tags = [];

//     if (tagData.tags !== undefined) {
//       tags = tagData.tags;
//     }

//     let genreText = "";

//     if (tags.length === 0) {
//       genreText = "Unknown genre";
//     } else {
//       for (let j = 0; j < tags.length; j++) {
//         genreText = genreText + tags[j];

//         if (j < tags.length - 1) {
//           genreText = genreText + ", ";
//         }
//       }
//     }

//     let cleanTrack = {
//       track_name: trackName,
//       artist_name: artistName,
//       release_year: Number(year),
//       tags: tags,
//     };

//     cleanTracks.push(cleanTrack);

//     trackText =
//       trackText +
//       trackName +
//       " - " +
//       artistName +
//       " - " +
//       year +
//       " - " +
//       genreText +
//       "\n";

//     await fetch("http://127.0.0.1:8000/tracks/store", {
//       method: "POST",
//       headers: {
//         "Content-Type": "application/json",
//       },
//       body: JSON.stringify(cleanTracks),
//     });

//     setTrackYearText(trackText);
//     getStoredTracks();
//   }
// }
// const [artistText, setArtistText] = useState("");
// const [trackYearText, setTrackYearText] = useState("");
// const [genreCountText, setGenreCountText] = useState("");
// const [genreChartData, setGenreChartData] = useState([]);
