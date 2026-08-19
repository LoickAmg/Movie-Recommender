"""Tests de la lecture de la clé API (dict `env` injecté, aucun vrai .env requis)."""

import pytest

from src.config import MissingAPIKeyError, get_api_key


def test_get_api_key_returns_value_from_env_dict():
    assert get_api_key(env={"TMDB_API_KEY": "abc123"}) == "abc123"


def test_get_api_key_raises_when_missing():
    with pytest.raises(MissingAPIKeyError):
        get_api_key(env={})


def test_get_api_key_raises_when_empty_string():
    with pytest.raises(MissingAPIKeyError):
        get_api_key(env={"TMDB_API_KEY": ""})
