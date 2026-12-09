# Rapport de TP6 : conteneuriser l'API et la déployer avec Docker Compose

Mehdi Benjelloun · Groupe G2 · 9 décembre 2026

Relevés des contrôles T3 à T12. Les mesures locales utilisent une copie archivée du dépôt sous Docker Desktop, moteur 29.10.1. Le test de présence de `.env` utilise un fichier factice contenant uniquement un témoin public. Les temps à froid incluent les téléchargements de dépendances et dépendent du réseau. Le contexte envoyé correspond à la ligne de transfert BuildKit de chaque exécution. BuildKit peut réutiliser des fichiers déjà transférés, ce qui limite la comparaison directe des volumes.

## 1. Mesures

| Mesure | Valeur | Contrôle |
|---|---|---|
| Contexte envoyé à Docker, build v1 sans .dockerignore | 2,07 Mo | T3 |
| Contexte envoyé à Docker, build v1 avec .dockerignore | 8,37 Ko | T3 |
| Fichier .env visible dans l'image v1 construite sans .dockerignore | Oui, fichier témoin vérifié dans `/app/.env` | T3 |
| Taille de l'image v1 avec .dockerignore | 606 400 684 octets | T4 |
| Temps de build v1 à froid | 249,97 s (133,83 s pour le build sans filtre) | T4 |
| Temps de build v1 après modification de api/main.py | 702,50 s | T4 |
| Taille de l'image v2 | Non mesuré sur Docker | T5 |
| Temps de build v2 à froid (s) | Non mesuré sur Docker | T5 |
| Temps de build v2 après modification de api/main.py (s) | Non mesuré sur Docker | T5 |
| Temps de build v2 après modification de requirements-api.txt (s) | Non mesuré sur Docker | T5 |
| Taille de l'image v3 (multi-étapes) | 430 192 165 octets dans GitHub Actions | T7 |

## 2. Test de réception

Les neuf contrôles de réception ont réussi dans GitHub Actions. L’API et Streamlit sont opérationnels, un texte vide est refusé (422), l’API tourne avec l’UID 10001 et son image finale est dépourvue de fichier `.env`. Le relevé est disponible dans l’artefact `validation-tp6`. La comparaison des contextes v1, des temps à froid et de la réutilisation du cache doit être reproduite dans les mêmes conditions. [Exécution GitHub Actions](https://github.com/mehdibn09/Sentiment-app/actions/runs/48347613316)

## 3. Réponses aux questions

1. **Cache.** En v1, une modification du code invalide la couche `COPY . .` et toutes les étapes suivantes, installation comprise. En v2, Docker peut réutiliser la couche des dépendances tant que le fichier de dépendances et les instructions précédentes sont identiques. Modifier ce fichier relance l’installation.
2. **Réseau.** Uvicorn écoute sur toutes les interfaces du conteneur pour recevoir les requêtes du réseau Compose. Le nom DNS `api` désigne le service backend. Dans le conteneur Streamlit, `localhost` désigne Streamlit lui-même. Les ports publiés sur la machine sont limités à la boucle locale.
3. **Taille.** Les distributions scientifiques et leurs bibliothèques natives restent nécessaires à l’exécution. La v3 copie un environnement virtuel construit séparément. Le gain peut être faible avec des roues déjà compilées. Il devient important si le constructeur a besoin de compilateurs et d’objets intermédiaires. La comparaison chiffrée v2/v3 reste à mesurer.
4. **Modèle.** Le montage permet de changer le modèle sans reconstruire l’image et de réutiliser la même image pour plusieurs versions. Il impose de distribuer le fichier séparément et de vérifier sa compatibilité avec scikit-learn. Pour une livraison autonome, embarquer un modèle versionné peut faciliter le retour à une version précise.
5. **Secrets.** Un contexte trop large peut transmettre un secret local au constructeur et copier des caches ou des données privées dans les couches de l’image. Fournir les secrets à l’exécution via un gestionnaire de secrets ou un fichier monté avec des permissions restreintes.

## 4. État du rendu

Les six contrôles de configuration Compose et les neuf contrôles de réception nécessitent Docker. La répartition des contributions est consultable dans l’historique Git du binôme.

Sur le poste de préparation, 14 contrôles de conformité du TP6 ont réussi, dont la prise en compte de MODEL_PATH avec un modèle effectivement généré. Les mesures Docker doivent être ajoutées après exécution.
