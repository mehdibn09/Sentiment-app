"""API REST du classifier de sentiment (TP3).

Lancer : uvicorn api.main:app --reload
Doc    : http://localhost:8000/docs
"""
import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from api.model import MODELE, charger_modele, load_model
from api.rag_router import router as rag_router
from api.schemas import HealthResponse, PredictRequest, PredictResponse

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("sentiment_api")

__all__ = ["MODELE", "app", "charger_modele"]


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Charge le modèle une seule fois, avant la première requête."""
    logger.info("Démarrage de l'API...")
    app.state.model = load_model(MODELE)
    logger.info("Modèle chargé avec succès : %s", app.state.model.model_name)
    if os.getenv("RAG_ENABLED") == "1":
        from rag.generate import RagPipeline
        app.state.rag = RagPipeline()
    yield
    app.state.rag = None
    logger.info("Arrêt de l'API")


app = FastAPI(
    title="Sentiment Analysis API",
    description="Classifie le sentiment d'un avis en français (modèle du TP2), avec abstention sous le seuil.",
    version="1.1.0",
    lifespan=lifespan,
)

app.include_router(rag_router)

# CORS : indispensable pour un frontend web (TP5). En production, lister les domaines autorisés.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _classifier():
    clf = getattr(app.state, "model", None)
    if clf is None:
        raise HTTPException(status_code=503, detail="Modèle non chargé")
    return clf


@app.get("/", summary="Accueil")
async def root():
    return {"message": "Sentiment Analysis API", "docs": "/docs", "health": "/health"}


@app.get("/health", response_model=HealthResponse, summary="Santé de l'API")
async def health_check():
    """Répond 200 si le modèle est chargé, 503 sinon. Appelé par les outils de déploiement (TP4)."""
    return {"status": "OK", "model": _classifier().model_name}


@app.post("/predict", response_model=PredictResponse, summary="Classifier un texte")
async def predict(request: PredictRequest):
    """Renvoie le sentiment (POSITIVE ou NEGATIVE) et la confiance.

    - label INDETERMINE (200) : confiance sous le seuil d'abstention, un humain doit trancher
    - 422 : texte vide, fait de blancs ou trop long (validation Pydantic, liste d'erreurs standard)
    - 503 : modèle non chargé
    - 500 : erreur inattendue (journalisée côté serveur, jamais renvoyée au client)
    """
    clf = _classifier()
    try:
        result = clf.predict(request.text)
    except Exception:
        logger.exception("Erreur lors de la prédiction")
        raise HTTPException(status_code=500, detail="Erreur interne du serveur") from None
    logger.info("predict: %s (%.2f)", result["label"], result["score"])
    return result


if __name__ == "__main__":  # pragma: no cover  (lancement manuel de uvicorn, hors tests)
    import uvicorn

    uvicorn.run("api.main:app", host="0.0.0.0", port=8000, log_level="info")
