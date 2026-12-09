# Sentiment-app

Sentiment-app analyse des avis clients en français, un par un ou par fichier, depuis une interface Streamlit reliée à une API FastAPI. Le classifieur renvoie un sentiment positif ou négatif. Si son score est inférieur à 0,60, l’API renvoie `INDETERMINE`.

La version **0.7.0** propose aussi un onglet **Documents du cours**. Il permet de poser une question en français et de retrouver les passages du cours qui justifient la réponse.

Projet du cours *Développement et Déploiement d'applications intelligentes*, réalisé par [Mehdi Benjelloun](https://github.com/mehdibn09) et [Oussama Kamil](https://github.com/oussamak05), groupe G2.

## Lancer l’analyse de sentiment avec Docker (TP6)

Sous Windows, installer Python 3.11 et démarrer Docker Desktop en mode conteneurs Linux. Depuis la racine du dépôt, ouvrir PowerShell et entraîner le modèle de démonstration. Le script crée le fichier `models/sentiment.joblib`, que l’API charge au démarrage.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[ui]"
.\.venv\Scripts\python.exe src/make_demo.py
.\.venv\Scripts\python.exe src/train.py
```

Préparer la configuration locale et lancer les services.

```powershell
if (!(Test-Path .env)) { Copy-Item .env.example .env }
docker compose up --build --wait
```

Avec les ports par défaut, ouvrir [Streamlit](http://localhost:8501) et saisir « Livraison rapide, produit conforme » dans l’onglet **Un avis**. La [documentation interactive de l’API](http://localhost:8000/docs) permet de tester les routes directement. Pour arrêter les services, exécuter `docker compose down`.

## Interroger les documents du cours (TP7)

Le projet découpe les fichiers Markdown de `data/corpus/` en passages, calcule leurs représentations avec Granite et les indexe dans ChromaDB. Pour chaque question, Ollama génère une réponse à partir des passages retrouvés. L’application vérifie les extraits cités et peut s’abstenir lorsque les sources sont insuffisantes.

Après avoir préparé le modèle de sentiment, arrêter la pile Docker pour libérer le port 8000. Suivre la section **Lancer le TP7 sur le poste** du [guide Windows](DEMARRAGE.md) pour télécharger les modèles, créer l’index et démarrer l’API locale avec `RAG_ENABLED=1`.

Dans **Documents du cours**, essayer « Quel service Compose héberge le classifieur ? ». La même question peut être envoyée à `POST /v1/rag/ask`. Le [jeu d’évaluation](data/eval/questions.jsonl) contient 17 questions pour évaluer la recherche, les citations et l’abstention.

## Reproduire le parcours MLOps (TP5)

Le parcours TP5 entraîne un modèle à trois classes (`positif`, `negatif`, `neutre`). DVC reproduit le pipeline et MLflow suit les expériences et la promotion du modèle. Les données et les modèles de ce parcours se trouvent dans `data/tp5/` et `models/tp5/`. Les commandes figurent dans le [guide TP5](TP5-MLOPS.md) et les résultats dans le [rapport MLOps](RAPPORT.md).

## Documentation et vérifications

| Objectif | Ressource |
| --- | --- |
| Installer l’application, lancer les services et reproduire les évaluations | [Guide de démarrage](DEMARRAGE.md) |
| Comprendre le modèle de sentiment, ses performances et ses limites | [Fiche modèle](docs/fiche-modele.md) |
| Reproduire les contrôles Docker et consulter les mesures du TP6 | [Protocole Windows](docs/consignes/tp6/TP6_marche_a_suivre_WINDOWS.md) · [Rapport TP6](docs/RAPPORT_TP6.md) |
| Évaluer la recherche documentaire et consulter les mesures du TP7 | [Protocole TP7](docs/consignes/tp7/TP7_marche_a_suivre.md) · [Rapport TP7](docs/RAPPORT_TP7.md) |
| Consulter les contrôles automatiques du paquet Python, de Docker et du RAG | [GitHub Actions](https://github.com/mehdibn09/Sentiment-app/actions/workflows/ci.yml) |
| Retrouver le cadrage initial et les guides pratiques | [Fiches de cadrage](docs/cadrage/) · [Guide TP1](MARCHE-A-SUIVRE.md) · [Aide Git](AIDE-GIT.md) · [Dépannage](DEPANNAGE.md) |
