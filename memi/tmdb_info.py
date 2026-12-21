"""Films and shows from TMDB: the picture and the synopsis of the right one.

The engine's TMDB lookup takes the first search result for the name, which is
often a remake or a namesake (searching "Nosferatu" finds the 2024 film, not
the 1922 one). Here the result must also match the year the card gives, and
the card's picture and synopsis both come from that one result.
"""

import re

import requests
from memi_engine import images

_cache: dict[tuple[str, str, str], dict | None] = {}


def _first_year(text: str | None) -> int | None:
    match = re.search(r"\d{4}", text or "")
    return int(match.group()) if match else None


def lookup(title: str, kind: str = "movie", year: str | None = None) -> dict | None:
    """The TMDB search result for ``title`` (``kind`` "movie" or "tv").

    The first result released within a year of ``year`` (the first year of a
    range like "2008–2013"); the first result when none is, or no year given.
    """
    key = (title, kind, year or "")
    if key in _cache:
        return _cache[key]
    if not images.TMDB_API_KEY:
        return None
    try:
        resp = requests.get(
            f"https://api.themoviedb.org/3/search/{kind}",
            params={"query": title.split("(")[0].strip()},
            headers={
                **images.HEADERS,
                "Authorization": f"Bearer {images.TMDB_API_KEY}",
            },
            timeout=10,
        )
        if resp.status_code != 200:
            return None
        results = resp.json().get("results", [])
    except (requests.RequestException, ValueError):
        return None  # not cached: try again next time
    want = _first_year(year)
    date_field = "release_date" if kind == "movie" else "first_air_date"
    found = None
    if want:
        found = next(
            (
                r
                for r in results
                if (y := _first_year(r.get(date_field))) and abs(y - want) <= 1
            ),
            None,
        )
    if found is None and results:
        found = results[0]
    _cache[key] = found
    return found


def image(title: str, kind: str, year: str | None, which: str) -> dict | None:
    """``{"name", "image"}`` for the poster (``which="poster"``) or a still."""
    found = lookup(title, kind, year)
    if not found:
        return None
    first, other = (
        ("poster_path", "backdrop_path")
        if which == "poster"
        else ("backdrop_path", "poster_path")
    )
    path = found.get(first) or found.get(other)
    if not path:
        return None
    size = "w780" if path == found.get("backdrop_path") else "w500"
    return {"name": title, "image": f"https://image.tmdb.org/t/p/{size}{path}"}


def overview(title: str, kind: str, year: str | None) -> str:
    """TMDB's synopsis of the film or show, or ``""``."""
    found = lookup(title, kind, year)
    return ((found or {}).get("overview") or "").strip()
