"""Parcours Streamlit sans Ollama et sans écrire dans le corpus du dépôt."""
from pathlib import Path

import httpx
import pytest
from streamlit.testing.v1 import AppTest

from rag.corpus import enregistrer


def test_interface_affiche_une_reponse_et_ses_metriques(monkeypatch):
    def repondre(methode, url, **options):
        assert methode == "POST" and url.endswith("/v1/rag/ask")
        assert options["json"]["question"] == "Comment installer Python ?"
        requete = httpx.Request(methode, url)
        return httpx.Response(200, request=requete, json={
            "answer": {"reponse": "Installer Python 3.11.", "hors_corpus": False, "citations": [
                {"source": "TP7.md", "section": "Installation", "extrait": "Python 3.11"},
            ]},
            "sources": [{"source": "TP7.md", "section": "Installation", "score": 0.8}],
            "llm_appele": True, "citations_rejetees": 0, "latence_s": 1.1,
        })

    monkeypatch.setattr(httpx, "request", repondre)
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "ui" / "rag_app.py"), default_timeout=20).run()
    app.button[0].click().run()
    assert app.error
    app.text_area[0].set_value("Comment installer Python ?")
    app.button[0].click().run()
    assert not app.exception and not app.error
    assert app.success[0].value == "Installer Python 3.11."
    assert app.metric[3].value == "1.10 s"


def test_corpus_refuse_un_chemin_et_preserve_un_doublon(tmp_path):
    with pytest.raises(ValueError):
        enregistrer("../TP7.md", b"Texte", corpus=tmp_path)
    enregistrer("TP7.md", b"Premier texte", corpus=tmp_path)
    with pytest.raises(FileExistsError):
        enregistrer("TP7.md", b"Autre texte", corpus=tmp_path)
    assert (tmp_path / "TP7.md").read_bytes() == b"Premier texte"
    enregistrer("TP7.md", b"Texte valide", remplacer=True, corpus=tmp_path)
    assert (tmp_path / "TP7.md").read_bytes() == b"Texte valide"
