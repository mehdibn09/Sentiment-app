# Fiche modèle — Sentiment-app

## Identité du modèle
Sentiment-app 0.7.0, réalisé par Mehdi Benjelloun et Oussama Kamil. Pipeline TF-IDF (n-grammes de un à trois mots, min_df=1) et régression logistique équilibrée (C=4) ; graine 42. Modèle local : models/sentiment.joblib.

## Usage prévu
Démonstration pédagogique de classification binaire d'avis clients en français. L'API et l'interface facilitent un premier tri, soumis à une vérification humaine en cas d'incertitude.

## Usages exclus
Décisions autonomes affectant une personne, diagnostic médical, évaluation d'employés et classement de tickets IT sans réentraînement. Les langues et domaines non évalués ne sont pas couverts.

## Données d'entraînement
Le générateur produit 290 avis synthétiques. Après normalisation de la casse et des espaces, la déduplication laisse 192 avis. Un texte portant des étiquettes contradictoires est écarté. Le découpage stratifié (graine 42) réserve 153 avis à l’entraînement et 39 au test. La TF-IDF apprend son vocabulaire sur l’entraînement. Le corpus est synthétique.


## Performances mesurées
Les 24 possibilités combinent des n-grammes de 1, 2 ou 3 mots au maximum, un min_df de 1 ou 2 et un C de 0,5, 1, 2 ou 4. Le meilleur réglage donne un F1 macro moyen de 0,840 en validation croisée à cinq plis, sur l’entraînement uniquement. Sur le test de 39 avis, F1 macro de 0,923, exactitude de 0,9231 et rappel négatif de 1,000 (19 sur 19). Le modèle atteint le seuil de F1 de 0,85 sur ce petit test synthétique. Au seuil de confiance de 0,60, 32 avis sont classés correctement et 7 sont renvoyés à une vérification humaine.


## Limites connues
Le sac de mots traite mal l'ironie, les négations et les retournements. Le score de confiance n'est pas une probabilité calibrée de justesse. Un texte hors vocabulaire peut produire une prédiction sans pertinence. Le seuil d'abstention de l'API est 0.60 ; un score égal au seuil reste accepté.

## Biais mesurés
Sur le test synthétique, l’exactitude avant abstention est de 1,000 pour les 22 avis directs et de 0,824 pour les 17 avis avec retournement. Les trois erreurs concernent des retournements et déclenchent une abstention au seuil de 0,60. Les 21 avis de 14 mots ou moins atteignent une exactitude de 0,952, contre 0,889 pour les 18 avis plus longs. La longueur et le retournement se recouvrent dans ce petit échantillon. Les critères utilisés sont textuels. Sur le jeu d’or, « Moyen, sans plus » reste une erreur franche du modèle réentraîné.


## Explicabilité
Le script src/expliquer.py calcule les contributions linéaires à partir du TF-IDF moyen des 153 avis d’entraînement, sous une hypothèse d’indépendance des variables. Pour l’avis mitigé d’exemple, les contributions présentes négatives totalisent −0,9287 et les positives +1,6547. Avec la base et les termes absents, la sortie vaut +0,6846, soit une confiance du modèle de 0,6648 pour la classe positive. Pour un autre corpus, il faut fournir sa référence d’entraînement.


## Conditions d'usage
Lancer l'API avec un modèle local de confiance uniquement : joblib peut exécuter du code au chargement. Sous 0.60, faire trancher un humain ; un humain reste responsable des décisions finales. Ne pas déposer d'avis confidentiels dans le dépôt ni dans les captures. L'API accepte de 1 à 2000 caractères non blancs.

## Maintenance
Après changement des données ou du modèle : réentraîner, recalculer metrics.json, rejouer l'audit des biais et l'explicabilité, actualiser cette fiche et exécuter pytest. Conserver les versions des dépendances, le corpus de référence et les preuves. La CI GitHub et les captures sur les postes du binôme restent à vérifier séparément. Les distributions déjà livrées doivent être reconstruites pour contenir les nouveaux graphiques.
