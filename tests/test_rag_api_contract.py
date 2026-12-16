"""Vérifier le cycle de vie et les contrats HTTP sans installer les poids du TP7."""
import sys
from types import SimpleNamespace
from unittest.mock import Mock

from fastapi.testclient import TestClient

from api import main, rag_main


def test_routes_desactivees(monkeypatch):
    monkeypatch.delenv("RAG_ENABLED", raising=False)
    monkeypatch.setattr(main, "load_model", lambda _: Mock())
    with TestClient(main.app) as client:
        assert client.get("/v1/rag/stats").status_code == 503
        assert client.post("/v1/rag/ingest").status_code == 503
        assert client.post("/v1/rag/ask", json={"question": "Quel modèle ?"}).status_code == 503


def test_routes_activees(monkeypatch):
    moteur = Mock()
    moteur.retriever.col.count.return_value = 3
    moteur.retriever.col.name = "cours"
    moteur.llm.config.model = "modele-test"
    moteur.llm.config.is_local = True
    moteur.ask.return_value = {
        "answer": {"reponse": "Contenu absent", "citations": [], "confiance": 0, "hors_corpus": True},
        "hits": [], "llm_appele": False,
    }
    monkeypatch.setitem(sys.modules, "rag.generate", SimpleNamespace(RagPipeline=lambda: moteur, SEUIL_PERTINENCE=0.6))
    monkeypatch.setitem(sys.modules, "rag.ingest", SimpleNamespace(ingerer=lambda **kw: {}))
    monkeypatch.setitem(sys.modules, "rag.eval", SimpleNamespace(
        charger=lambda: [], evaluer_recherche=lambda *_: {"rappel@k": 1.0},
    ))
    monkeypatch.setenv("RAG_ENABLED", "1")
    monkeypatch.setattr(main, "load_model", lambda _: Mock())
    for app in (main.app, rag_main.app):
        with TestClient(app) as client:
            assert client.get("/v1/rag/stats").json()["chunks"] == 3
            assert client.post("/v1/rag/ask", json={"question": "Quel modèle ?"}).json()["answer"]["hors_corpus"]
            assert client.post("/v1/rag/ingest").json()["total"] == 3
            assert client.get("/v1/rag/evaluation").json() == {"rappel@k": 1.0, "seuil": 0.6}
    with TestClient(rag_main.app) as client:
        assert client.get("/health").json()["rag"]
