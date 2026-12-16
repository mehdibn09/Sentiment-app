# Sentiment-app

Application pédagogique d’analyse d’avis clients en français et de recherche dans les documents du cours. L’interface Streamlit permet de classer un avis, de traiter un fichier CSV et de poser une question au corpus. FastAPI expose les mêmes fonctionnalités aux clients HTTP.

[![Intégration continue](https://github.com/mehdibn09/Sentiment-app/actions/workflows/ci.yml/badge.svg)](https://github.com/mehdibn09/Sentiment-app/actions/workflows/ci.yml)

**Version 0.7.0 · Groupe G2 · TP1 à TP7**

Cours *Développement et Déploiement d’applications intelligentes*

| Membre | GitHub |
| --- | --- |
| Mehdi Benjelloun | [@mehdibn09](https://github.com/mehdibn09) |
| Oussama Kamil | [@oussamak05](https://github.com/oussamak05) |

## Démonstration

**Analyse d’un avis.** Le modèle affiche son verdict et son score de confiance. Sous 60 %, l’API renvoie `INDETERMINE` pour laisser la décision à un humain.

![Interface Streamlit montrant le résultat de la classification d’un avis de démonstration](docs/captures/interface-avis.png)

<details>
<summary>Analyse d’un fichier CSV</summary>

Le fichier contient une colonne `review`. L’application affiche un résumé, la répartition des verdicts, la distribution des scores et un tableau exportable en CSV.

![Interface Streamlit après l’analyse du fichier d’exemple](docs/captures/interface-lot.png)

</details>

<details>
<summary>Recherche dans les documents du cours</summary>

L’onglet accepte une question en français. Après activation du RAG, les réponses peuvent inclure des extraits et leurs références. La capture montre le formulaire avant exécution de la requête.

![Onglet Documents du cours avec une question saisie](docs/captures/interface-documents.png)

</details>

## Cadrage

Le projet répond au besoin d’une équipe de relation client qui souhaite repérer rapidement les avis négatifs et les traiter en priorité. Le TP1 compare les approches à partir de quatre critères : disponibilité des étiquettes, vérifiabilité des résultats, coût par requête et conséquence d’une erreur.

| Cas étudié | Approche retenue | Justification |
| --- | --- | --- |
| Ordonnances incomplètes | Règles métier | Vérifier des champs obligatoires selon une logique déterministe et traçable. [Fiche pharmacie](docs/cadrage/cas1-pharmacie.md) |
| Règlement intérieur | Recherche augmentée par génération (RAG) | Répondre à partir de documents et citer l’article pertinent. [Fiche règlement](docs/cadrage/cas2-reglement.md) |
| Priorisation des avis négatifs | Apprentissage supervisé | Exploiter les notes comme étiquettes, traiter un volume élevé et permettre la requalification humaine. [Fiche avis](docs/cadrage/cas3-avis-negatifs.md) |

Le troisième cas constitue le fil rouge de l’application. La fiche de cadrage fixe un rappel minimal de **0,90 sur les avis négatifs**, car manquer un client mécontent retarde sa prise en charge. Le TP7 applique ensuite le principe du deuxième cas aux documents du cours. [Grille de décision](docs/cadrage/GRILLE-DE-DECISION.md) · [Compte rendu du binôme](docs/compte-rendu.md)

## Architecture

```mermaid
flowchart LR
    UI["Interface Streamlit"] -->|"HTTP · JSON"| API["API FastAPI"]
    API -->|"Prédiction"| ML["TF-IDF et régression logistique"]
    Art["Modèle joblib"] --> ML
    API -->|"Recherche documentaire"| RAG["Pipeline RAG"]
    Corpus["Corpus Markdown"] --> Ingest["Découpage et embeddings Granite"]
    Ingest --> Chroma["Index ChromaDB"]
    RAG --> Chroma
    RAG --> Ollama["Ollama · Qwen2.5"]
```

- **Classifier les avis.** Le pipeline scikit-learn assemble une vectorisation TF-IDF avec des n-grammes de un à trois mots et une régression logistique équilibrée. L’API charge le modèle entraîné au démarrage.
- **Interroger le corpus.** Granite encode les passages et les questions. ChromaDB retrouve les passages proches. Ollama génère une réponse structurée à partir du contexte, puis le pipeline vérifie que les extraits cités figurent dans les passages retrouvés. Il peut s’abstenir lorsque les sources sont insuffisantes.
- **Reproduire les expériences.** Le parcours MLOps utilise DVC et MLflow pour un modèle à trois classes (`positif`, `negatif`, `neutre`). L’API principale utilise le modèle binaire avec abstention. [Guide MLOps](TP5-MLOPS.md)

## Installation et démarrage

Les documents du 16 décembre sont archivés avec les [prérequis du TP7](docs/consignes/decembre/TP7_prerequis.md) et la [synthèse TP6/TP7](docs/consignes/decembre/TP6_TP7_synthese.md). Les commandes ci-dessous utilisent les chemins et les réglages de Sentiment-app. Les rapports contiennent les mesures de ce dépôt.

### Analyse de sentiment avec Docker Compose

Sous Windows, prévoir **Git, Python 3.11 et Docker Desktop** en mode conteneurs Linux. Depuis PowerShell :

```powershell
git clone https://github.com/mehdibn09/Sentiment-app.git
cd Sentiment-app
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[ui]"
.\.venv\Scripts\python.exe src/make_demo.py
.\.venv\Scripts\python.exe src/train.py
if (!(Test-Path .env)) { Copy-Item .env.example .env }
docker compose up --build --wait
```

Le script d’entraînement crée `models/sentiment.joblib`. Compose monte le dossier des modèles en lecture seule dans l’API. Avec les ports par défaut, l’interface est disponible sur [localhost:8501](http://localhost:8501) et Swagger sur [localhost:8000/docs](http://localhost:8000/docs). Le service MLflow peut être activé avec le profil `tracking`.

Pour tester le traitement par lot, importer [le fichier CSV d’exemple](data/sample_reviews.csv). Pour arrêter les services, exécuter `docker compose down`. [Guide de démarrage Windows](DEMARRAGE.md)

### Recherche documentaire locale

Préparer le modèle de sentiment avec les commandes précédentes. Si Compose tourne, l’arrêter pour libérer le port 8000. Installer et démarrer Ollama, puis exécuter les commandes suivantes à la racine du dépôt.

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

Dans un second terminal PowerShell à la racine, lancer l’interface dédiée au TP7.

```powershell
.\.venv\Scripts\python.exe -m streamlit run ui/rag_app.py --server.address 127.0.0.1 --server.port 8502
```

Sur [localhost:8502](http://127.0.0.1:8502), l’onglet **Interroger** affiche la réponse ou l’abstention, les citations vérifiées et les scores de recherche. L’onglet **Corpus** permet de gérer les fichiers Markdown, de synchroniser l’index et de comparer le seuil aux scores mesurés. L’interface générale `ui/app.py` propose toujours l’onglet **Documents du cours**.

Le seuil par défaut de ce dépôt est `0.60`. Le relevé de référence donne un score minimal de `0.59` pour les questions du cours et un score maximal de `0.74` hors corpus. La valeur `0.65` dans la synthèse correspond à une autre mesure. [Configuration RAG](.env.rag.example) · [Rapport TP7](docs/RAPPORT_TP7.md)

## API

| Méthode | Route | Résultat |
| --- | --- | --- |
| GET | `/health` | État de l’API et du modèle |
| POST | `/predict` | Étiquette et confiance pour un avis |
| GET | `/v1/rag/evaluation` | Mesures de recherche et seuil actif, sans génération |
| GET | `/v1/rag/stats` | Taille de l’index et modèle de génération |
| POST | `/v1/rag/ingest` | Indexation du corpus Markdown |
| POST | `/v1/rag/ask` | Réponse, citations et passages retrouvés |

Les routes documentaires nécessitent `RAG_ENABLED=1`. On peut essayer la classification dans [Swagger](http://localhost:8000/docs) avec le corps suivant pour `POST /predict`.

```json
{"text": "Livraison rapide, produit conforme, très satisfait."}
```

## Évaluation et limites

Le modèle de démonstration utilise **192 avis synthétiques distincts** après déduplication des 290 avis générés. La séparation stratifiée (graine 42) réserve 153 avis à l’entraînement et 39 au test. Les réglages sont choisis par validation croisée sur l’entraînement. Les résultats ci-dessous proviennent du jeu de test de démonstration. [Mesures versionnées](models/metrics.json) · [Fiche modèle](docs/fiche-modele.md)

| Indicateur | Valeur |
| --- | ---: |
| F1 macro | 0,9229 |
| Exactitude | 92,31 % |
| Rappel de la classe négative | 100 % (19 sur 19) |

Le jeu synthétique peut surestimer les performances sur des avis réels. L’audit montre une baisse d’exactitude sur les avis qui contiennent un retournement, comme « bon produit, mais livraison décevante ». Le score de confiance reste non calibré. Le projet fournit des scripts d’explicabilité et d’audit des biais pour examiner ces erreurs. [Fiche modèle](docs/fiche-modele.md) · [Explicabilité](src/expliquer.py) · [Audit](src/biais.py)

Pour le RAG, le jeu de 17 questions sert à mesurer le rappel de recherche, la validité des citations et l’abstention hors corpus. Une citation vérifiable ancre la réponse dans un document dont la qualité reste à contrôler. Sur le jeu de démonstration, le rappel@4 vaut 1,00. Le modèle produit une citation attendue pour 3 questions du cours sur 11 et s’abstient sur les 6 questions hors corpus. Le rapport détaille aussi les latences et les essais de nettoyage des sources. [Jeu d’évaluation](data/eval/questions.jsonl) · [Rapport TP7](docs/RAPPORT_TP7.md)

## Structure du dépôt

| Chemin | Contenu |
| --- | --- |
| `api/`, `ui/` | Routes FastAPI, interface Streamlit et client HTTP |
| `src/`, `sentiment_app/` | Préparation des données, entraînement, évaluation, explicabilité et paquet Python |
| `rag/`, `llm/` | Découpage, indexation, recherche, citations, évaluation et client Ollama |
| `data/`, `models/` | Données d’exemple, corpus, jeu d’évaluation et métriques |
| `dvc.yaml`, `params.yaml`, `MLproject` | Pipeline de données, paramètres et suivi des expériences |
| `Dockerfile`, `ui/Dockerfile`, `docker-compose.yml` | Images et services de déploiement |
| `tests/`, `scripts/`, `.github/workflows/` | Tests, outils de lancement et intégration continue |
| `docs/`, `notebooks/` | Cadrage, rapports, protocoles, captures et notebooks |

Le modèle entraîné, la base ChromaDB locale et les fichiers de configuration `.env` sont générés ou renseignés sur le poste. [Règles Git](.gitignore)

## Progression des TP et validation

| TP | Travail réalisé | Documentation |
| --- | --- | --- |
| 1 | Cadrage, environnement et pratiques Git | [Guide TP1](MARCHE-A-SUIVRE.md) |
| 2 | Préparation des avis, entraînement et évaluation du modèle | [Guide TP2](MARCHE-A-SUIVRE-TP2.md) |
| 3 | API FastAPI et première interface Streamlit | [Guide TP3](MARCHE-A-SUIVRE-TP3.md) |
| 4 | Qualité logicielle, tests et analyse du seuil | [Guide TP4](MARCHE-A-SUIVRE-TP4.md) |
| 5 | Analyse en lot et parcours MLOps avec MLflow et DVC | [Guide Streamlit](MARCHE-A-SUIVRE-TP5.md) · [Guide MLOps](TP5-MLOPS.md) |
| 6 | Paquet Python et déploiement avec Docker Compose | [Rapport TP6](docs/RAPPORT_TP6.md) · [Protocole Windows](docs/consignes/tp6/TP6_marche_a_suivre_WINDOWS.md) |
| 7 | Recherche documentaire locale avec Granite, ChromaDB et Ollama | [Rapport TP7](docs/RAPPORT_TP7.md) · [Protocole TP7](docs/consignes/tp7/TP7_marche_a_suivre.md) |

La CI vérifie le paquet Python, les services Docker, la recherche documentaire et la reproduction du pipeline DVC jusqu’à une prédiction depuis le registre MLflow. Le workflow **Mesures TP6 et TP7** reproduit les benchmarks Docker et les essais Ollama et publie les sorties brutes. [GitHub Actions](https://github.com/mehdibn09/Sentiment-app/actions) · [Journal du projet](docs/journal-tp1-tp6.md)
