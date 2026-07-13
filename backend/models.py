from pydantic import BaseModel


class ArtistTags(BaseModel):
    artist: str
    tags: list[str]


class CleanTrack(BaseModel):
    track_name: str
    artist_name: str
    release_year: int
    tags: list[str]


class GenreYearCount(BaseModel):
    year: int
    genre: str
    count: int


class GenreCount(BaseModel):
    genre: str
    count: int

class ImportTracksRequest(BaseModel):
    access_token: str
    limit: int
    time_range: str