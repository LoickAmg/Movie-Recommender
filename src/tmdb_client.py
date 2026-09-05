"""Client pour l'API TMDB (The Movie Database).

La fonction de requête HTTP réelle (`requests.get`) est injectable via le
paramètre `http_get` du constructeur : les tests passent une fausse fonction
qui renvoie des données JSON prédéfinies, sans jamais toucher au réseau.
"""

from __future__ import annotations

from typing import Any, Callable

JsonDict = dict[str, Any]
HttpGet = Callable[[str, dict[str, Any]], JsonDict]


class TMDBClient:
    BASE_URL = "https://api.themoviedb.org/3"

    def __init__(self, api_key: str, http_get: HttpGet | None = None) -> None:
        self.api_key = api_key
        self._http_get = http_get or self._default_http_get

    def _default_http_get(self, path: str, params: dict[str, Any]) -> JsonDict:
        import requests

        query = dict(params)
        query["api_key"] = self.api_key
        response = requests.get(f"{self.BASE_URL}{path}", params=query, timeout=10)
        response.raise_for_status()
        return response.json()

    def search_movie(self, title: str) -> list[JsonDict]:
        """Recherche des films par titre."""
        payload = self._http_get("/search/movie", {"query": title})
        return payload.get("results", [])

    def get_movie(self, movie_id: int) -> JsonDict:
        """Détails d'un film par son id TMDB."""
        return self._http_get(f"/movie/{movie_id}", {})

    def get_recommendations(self, movie_id: int) -> list[JsonDict]:
        """Films recommandés à partir d'un film donné (id TMDB)."""
        payload = self._http_get(f"/movie/{movie_id}/recommendations", {})
        return payload.get("results", [])

    def popular(self, page: int = 1) -> list[JsonDict]:
        """Films populaires, paginés (20 résultats par page côté TMDB)."""
        payload = self._http_get("/movie/popular", {"page": page})
        return payload.get("results", [])

    def discover(self, genre_id: int | None = None, page: int = 1) -> list[JsonDict]:
        """Films triés par popularité, filtrables par genre."""
        params: dict[str, Any] = {"page": page, "sort_by": "popularity.desc"}
        if genre_id is not None:
            params["with_genres"] = genre_id
        payload = self._http_get("/discover/movie", params)
        return payload.get("results", [])

    def genres(self) -> dict[str, int]:
        """Associe chaque nom de genre (en minuscules) à son id TMDB."""
        payload = self._http_get("/genre/movie/list", {})
        return {genre["name"].lower(): genre["id"] for genre in payload.get("genres", [])}
