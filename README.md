# Random / Recommended Movie

CLI Python qui suggère un film au hasard ou des recommandations, via l'API
[TMDB](https://www.themoviedb.org/) (The Movie Database) — premier projet de
la roadmap consommant une vraie API externe avec clé.

## Fonctionnalités

- Un film au hasard, éventuellement filtré par genre (`--genre comedy`)
- Recherche par titre (`--search "Matrix"`)
- Recommandations à partir d'un film aimé (`--recommend "Interstellar"`,
  s'appuie sur l'endpoint `/movie/{id}/recommendations` de TMDB)
- Liste des films les plus populaires du moment (`--top 10`, pagine
  automatiquement au-delà de 20 résultats)
- Liste des genres disponibles (`--list-genres`)
- Toute la logique (mise en forme, tirage aléatoire, résolution de genre) est
  **pure** et séparée du client HTTP (`src/formatting.py`), et le client
  TMDB (`src/tmdb_client.py`) accepte une fonction de requête HTTP injectable
  : l'ensemble est testable sans réseau ni clé API réelle

## Structure du projet

```
movie-recommender/
├── src/
│   ├── main.py           # point d'entrée CLI
│   ├── cli.py             # argparse + orchestration (testable sans réseau)
│   ├── tmdb_client.py       # client TMDB (http_get injectable)
│   ├── formatting.py          # mise en forme + tirage aléatoire (pur)
│   └── config.py                # lecture de TMDB_API_KEY (.env)
├── tests/
├── .github/workflows/ci.yml   # lint (ruff) + tests (pytest) sur push/PR
├── .env.example
├── requirements.txt
└── requirements-dev.txt
```

## Installation

```bash
python -m venv .venv
source .venv/bin/activate  # Windows : .venv\Scripts\activate
pip install -r requirements-dev.txt
```

Crée un compte gratuit sur [themoviedb.org](https://www.themoviedb.org/),
génère une clé API dans *Paramètres → API*, puis :

```bash
cp .env.example .env
# édite .env et colle ta clé dans TMDB_API_KEY=...
```

## Utilisation

```bash
# Un film au hasard parmi les films populaires
python -m src.main

# Un film au hasard dans un genre donné
python -m src.main --genre comedy

# Voir les genres disponibles
python -m src.main --list-genres

# Rechercher un film par titre
python -m src.main --search "Matrix"

# Recommandations à partir d'un film aimé
python -m src.main --recommend "Interstellar"

# Top 10 des films populaires du moment
python -m src.main --top 10

# Ajouter le synopsis à l'affichage
python -m src.main --search "Dune" --detailed
```

## Lancer les tests

```bash
pytest
```

Aucun test ne fait de vraie requête réseau : `TMDBClient` accepte une
fonction `http_get` injectable (utilisée par les tests pour renvoyer des
réponses JSON prédéfinies), et `src/cli.py` est testé avec un faux client
respectant la même interface. `TMDB_API_KEY` n'est donc pas nécessaire pour
faire tourner la suite de tests ni la CI.

## Lint

```bash
ruff check .
```

## Attribution TMDB

Ce projet utilise l'API TMDB mais n'est ni approuvé ni certifié par TMDB —
mention requise par leurs conditions d'utilisation de l'API.

## Prochaines étapes possibles

- Mise en cache locale des réponses (éviter de re-questionner l'API pour les
  mêmes genres/films sur une courte fenêtre de temps)
- Mode interactif (choisir un film dans les résultats de `--search` pour
  lancer `--recommend` dessus directement)
- Conteneuriser avec Docker (voir le projet transversal #25 de la roadmap)

## Mode démo sans clé API

La commande `--demo` utilise un petit jeu de données local original et déterministe. Elle permet de vérifier l’installation, la mise en forme et l’orchestration sans compte TMDB, sans réseau et sans exposer de secret :

```bash
python -m src.main --demo --top 2 --detailed
python -m src.main --demo --search "Signals"
python -m src.main --demo --recommend "The Clockmaker's Garden"
```

Ce jeu de données n’est pas présenté comme une copie du catalogue TMDB et ne sert qu’à la démonstration automatisable. Les tests réseau restent mockés ; ils ne constituent pas un test de quota ou de disponibilité de TMDB.

## Limites opérationnelles

Les appels réels dépendent des quotas et des conditions d’utilisation de [TMDB](https://developer.themoviedb.org/docs/rate-limiting). Le projet ne met pas encore en cache les réponses : éviter les boucles de polling et les appels répétés inutiles. Une évolution possible est un cache avec TTL explicite, taille maximale et stratégie d’invalidation, plutôt qu’un fichier de réponses illimité. La clé `TMDB_API_KEY` doit rester dans `.env` ou dans le gestionnaire de secrets de l’environnement d’exécution ; elle ne doit jamais apparaître dans le README, les tests ou les logs.

Les recommandations utilisent l’endpoint TMDB et ne prétendent pas mesurer la qualité de la recommandation. Pour comparer deux versions, conserver une liste de requêtes et de résultats anonymisés, puis documenter la date, la version du code et les limites du protocole.
