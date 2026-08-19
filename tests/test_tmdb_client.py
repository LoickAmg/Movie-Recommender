"""Tests du client TMDB via une fausse fonction `http_get` injectée :
aucune requête réseau réelle n'est jamais faite ici."""

from src.tmdb_client import TMDBClient


class FakeHttp:
    """Capture les appels et renvoie une réponse prédéfinie par chemin."""

    def __init__(self, responses: dict[str, dict]) -> None:
        self.responses = responses
        self.calls: list[tuple[str, dict]] = []

    def __call__(self, path: str, params: dict) -> dict:
        self.calls.append((path, params))
        return self.responses.get(path, {})


def test_search_movie_returns_results_list():
    fake = FakeHttp({"/search/movie": {"results": [{"id": 1, "title": "Matrix"}]}})
    client = TMDBClient(api_key="fake", http_get=fake)

    results = client.search_movie("Matrix")

    assert results == [{"id": 1, "title": "Matrix"}]
    assert fake.calls == [("/search/movie", {"query": "Matrix"})]


def test_search_movie_missing_results_key_returns_empty_list():
    fake = FakeHttp({"/search/movie": {}})
    client = TMDBClient(api_key="fake", http_get=fake)

    assert client.search_movie("Nothing") == []


def test_get_movie_calls_correct_endpoint():
    fake = FakeHttp({"/movie/42": {"id": 42, "title": "The Answer"}})
    client = TMDBClient(api_key="fake", http_get=fake)

    movie = client.get_movie(42)

    assert movie == {"id": 42, "title": "The Answer"}
    assert fake.calls == [("/movie/42", {})]


def test_get_recommendations_calls_correct_endpoint():
    fake = FakeHttp({"/movie/42/recommendations": {"results": [{"id": 7}]}})
    client = TMDBClient(api_key="fake", http_get=fake)

    recs = client.get_recommendations(42)

    assert recs == [{"id": 7}]
    assert fake.calls == [("/movie/42/recommendations", {})]


def test_popular_passes_page_param():
    fake = FakeHttp({"/movie/popular": {"results": [{"id": 1}, {"id": 2}]}})
    client = TMDBClient(api_key="fake", http_get=fake)

    movies = client.popular(page=3)

    assert movies == [{"id": 1}, {"id": 2}]
    assert fake.calls == [("/movie/popular", {"page": 3})]


def test_discover_without_genre_omits_with_genres_param():
    fake = FakeHttp({"/discover/movie": {"results": []}})
    client = TMDBClient(api_key="fake", http_get=fake)

    client.discover()

    path, params = fake.calls[0]
    assert path == "/discover/movie"
    assert "with_genres" not in params
    assert params["sort_by"] == "popularity.desc"


def test_discover_with_genre_includes_with_genres_param():
    fake = FakeHttp({"/discover/movie": {"results": []}})
    client = TMDBClient(api_key="fake", http_get=fake)

    client.discover(genre_id=35)

    _, params = fake.calls[0]
    assert params["with_genres"] == 35


def test_genres_maps_lowercase_name_to_id():
    genres_response = {
        "genres": [{"id": 35, "name": "Comedy"}, {"id": 27, "name": "Horror"}],
    }
    fake = FakeHttp({"/genre/movie/list": genres_response})
    client = TMDBClient(api_key="fake", http_get=fake)

    genres = client.genres()

    assert genres == {"comedy": 35, "horror": 27}


def test_default_http_get_sends_api_key_and_parses_json(monkeypatch):
    # Vérifie le câblage réel vers `requests`, mais avec `requests.get` lui-même
    # remplacé par un faux — aucune requête HTTP n'est faite.
    captured = {}

    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {"results": []}

    def fake_get(url, params, timeout):
        captured["url"] = url
        captured["params"] = params
        captured["timeout"] = timeout
        return FakeResponse()

    import requests

    monkeypatch.setattr(requests, "get", fake_get)

    client = TMDBClient(api_key="secret-key")
    client.search_movie("Matrix")

    assert captured["url"] == "https://api.themoviedb.org/3/search/movie"
    assert captured["params"]["api_key"] == "secret-key"
    assert captured["params"]["query"] == "Matrix"
    assert captured["timeout"] == 10
