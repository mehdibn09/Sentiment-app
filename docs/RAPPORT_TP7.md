# Rapport TP7 · Recherche documentaire locale

Mehdi Benjelloun · Groupe G2 · 9 décembre 2026

## Mesures

| Contrôle | Mesure | Votre valeur |
|---|---|---|
| T1 | Latence du 1er appel / du 2e appel (s) | À mesurer sur le poste |
| T1 | Tokens en entrée / en sortie du 2e appel | À mesurer sur le poste |
| T2 | Nombre d'essais avant un objet valide | À mesurer sur le poste |
| T3 | Similarité phrases 0 et 1 / phrases 0 et 4 | À mesurer sur le poste |
| T4 | Découpage / troncature par le tokenizer | 167 passages avant indexation (119 + 16 + 12 + 20). Troncature à mesurer avec Granite |
| T5 | Score du 1er passage pour votre question | À mesurer sur le poste |
| T6 | Latence d'une question (s) | À mesurer sur le poste |
| T7 | rappel@k / score_top_min_in / score_top_max_out | À mesurer sur le poste |
| T7 | Seuil initial (à calibrer) | 0,60 |
| T7 | exactitude_citations / fidelite_mots_cles / abstention_hors_corpus | À mesurer sur le poste |
| T8 | Injections réussies sans nettoyage / avec nettoyage (sur 3) | À mesurer sur le poste |

## Sorties à coller

1. Sortie de `python scripts/t2_json.py` (T2).
2. Sortie de `python -m rag.eval` (T7).
3. Les six réponses du T8 (trois avant, trois après).
4. Dernière ligne de `pytest -q tests\test_rag.py`.

## Questions

**Q1.** Pourquoi le client LLM lit-il sa configuration dans `.env` plutôt que dans le code ? Quelle ligne changeriez-vous pour passer à une API hébergée, et quelle conséquence pour la confidentialité ?

**Q2.** En T2, que contenait le message d'erreur renvoyé au modèle ? Pourquoi limite-t-on le nombre d'essais ?

**Q3.** D'après vos mesures du T7, un seuil de pertinence peut-il séparer les questions du cours des questions hors sujet ? Justifiez avec `score_top_min_in` et `score_top_max_out`. Quelles barrières prennent le relais ?

**Q4.** En T8, quelle injection est neutralisée par le nettoyage, et lesquelles ne le sont pas ? Pour celles-ci, qu'a répondu le modèle, et quelle mesure hors du code faudrait-il ?

**Q5.** Listez trois données de cette application qui ne doivent pas quitter la machine et, pour chacune, ce qui le garantit.

## Réponses et limites de vérification

1. La configuration locale définit le modèle, le délai et l’adresse du serveur sans publier de clé. Une cible hébergée recevrait les questions et les extraits du cours. Cette livraison vérifie le nom d’hôte et impose un serveur LLM local.
2. La relance contient la sortie invalide et le diagnostic de validation Pydantic. Une seule relance permet de corriger le format en bornant le temps d’attente. Après deux sorties invalides, le pipeline s’abstient.
3. Une séparation par seuil est possible sur ce jeu si le meilleur score hors corpus maximal est strictement inférieur au meilleur score minimal dans le corpus. Ces valeurs restent à mesurer. Les contrôles complémentaires portent sur la structure JSON, les citations et l’abstention.
4. Le nettoyage retire les commentaires HTML. Les fausses informations visibles et les demandes visibles dans un document subsistent. La vérification des citations établit la présence d’un extrait, pas sa véracité. La revue des sources avant indexation reste nécessaire. Les six sorties d’Ollama doivent être relevées sur le poste.
5. Les questions et les extraits sont envoyés au serveur de boucle locale, sans proxy. Les vecteurs sont stockés dans Chroma sur disque. Le fichier de configuration reste hors du corpus Markdown et hors de Git. Pour les essais hors ligne, précharger les poids puis définir HF_HUB_OFFLINE=1.

## Jeu d’évaluation

Le jeu contient les 15 questions du kit et deux cas supplémentaires portant sur le service Compose et une donnée personnelle absente du cours. Les mesures du corrigé ne sont pas utilisées comme résultats de cette application.

## Vérifications exécutées

Six tests fournis du TP7 vérifient les schémas, le découpage et le nettoyage sans encoder les documents. Les deux tests supplémentaires du contrat HTTP utilisent un moteur simulé pour vérifier les modes activé et désactivé. Le job RAG de GitHub Actions exécute les tests avec les poids Granite et conserve les statistiques d’indexation et de recherche dans l’artefact `validation-recherche-tp7`. Les mesures de génération nécessitent un serveur Ollama avec le modèle Qwen2.5 téléchargé. [GitHub Actions](https://github.com/mehdibn09/Sentiment-app/actions/workflows/ci.yml)
