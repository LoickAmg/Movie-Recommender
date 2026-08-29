"""Logique de la ligne de commande : câble `TMDBClient` et `formatting`.

`run()` prend un `TMDBClient` déjà construit (ou un faux client dans les
tests) et un objet `argparse.Namespace` : elle ne fait aucune I/O de
configuration elle-même, ce qui la rend testable sans réseau ni variable
d'environnement.
"""

from __future__ import annotations

import argparse
from typing import TextIO

from .formatting import format_movie, genre_name_to_id, pick_random
from .tmdb_client import TMDBClient


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Suggère un film au hasard (ou des recommandations) via l'API TMDB."
    )
    parser.add_argument(
        "--genre",
        metavar="NOM",
        help="Filtre le tirage aléatoire par genre (ex: comedy, horror, action).",
    )
    parser.add_argument(
        "--search",
        metavar="TITRE",
        help="Recherche des films par titre.",
    )
    parser.add_argument(
        "--recommend",
        metavar="TITRE",
        help="Recommande des films similaires au film TITRE.",
    )
    parser.add_argument(
        "--top",
        type=int,
        metavar="N",
        help="Affiche les N films les plus populaires du moment.",
    )
    parser.add_argument(
        "--list-genres",
        action="store_true",
        help="Liste les genres disponibles pour --genre.",
    )
    parser.add_argument(
        "--detailed",
        action="store_true",
        help="Affiche aussi le synopsis de chaque film.",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Utilise le jeu de données local de démonstration, sans clé ni réseau.",
    )
    return parser


def run(args: argparse.Namespace, client: TMDBClient, out: TextIO) -> int:
    """Exécute l'action demandée. Renvoie un code de sortie (0 = succès)."""
    if args.list_genres:
        genres = client.genres()
        for name in sorted(genres):
            print(name, file=out)
        return 0

    if args.search:
        results = client.search_movie(args.search)
        if not results:
            print(f"Aucun résultat pour {args.search!r}.", file=out)
            return 1
        for movie in results[:10]:
            print(format_movie(movie, detailed=args.detailed), file=out)
            print(file=out)
        return 0

    if args.recommend:
        matches = client.search_movie(args.recommend)
        if not matches:
            print(f"Film introuvable : {args.recommend!r}.", file=out)
            return 1
        base_movie = matches[0]
        recommendations = client.get_recommendations(base_movie["id"])
        if not recommendations:
            print(f"Pas de recommandations pour {base_movie.get('title')}.", file=out)
            return 1
        print(f"Parce que tu as aimé {base_movie.get('title')} :\n", file=out)
        for movie in recommendations[:5]:
            print(format_movie(movie, detailed=args.detailed), file=out)
            print(file=out)
        return 0

    if args.top:
        movies: list = []
        page = 1
        while len(movies) < args.top:
            batch = client.popular(page=page)
            if not batch:
                break
            movies.extend(batch)
            page += 1
        for movie in movies[: args.top]:
            print(format_movie(movie, detailed=args.detailed), file=out)
            print(file=out)
        return 0

    # Par défaut : un film au hasard, éventuellement filtré par genre.
    genre_id = None
    if args.genre:
        try:
            genre_id = genre_name_to_id(args.genre, client.genres())
        except ValueError as exc:
            print(str(exc), file=out)
            return 1

    movies = client.discover(genre_id=genre_id)
    if not movies:
        print("Aucun film trouvé.", file=out)
        return 1

    movie = pick_random(movies)
    print(format_movie(movie, detailed=True), file=out)
    return 0
