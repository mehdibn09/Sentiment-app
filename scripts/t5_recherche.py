"""TP7 T5. Rechercher des passages dans l'index local sans appeler Ollama."""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question")
    parser.add_argument("tp", nargs="?", help="Filtre facultatif, par exemple TP7")
    parser.add_argument("-k", type=int, default=4, choices=range(1, 11))
    args = parser.parse_args()
    if len(args.question.strip()) < 3:
        parser.error("La question doit contenir au moins trois caractères.")
    from rag.retrieve import Retriever

    for hit in Retriever().search(args.question, k=args.k, tp=args.tp.upper() if args.tp else None):
        print(f"{hit.score:.3f}  {hit.source} · {hit.section}\n{hit.texte}\n")


if __name__ == "__main__":
    main()
