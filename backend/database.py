import sqlite3


DB_NAME = "music_data.db"


def create_database():
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tracks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            track_name TEXT NOT NULL,
            artist_name TEXT NOT NULL,
            release_year INTEGER NOT NULL,
            UNIQUE(track_name, artist_name, release_year)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS track_tags (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            track_id INTEGER NOT NULL,
            tag TEXT NOT NULL,
            UNIQUE(track_id, tag),
            FOREIGN KEY(track_id) REFERENCES tracks(id)
        )
    """)

    connection.commit()
    connection.close()


def insert_clean_tracks(tracks):
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    for i in range(len(tracks)):
        track = tracks[i]

        # UNIQUE constraints + INSERT OR IGNORE make re-imports idempotent,
        # so refreshing doesn't duplicate tracks already in the database
        cursor.execute("""
            INSERT OR IGNORE INTO tracks (track_name, artist_name, release_year)
            VALUES (?, ?, ?)
        """, (track.track_name, track.artist_name, track.release_year))

        cursor.execute("""
            SELECT id FROM tracks
            WHERE track_name = ? AND artist_name = ? AND release_year = ?
        """, (track.track_name, track.artist_name, track.release_year))

        track_id = cursor.fetchone()[0]

        for j in range(len(track.tags)):
            tag = track.tags[j]

            cursor.execute("""
                INSERT OR IGNORE INTO track_tags (track_id, tag)
                VALUES (?, ?)
            """, (track_id, tag))

    connection.commit()
    connection.close()


def get_clean_tracks():
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, track_name, artist_name, release_year
        FROM tracks
    """)

    track_rows = cursor.fetchall()

    clean_tracks = []

    for i in range(len(track_rows)):
        track_id = track_rows[i][0]
        track_name = track_rows[i][1]
        artist_name = track_rows[i][2]
        release_year = track_rows[i][3]

        cursor.execute("""
            SELECT tag FROM track_tags
            WHERE track_id = ?
        """, (track_id,))

        tag_rows = cursor.fetchall()

        tags = []

        for j in range(len(tag_rows)):
            tags.append(tag_rows[j][0])

        clean_tracks.append({
            "track_name": track_name,
            "artist_name": artist_name,
            "release_year": release_year,
            "tags": tags
        })

    connection.close()

    return clean_tracks


def get_genre_counts():
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT tag, COUNT(*)
        FROM track_tags
        GROUP BY tag
        ORDER BY COUNT(*) DESC
    """)

    rows = cursor.fetchall()

    genre_counts = []

    for i in range(len(rows)):
        genre_counts.append({
            "genre": rows[i][0],
            "count": rows[i][1]
        })

    connection.close()

    return genre_counts