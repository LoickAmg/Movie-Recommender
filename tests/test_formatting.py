"""Tests des fonctions pures de mise en forme (aucun réseau, aucun mock)."""

import pytest

from src.formatting import format_movie, genre_name_to_id, pick_random


def test_pick_random_is_deterministic_with_injected_rng():
    movies = [{"title": "A"}, {"title": "B"}, {"title": "C"}]
    assert pick_random(movies, rng=lambda: 0.0) == {"title": "A"}
    assert pick_random(movies, rng=lambda: 0.99) == {"title": "C"}


def test_pick_random_clamps_index_to_last_element():
    movies = [{"title": "A"}, {"title": "B"}]
    # rng() -> 1.0 donnerait un index hors bornes sans le clamp.
    assert pick_random(movies, rng=lambda: 1.0) == {"title": "B"}


def test_pick_random_rejects_empty_list():
    with pytest.raises(ValueError):
        pick_random([])


def test_format_movie_basic_header():
    movie = {"title": "Interstellar", "release_date": "2014-11-05", "vote_average": 8.4}
    assert format_movie(movie) == "Interstellar (2014) — 8.4/10"


def test_format_movie_handles_missing_rating():
    movie = {"title": "Unknown Film", "release_date": "2020-01-01", "vote_average": None}
    assert format_movie(movie) == "Unknown Film (2020) — N/A"


def test_format_movie_handles_missing_release_date():
    movie = {"title": "No Date", "vote_average": 5.0}
    assert format_movie(movie) == "No Date (????) — 5.0/10"


def test_format_movie_falls_back_to_name_field():
    # Les résultats /discover peuvent renvoyer "name" au lieu de "title"
    # selon l'endpoint TMDB (séries) ; on gère les deux par robustesse.
    movie = {"name": "Some Show", "vote_average": 7.0}
    assert format_movie(movie).startswith("Some Show")


def test_format_movie_detailed_includes_overview():
    movie = {
        "title": "Dune",
        "release_date": "2021-09-15",
        "vote_average": 8.0,
        "overview": "Sable.",
    }
    result = format_movie(movie, detailed=True)
    assert "Dune (2021) — 8.0/10" in result
    assert "Sable." in result


def test_format_movie_detailed_without_overview_uses_placeholder():
    movie = {"title": "Mystery", "vote_average": 6.0, "overview": ""}
    result = format_movie(movie, detailed=True)
    assert "Pas de synopsis disponible." in result


def test_genre_name_to_id_is_case_insensitive():
    genre_map = {"comedy": 35, "horror": 27}
    assert genre_name_to_id("Comedy", genre_map) == 35
    assert genre_name_to_id("  HORROR  ", genre_map) == 27


def test_genre_name_to_id_rejects_unknown_genre():
    genre_map = {"comedy": 35}
    with pytest.raises(ValueError, match="comedy"):
        genre_name_to_id("nope", genre_map)
