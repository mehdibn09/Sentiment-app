# Rapport TP6 — Conteneurisation et déploiement avec Docker Compose

Mehdi Benjelloun · Groupe G2

## Protocole

Les images v1, v2 et v3 ont été construites séquentiellement sur le même runner Ubuntu 24.04, avec Docker Engine 28.0.4 et BuildKit. Les builds à froid utilisent `--no-cache`. Les modifications de code et de dépendances sont des commentaires ajoutés dans une copie isolée du dépôt. Le fichier `.env` du test contient uniquement un marqueur public. Les journaux et les résultats bruts sont disponibles dans l’artefact `mesures-tp6`. [Campagne de mesures](https://github.com/mehdibn09/Sentiment-app/actions/runs/48356058348)

## Résultats

| Contrôle | Mesure | Résultat |
| --- | --- | --- |
| T3 | Contexte transféré, v1 sans `.dockerignore` | 2,06 Mo |
| T3 | Contexte transféré, v1 avec `.dockerignore` | 8,41 Ko |
| T3 | Fichier témoin dans `/app/.env` | Présent sans filtre, absent avec filtre |
| T4 | Taille de la v1 filtrée | 429 051 938 octets |
| T4 | Temps de construction v1 à froid | 10,332 s avec filtre, 19,577 s sans filtre |
| T4 | Temps v1 après modification de `api/main.py` | 10,686 s |
| T5 | Taille de la v2 | 419 077 173 octets |
| T5 | Temps de construction v2 à froid | 10,577 s |
| T5 | Temps v2 après modification de `api/main.py` | 0,277 s |
| T5 | Temps v2 après modification de `requirements-api.txt` | 9,872 s |
| T7 | Taille de la v3 multi-étapes | 430 192 229 octets |
| T7 | Temps de construction v3 à froid | 12,652 s |

Les tailles correspondent à `docker image inspect`. Les deux volumes de contexte correspondent aux transferts affichés par BuildKit. Comme BuildKit peut réutiliser les fichiers déjà transférés, l’écart combine le filtrage et l’état du cache de transfert.

## Réception de la pile finale

Les **9 contrôles de réception** et les tests de conformité Compose ont réussi. L’API et Streamlit répondent à leurs routes de santé. L’API accepte les exemples positif et négatif, refuse un texte vide avec le statut 422 et s’exécute avec l’UID 10001. Son image finale exclut le fichier `.env`. Le relevé figure dans l’artefact `validation-tp6`. [Exécution de la CI](https://github.com/mehdibn09/Sentiment-app/actions/runs/48356058302)

## Réponses aux questions

1. **Cache.** En v1, le changement du code invalide `COPY . .` et relance l’installation des dépendances. En v2, le journal marque `RUN pip install` comme `CACHED` après modification du code. La modification de `requirements-api.txt` invalide cette couche et relance l’installation.
2. **Réseau.** Uvicorn écoute sur toutes les interfaces du conteneur pour servir le réseau Compose. Streamlit appelle le service via le nom DNS `api`. Les ports publiés sur la machine sont limités à la boucle locale.
3. **Taille.** La v3 est environ 11,1 Mo plus grande que la v2 dans ce relevé. La construction multi-étapes isole l’installation dans un constructeur puis copie l’environnement virtuel. Les distributions scientifiques et leurs bibliothèques restent nécessaires à l’exécution. Sur cette application installée à partir de roues, le découpage des étapes facilite l’isolation sans gain de taille observé.
4. **Modèle.** Compose monte le modèle en lecture seule. On peut changer son fichier sans reconstruire l’image. Il faut distribuer l’artefact de modèle avec sa version de scikit-learn compatible.
5. **Secrets.** Le test avec le fichier témoin confirme qu’un contexte trop large peut diffuser un fichier de configuration dans l’image. Les secrets de déploiement doivent être fournis au démarrage via un gestionnaire de secrets ou un fichier monté avec des permissions adaptées.
