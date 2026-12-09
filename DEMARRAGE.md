# Démarrer Sentiment-app sous Windows

Mehdi Benjelloun · G2

## 1. Préparer le modèle de sentiment

Extraire le ZIP. Ouvrir PowerShell dans le dossier contenant ce document. Installer Python 3.11 et démarrer Docker Desktop en mode conteneurs Linux.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[ui]"
.\.venv\Scripts\python.exe src/make_demo.py
.\.venv\Scripts\python.exe src/train.py
```

Ces commandes génèrent les avis de démonstration puis le modèle binaire attendu dans `models/sentiment.joblib`. Pour le parcours distinct MLflow et DVC, consulter [TP5-MLOPS.md](TP5-MLOPS.md).

## 2. Lancer le TP6

```powershell
if (!(Test-Path .env)) { Copy-Item .env.example .env }
docker compose up --build --wait
```

Ouvrir [Streamlit](http://localhost:8501) et [la documentation FastAPI](http://localhost:8000/docs). Dans Streamlit, analyser « Livraison rapide, produit conforme, très satisfait ». Le backend accepte aussi les avis en lot via le client Streamlit. Le profil de suivi démarre avec `docker compose --profile tracking up -d`.

Pour exécuter les neuf contrôles de réception et arrêter la pile à la fin, lancer la commande suivante.

```powershell
.\.venv\Scripts\python.exe scripts/smoke_test.py
```

Les mesures de taille, de cache et de durée sont détaillées dans [la marche à suivre Windows](docs/consignes/tp6/TP6_marche_a_suivre_WINDOWS.md). Les consigner dans [le rapport TP6](docs/RAPPORT_TP6.md).

## 3. Lancer le TP7 sur le poste

Arrêter la pile avec `docker compose down` pour libérer le port 8000. Démarrer Ollama. Dans PowerShell, en restant à la racine du projet, installer les dépendances et télécharger les deux modèles une première fois.

```powershell
ollama pull qwen2.5:3b
.\.venv\Scripts\python.exe -m pip install torch --index-url https://download.pytorch.org/whl/cpu
.\.venv\Scripts\python.exe -m pip install -e ".[rag]" pytest
.\.venv\Scripts\python.exe -c "from rag.index import Embedder; Embedder()"
$env:HF_HUB_OFFLINE = "1"
$env:RAG_ENABLED = "1"
$env:MODEL_PATH = (Resolve-Path models/sentiment.joblib).Path
.\.venv\Scripts\python.exe -m rag.ingest
.\.venv\Scripts\python.exe -m uvicorn api.main:app --host 127.0.0.1 --port 8000
```

Dans un deuxième terminal à la racine, lancer l’interface connectée à cette API.

```powershell
.\.venv\Scripts\python.exe -m streamlit run ui/app.py
```

Ouvrir l’onglet **Documents du cours** ou interroger `POST /v1/rag/ask` dans Swagger. Exemple de corps JSON : `{"question":"Quel service Compose héberge le classifieur ?","k":4}`. Le serveur peut s’abstenir si les passages retrouvés sont insuffisants.

## 4. Reproduire les évaluations

Dans le terminal de mesure, après téléchargement des poids, exécuter les commandes suivantes. Garder Ollama actif pour l’évaluation complète.

```powershell
$env:HF_HUB_OFFLINE = "1"
.\.venv\Scripts\python.exe -m pytest -q tests/test_rag.py
.\.venv\Scripts\python.exe -m rag.eval --recherche
.\.venv\Scripts\python.exe -m rag.eval
```

Le protocole T1 à T8 figure dans [la marche à suivre TP7](docs/consignes/tp7/TP7_marche_a_suivre.md). Reporter les sorties observées dans [le rapport TP7](docs/RAPPORT_TP7.md). Après l’exercice T8, retirer le document de test du corpus et reconstruire l’index avec `python -m rag.ingest --vider`.
