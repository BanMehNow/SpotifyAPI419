from datetime import datetime
from pydantic import BaseModel, field_validator


class ArtistTags(BaseModel):
    artist: str
    tags: list[str]


class CleanTrack(BaseModel):
    track_name: str
    artist_name: str
    release_year: int
    tags: list[str]

    # Spotify/Last.fm can return blank or whitespace-only names for malformed entries
    @field_validator("track_name", "artist_name")
    @classmethod
    def strip_and_require_text(cls, value: str) -> str:
        cleaned = value.strip()

        if not cleaned:
            raise ValueError("must not be empty")

        return cleaned

    # Catches corrupted or missing release date metadata from Spotify
    @field_validator("release_year")
    @classmethod
    def year_must_be_realistic(cls, value: int) -> int:
        current_year = datetime.now().year

        if value < 1900 or value > current_year + 1:
            raise ValueError(f"release_year {value} is out of range")

        return value

    # Last.fm tags are user-submitted - inconsistent casing and duplicates are common
    @field_validator("tags")
    @classmethod
    def clean_tags(cls, value: list[str]) -> list[str]:
        cleaned_tags = []

        for tag in value:
            cleaned_tag = tag.strip().lower()

            if cleaned_tag and cleaned_tag not in cleaned_tags:
                cleaned_tags.append(cleaned_tag)

        return cleaned_tags[:5]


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