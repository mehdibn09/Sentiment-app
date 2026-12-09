# Rapport de TP6 : conteneuriser l'API et la déployer avec Docker Compose

Mehdi Benjelloun · Groupe G2 · 9 décembre 2026

Remplissez ce fichier au fil du TP (contrôles T3 à T12). Les valeurs servent à répondre aux questions de la fin.

## 1. Mesures

| Mesure | Valeur | Contrôle |
|---|---|---|
| Contexte envoyé à Docker, build v1 sans .dockerignore | Non mesuré sur Docker | T3 |
| Contexte envoyé à Docker, build v1 avec .dockerignore | Non mesuré sur Docker | T3 |
| Fichier .env visible dans l'image v1 construite sans .dockerignore (oui/non) | Non mesuré sur Docker | T3 |
| Taille de l'image v1 | Non mesuré sur Docker | T4 |
| Temps de build v1 à froid (s) | Non mesuré sur Docker | T4 |
| Temps de build v1 après modification de api/main.py (s) | Non mesuré sur Docker | T4 |
| Taille de l'image v2 | Non mesuré sur Docker | T5 |
| Temps de build v2 à froid (s) | Non mesuré sur Docker | T5 |
| Temps de build v2 après modification de api/main.py (s) | Non mesuré sur Docker | T5 |
| Temps de build v2 après modification de requirements-api.txt (s) | Non mesuré sur Docker | T5 |
| Taille de l'image v3 (multi-étapes) | Non mesuré sur Docker | T7 |

## 2. Test de réception

Le job Docker de GitHub Actions lance le test de réception, vérifie la configuration Compose et conserve les sorties dans l’artefact `validation-tp6`. La comparaison des contextes v1, des temps à froid et de la réutilisation du cache doit être reproduite dans les mêmes conditions. [GitHub Actions](https://github.com/mehdibn09/Sentiment-app/actions/workflows/ci.yml)

## 3. Réponses aux questions

1. **Cache.** En v1, une modification du code invalide la couche `COPY . .` et toutes les étapes suivantes, installation comprise. En v2, Docker peut réutiliser la couche des dépendances tant que le fichier de dépendances et les instructions précédentes sont identiques. Modifier ce fichier relance l’installation.
2. **Réseau.** Uvicorn écoute sur toutes les interfaces du conteneur pour recevoir les requêtes du réseau Compose. Le nom DNS `api` désigne le service backend. Dans le conteneur Streamlit, `localhost` désigne Streamlit lui-même. Les ports publiés sur la machine sont limités à la boucle locale.
3. **Taille.** Les distributions scientifiques et leurs bibliothèques natives restent nécessaires à l’exécution. La v3 copie un environnement virtuel construit séparément. Le gain peut être faible avec des roues déjà compilées. Il devient important si le constructeur a besoin de compilateurs et d’objets intermédiaires. La comparaison chiffrée v2/v3 reste à mesurer.
4. **Modèle.** Le montage permet de changer le modèle sans reconstruire l’image et de réutiliser la même image pour plusieurs versions. Il impose de distribuer le fichier séparément et de vérifier sa compatibilité avec scikit-learn. Pour une livraison autonome, embarquer un modèle versionné peut faciliter le retour à une version précise.
5. **Secrets.** Un contexte trop large peut transmettre un secret local au constructeur et copier des caches ou des données privées dans les couches de l’image. Fournir les secrets à l’exécution via un gestionnaire de secrets ou un fichier monté avec des permissions restreintes.

## 4. État du rendu

Les six contrôles de configuration Compose et les neuf contrôles de réception nécessitent Docker. La répartition des contributions est consultable dans l’historique Git du binôme.

Sur le poste de préparation, 14 contrôles de conformité du TP6 ont réussi, dont la prise en compte de MODEL_PATH avec un modèle effectivement généré. Les mesures Docker doivent être ajoutées après exécution.
