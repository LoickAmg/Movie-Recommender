"""Chargement de la configuration (clé API TMDB) depuis l'environnement."""

from __future__ import annotations

import os


class MissingAPIKeyError(RuntimeError):
    """Levée quand TMDB_API_KEY n'est pas défini."""


def get_api_key(env: dict[str, str] | None = None) -> str:
    """Renvoie la clé API TMDB depuis l'environnement (ou `env` si fourni,
    utile pour les tests).

    Charge aussi un fichier `.env` s'il existe (via python-dotenv) avant de
    lire la variable, pour permettre un usage local sans exporter la variable
    manuellement à chaque session de terminal.
    """
    if env is None:
        from dotenv import load_dotenv

        load_dotenv()
        env = os.environ

    api_key = env.get("TMDB_API_KEY")
    if not api_key:
        raise MissingAPIKeyError(
            "TMDB_API_KEY n'est pas défini. Crée un fichier .env à la racine du "
            "projet (voir .env.example) avec ta clé API TMDB — clé gratuite sur "
            "https://www.themoviedb.org/settings/api"
        )
    return api_key
