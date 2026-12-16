"""Ingestion : lit data/corpus/*.md, découpe, encode, insère dans ChromaDB.

    python -m rag.ingest                 corpus par défaut (data/corpus)
    python -m rag.ingest --vider         efface l'index avant d'ingérer

Variable RAG_NETTOYER (défaut 1) : à 0, les commentaires HTML ne sont PAS retirés (exercice T8).
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path
from threading import Lock

from rag.chunking import decouper
from rag.corpus import CORPUS_DIR
from rag.index import Embedder, ajouter, get_collection

VERROU_INDEX = Lock()
TP_DANS_NOM = re.compile(r"(TP\d+)", re.IGNORECASE)


def tp_depuis_nom(nom: str) -> str:
    m = TP_DANS_NOM.search(nom)
    return m.group(1).upper() if m else "AUTRE"


def nettoyer(texte: str) -> str:
    """Retire les commentaires HTML : invisibles pour le lecteur, lisibles par le modèle."""
    if os.getenv("RAG_NETTOYER", "1") != "1":
        return texte
    return re.sub(r"<!--.*?-->", "", texte, flags=re.DOTALL)


def ingerer(corpus_dir: Path = CORPUS_DIR, col=None, emb: Embedder | None = None) -> dict[str, dict]:
    """Synchronise l'index avec le dossier, y compris les documents retirés."""
    if not Path(corpus_dir).is_dir():
        raise FileNotFoundError(corpus_dir)
    emb = emb or Embedder()
    col = col if col is not None else get_collection()
    bilan: dict[str, dict] = {}
    with VERROU_INDEX:
        anciens = set(col.get(include=[])["ids"])
        actifs: set[str] = set()
        for f in sorted(Path(corpus_dir).glob("*.md")):
            chunks = decouper(
                nettoyer(f.read_text(encoding="utf-8-sig")), source=f.name, tp=tp_depuis_nom(f.name)
            )
            tronques = emb.trop_longs([c.texte for c in chunks])
            n = ajouter(col, emb, chunks)
            actifs.update(c.metadata["chunk_id"] for c in chunks)
            bilan[f.name] = {"chunks": n, "tronques": tronques}
        obsoletes = anciens - actifs
        if obsoletes:
            col.delete(ids=sorted(obsoletes))
    return bilan


if __name__ == "__main__":
    col = get_collection()
    if "--vider" in sys.argv:
        ids = col.get()["ids"]
        if ids:
            col.delete(ids=ids)
    for nom, b in ingerer(col=col).items():
        print(f"{b['chunks']:4d} chunks dont {b['tronques']:2d} tronqués  {nom}")
    print(f"total dans l'index : {col.count()}")
