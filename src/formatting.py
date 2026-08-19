"""Fonctions pures : mise en forme des films et tirage aléatoire.

Aucune dépendance réseau ici — testable sans mock ni clé API.
"""

from __future__ import annotations

import random
from typing import Any


def pick_random(movies: list[dict[str, Any]], rng: Any = random.random) -> dict[str, Any]:
    """Tire un film au hasard dans la liste, via `rng` (par défaut
    `random.random`, remplaçable pour des tests déterministes)."""
    if not movies:
        raise ValueError("movies ne doit pas être vide")
    index = min(int(rng() * len(movies)), len(movies) - 1)
    return movies[index]


def format_movie(movie: dict[str, Any], detailed: bool = False) -> str:
    """Met en forme un film (dict TMDB) en texte lisible.

    `detailed=True` ajoute le synopsis sur une ligne séparée.
    """
    title = movie.get("title") or movie.get("name") or "Titre inconnu"
    release_date = movie.get("release_date") or ""
    year = release_date[:4] if len(release_date) >= 4 else "????"
    rating = movie.get("vote_average")
    rating_str = f"{rating:.1f}/10" if isinstance(rating, (int, float)) else "N/A"

    header = f"{title} ({year}) — {rating_str}"
    if not detailed:
        return header

    overview = movie.get("overview") or "Pas de synopsis disponible."
    return f"{header}\n{overview}"


def genre_name_to_id(name: str, genre_map: dict[str, int]) -> int:
    """Résout un nom de genre (insensible à la casse) en id TMDB.

    Lève `ValueError` avec la liste des genres disponibles si `name` ne
    correspond à aucun genre connu.
    """
    key = name.strip().lower()
    if key not in genre_map:
        available = ", ".join(sorted(genre_map.keys())) or "aucun genre disponible"
        raise ValueError(f"Genre inconnu : {name!r}. Genres disponibles : {available}")
    return genre_map[key]
