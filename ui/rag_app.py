"""Interface locale de recherche et de gestion documentaire du TP7."""
from __future__ import annotations

import os
from urllib.parse import urlsplit

import httpx
import streamlit as st

from rag.corpus import CORPUS_DIR, enregistrer, retirer

st.set_page_config(page_title="Recherche dans les TP", layout="wide")
API = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")


def api(methode: str, route: str, **options):
    reponse = httpx.request(
        methode, f"{API}/v1/rag/{route}", timeout=260, trust_env=False, **options
    )
    reponse.raise_for_status()
    return reponse.json()


def reindexer() -> None:
    st.session_state.pop("resultat", None)
    try:
        resultat = api("POST", "ingest")
        st.session_state["index_ok"] = f"Index synchronisé · {resultat['total']} passages"
    except httpx.HTTPError:
        st.session_state["index_erreur"] = "Synchronisation échouée. Réessayez quand l’API sera disponible."
    st.rerun()


def afficher(resultat: dict) -> None:
    reponse = resultat["answer"]
    afficher_reponse = st.warning if reponse["hors_corpus"] else st.success
    afficher_reponse(reponse["reponse"])
    colonnes = st.columns(4)
    colonnes[0].metric("Abstention", "Oui" if reponse["hors_corpus"] else "Non")
    colonnes[1].metric("Modèle appelé", "Oui" if resultat["llm_appele"] else "Non")
    colonnes[2].metric("Citations rejetées", resultat["citations_rejetees"])
    latence = resultat.get("latence_s")
    colonnes[3].metric("Latence du dernier appel", f"{latence:.2f} s" if latence is not None else "—")

    if reponse["citations"]:
        st.subheader("Citations vérifiées")
        for citation in reponse["citations"]:
            st.text(f"{citation['source']} · {citation['section']}")
            st.code(citation["extrait"], language=None)
    if resultat["sources"]:
        st.subheader("Passages retrouvés")
        st.dataframe(
            resultat["sources"], hide_index=True,
            column_config={"score": st.column_config.ProgressColumn(min_value=0, max_value=1)},
        )
    with st.expander("Réponse JSON"):
        st.json(resultat)


st.title("Recherche dans les documents du cours")
interroger, corpus = st.tabs(["Interroger", "Corpus"])

with interroger:
    with st.form("question"):
        question = st.text_area("Question sur le cours", max_chars=500)
        filtre = st.selectbox("Filtrer par TP", ["Tous", *(f"TP{i}" for i in range(1, 8))])
        nombre = st.slider("Nombre de passages", 1, 10, 4)
        envoyer = st.form_submit_button("Interroger")
    if envoyer:
        st.session_state.pop("resultat", None)
        if len(question.strip()) < 3:
            st.error("Saisissez au moins trois caractères.")
        else:
            try:
                with st.spinner("Recherche et génération en cours…"):
                    st.session_state["resultat"] = api(
                        "POST", "ask", json={"question": question.strip(), "k": nombre,
                                             "tp": None if filtre == "Tous" else filtre}
                    )
            except httpx.HTTPError:
                st.error("API RAG indisponible. Vérifiez le démarrage du TP7 et l’URL de l’API.")
    if "resultat" in st.session_state:
        afficher(st.session_state["resultat"])

with corpus:
    if "index_ok" in st.session_state:
        st.success(st.session_state.pop("index_ok"))
    if "index_erreur" in st.session_state:
        st.error(st.session_state.pop("index_erreur"))
    st.caption("Ajoutez uniquement des documents du cours dont vous avez vérifié le contenu.")
    documents = sorted(f.name for f in CORPUS_DIR.glob("*.md") if not f.is_symlink())
    st.text("\n".join(documents) or "Aucun document")
    # Le corpus et l'index doivent appartenir au même poste.
    if urlsplit(API).hostname not in {"localhost", "127.0.0.1", "::1"}:
        st.info("La gestion du corpus nécessite une API sur ce poste.")
    else:
        with st.form("ajout"):
            fichier = st.file_uploader("Document Markdown (2 Mio maximum)", type=["md"])
            remplacer = st.checkbox("Remplacer le document du même nom")
            if st.form_submit_button("Ajouter et réindexer"):
                if fichier is None:
                    st.error("Choisissez un fichier Markdown.")
                else:
                    try:
                        enregistrer(fichier.name, fichier.getvalue(), remplacer=remplacer)
                    except FileExistsError:
                        st.error("Ce document existe déjà. Cochez Remplacer pour le mettre à jour.")
                    except (OSError, ValueError) as erreur:
                        st.error(str(erreur))
                    else:
                        reindexer()
        if documents:
            with st.form("retrait"):
                nom = st.selectbox("Document à retirer", documents)
                confirme = st.checkbox("Confirmer le retrait")
                if st.form_submit_button("Retirer et réindexer"):
                    if confirme:
                        try:
                            retirer(nom)
                        except (OSError, ValueError) as erreur:
                            st.error(str(erreur))
                        else:
                            reindexer()
                    else:
                        st.error("Confirmez le retrait du document.")
        if st.button("Synchroniser l’index"):
            reindexer()
        if st.button("Vérifier le seuil"):
            try:
                bilan = api("GET", "evaluation")
                st.write({cle: valeur for cle, valeur in bilan.items() if cle != "detail"})
                if bilan["score_top_min_in"] <= bilan["score_top_max_out"]:
                    st.info("Les scores se recouvrent entre les questions du cours et hors corpus.")
            except httpx.HTTPError:
                st.error("L’évaluation de la recherche est indisponible.")
