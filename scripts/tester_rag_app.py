"""Test de réception de l'interface TP7 contre l'API locale."""
import argparse
import os
from pathlib import Path

import httpx
from streamlit.testing.v1 import AppTest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--api", default="http://127.0.0.1:8000")
    parser.add_argument("--sans-llm", action="store_true")
    args = parser.parse_args()
    os.environ["API_URL"] = args.api
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "ui" / "rag_app.py"))
    try:
        stats = httpx.get(f"{args.api.rstrip('/')}/v1/rag/stats", timeout=10, trust_env=False)
        stats.raise_for_status()
        if not stats.json()["chunks"]:
            raise ValueError("L’index est vide.")
        app.run()
        app.button[0].click().run()
        if app.exception or not app.error:
            raise ValueError("La question vide aurait dû être refusée.")
        if not args.sans_llm:
            app.text_area[0].set_value("Comment télécharger le modèle de langage ?")
            app.button[0].click().run(timeout=275)
            if app.exception or app.error or len(app.metric) != 4:
                raise ValueError("Le résultat de recherche ne s’affiche pas.")
    except (httpx.HTTPError, ValueError, KeyError) as erreur:
        print(f"TP7 · échec de réception · {erreur}")
        return 1
    print("TP7 · interface et index disponibles · validation de la question vérifiée")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
