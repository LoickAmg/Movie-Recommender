"""Small deterministic dataset used by ``--demo``.

The demo deliberately contains only original sample records, not a copied TMDB
catalogue. It exercises the same orchestration interface as ``TMDBClient``.
"""

from __future__ import annotations

from typing import Any

_MOVIES: list[dict[str, Any]] = [
    {
        "id": 1,
        "title": "The Clockmaker's Garden",
        "release_date": "2024-04-12",
        "vote_average": 8.1,
        "overview": (
            "A patient clockmaker discovers a garden that grows one minute of "
            "time each night."
        ),
        "genre_ids": [18, 14],
    },
    {
        "id": 2,
        "title": "Signals at Dawn",
        "release_date": "2023-09-01",
        "vote_average": 7.8,
        "overview": "Two radio astronomers race to decode a repeating signal before sunrise.",
        "genre_ids": [878, 53],
    },
    {
        "id": 3,
        "title": "Paper Moons",
        "release_date": "2022-06-23",
        "vote_average": 7.5,
        "overview": (
            "A stage magician rebuilds a forgotten theatre with a troupe of "
            "unlikely friends."
        ),
        "genre_ids": [35, 18],
    },
]

_GENRES = {
    "action": 28,
    "comedy": 35,
    "drama": 18,
    "science-fiction": 878,
    "thriller": 53,
    "fantasy": 14,
}


class DemoClient:
    """Offline client implementing the subset consumed by :func:`cli.run`."""

    def genres(self) -> dict[str, int]:
        return dict(_GENRES)

    def search_movie(self, query: str) -> list[dict[str, Any]]:
        query = query.casefold().strip()
        return [movie for movie in _MOVIES if query in movie["title"].casefold()]

    def get_recommendations(self, movie_id: int) -> list[dict[str, Any]]:
        return [movie for movie in _MOVIES if movie["id"] != movie_id]

    def popular(self, page: int = 1) -> list[dict[str, Any]]:
        return _MOVIES if page == 1 else []

    def discover(self, genre_id: int | None = None) -> list[dict[str, Any]]:
        if genre_id is None:
            return list(_MOVIES)
        return [movie for movie in _MOVIES if genre_id in movie["genre_ids"]]
