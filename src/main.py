"""Point d'entrée en ligne de commande."""

from __future__ import annotations

import sys

from .cli import build_parser, run
from .config import MissingAPIKeyError, get_api_key
from .demo_client import DemoClient
from .tmdb_client import TMDBClient


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.demo:
        client = DemoClient()
    else:
        try:
            api_key = get_api_key()
        except MissingAPIKeyError as exc:
            print(exc, file=sys.stderr)
            sys.exit(1)
        client = TMDBClient(api_key)
    exit_code = run(args, client, out=sys.stdout)
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
