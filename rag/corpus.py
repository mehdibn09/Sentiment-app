"""Édition locale des fichiers Markdown du corpus."""
from __future__ import annotations

import argparse
import re
from pathlib import Path, PureWindowsPath
from tempfile import NamedTemporaryFile

CORPUS_DIR = Path("data/corpus")
TAILLE_MAX = 2 * 1024 * 1024
NOM_MARKDOWN = re.compile(r"[\w][\w .-]{0,119}\.md", re.IGNORECASE)


def chemin_document(nom: str, corpus: Path = CORPUS_DIR) -> Path:
    if not NOM_MARKDOWN.fullmatch(nom) or not nom.endswith(".md") or PureWindowsPath(nom).is_reserved():
        raise ValueError("Indiquez un nom de fichier Markdown (.md) valide, sans dossier.")
    chemin = corpus / nom
    if chemin.is_symlink():
        raise ValueError("Les liens symboliques sont exclus du corpus.")
    return chemin


def enregistrer(nom: str, contenu: bytes, *, remplacer: bool = False,
                corpus: Path = CORPUS_DIR) -> None:
    chemin = chemin_document(nom, corpus)
    if len(contenu) > TAILLE_MAX:
        raise ValueError("Le document dépasse 2 Mio.")
    texte = contenu.decode("utf-8-sig")
    if not texte.strip():
        raise ValueError("Le document est vide.")
    donnees = texte.encode("utf-8")
    if not remplacer:
        with chemin.open("xb") as fichier:
            fichier.write(donnees)
        return

    with NamedTemporaryFile(dir=corpus, delete=False) as temporaire:
        cible = Path(temporaire.name)
        try:
            temporaire.write(donnees)
        except OSError:
            temporaire.close()
            cible.unlink(missing_ok=True)
            raise
    try:
        cible.replace(chemin)
    finally:
        cible.unlink(missing_ok=True)


def retirer(nom: str, corpus: Path = CORPUS_DIR) -> None:
    chemin_document(nom, corpus).unlink()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    choix = parser.add_mutually_exclusive_group(required=True)
    choix.add_argument("--fichier", type=Path)
    choix.add_argument("--retirer")
    parser.add_argument("--remplacer", action="store_true")
    args = parser.parse_args()
    try:
        if args.fichier:
            with args.fichier.open("rb") as source:
                enregistrer(args.fichier.name, source.read(TAILLE_MAX + 1), remplacer=args.remplacer)
        else:
            retirer(args.retirer)
    except (OSError, ValueError) as erreur:
        parser.exit(1, f"{erreur}\n")


if __name__ == "__main__":
    main()
