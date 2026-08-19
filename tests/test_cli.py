"""Tests de `run()` avec un faux client TMDB (même interface, données en dur) :
aucun réseau, aucune clé API requise."""

import io

from src.cli import build_parser, run


class FakeClient:
    def __init__(
        self,
        search_results=None,
        recommendations=None,
        popular_pages=None,
        discover_results=None,
        genre_map=None,
    ):
        self.search_results = search_results if search_results is not None else []
        self.recommendations = recommendations if recommendations is not None else []
        self.popular_pages = popular_pages or {}
        self.discover_results = discover_results if discover_results is not None else []
        self.genre_map = genre_map or {}

    def search_movie(self, title):
        return self.search_results

    def get_recommendations(self, movie_id):
        return self.recommendations

    def popular(self, page=1):
        return self.popular_pages.get(page, [])

    def discover(self, genre_id=None, page=1):
        return self.discover_results

    def genres(self):
        return self.genre_map


def _run(argv, client):
    parser = build_parser()
    args = parser.parse_args(argv)
    out = io.StringIO()
    code = run(args, client, out)
    return code, out.getvalue()


def test_search_prints_matching_movies():
    client = FakeClient(search_results=[{"title": "Matrix", "vote_average": 8.7}])
    code, output = _run(["--search", "Matrix"], client)

    assert code == 0
    assert "Matrix" in output


def test_search_with_no_results_reports_failure():
    client = FakeClient(search_results=[])
    code, output = _run(["--search", "Nope"], client)

    assert code == 1
    assert "Aucun résultat" in output


def test_recommend_uses_first_search_match_then_lists_recommendations():
    client = FakeClient(
        search_results=[{"id": 1, "title": "Interstellar"}],
        recommendations=[{"title": "Arrival", "vote_average": 7.9}],
    )
    code, output = _run(["--recommend", "Interstellar"], client)

    assert code == 0
    assert "Interstellar" in output
    assert "Arrival" in output


def test_recommend_with_unknown_movie_reports_failure():
    client = FakeClient(search_results=[])
    code, output = _run(["--recommend", "Nope"], client)

    assert code == 1
    assert "introuvable" in output


def test_recommend_with_no_recommendations_reports_failure():
    client = FakeClient(search_results=[{"id": 1, "title": "Obscure Film"}], recommendations=[])
    code, output = _run(["--recommend", "Obscure Film"], client)

    assert code == 1
    assert "Pas de recommandations" in output


def test_top_paginates_until_enough_movies_collected():
    client = FakeClient(
        popular_pages={
            1: [{"title": f"Movie {i}"} for i in range(20)],
            2: [{"title": f"Movie {i}"} for i in range(20, 25)],
        }
    )
    code, output = _run(["--top", "22"], client)

    assert code == 0
    assert output.count("Movie") == 22


def test_default_action_picks_a_random_movie_from_discover():
    client = FakeClient(discover_results=[{"title": "Only Option", "vote_average": 6.0}])
    code, output = _run([], client)

    assert code == 0
    assert "Only Option" in output


def test_genre_filter_resolves_name_to_id_before_discover():
    client = FakeClient(
        genre_map={"comedy": 35},
        discover_results=[{"title": "Funny Movie", "vote_average": 6.5}],
    )
    code, output = _run(["--genre", "comedy"], client)

    assert code == 0
    assert "Funny Movie" in output


def test_unknown_genre_reports_failure_without_calling_discover():
    client = FakeClient(genre_map={"comedy": 35}, discover_results=[{"title": "Should not print"}])
    code, output = _run(["--genre", "nonexistent"], client)

    assert code == 1
    assert "Genre inconnu" in output
    assert "Should not print" not in output


def test_list_genres_prints_sorted_genre_names():
    client = FakeClient(genre_map={"horror": 27, "comedy": 35})
    code, output = _run(["--list-genres"], client)

    assert code == 0
    assert output.splitlines() == ["comedy", "horror"]


def test_no_movies_found_reports_failure():
    client = FakeClient(discover_results=[])
    code, output = _run([], client)

    assert code == 1
    assert "Aucun film trouvé" in output
