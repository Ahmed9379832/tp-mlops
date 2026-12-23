# TP 8 — Techniques XAI : compte rendu

Auteurs : Ahmed Slimi et [binôme]. Scripts : `src/`. Images : `reports/*.png`. Sorties : `captures/tp08/`.
Fiche modèle : `MODEL_CARD.md`, journalisée dans MLflow (expérience `tp8-explicabilite`, run `xai-foret-v1`).

> **Écart avec l'énoncé.** Mme Benali obtient **0,6738** et non 0,8899. Cause : notre jeu de données est la v2 du TP 4, où
> les montants ont été multipliés par 1,3. Pour notre modèle, 1 800 MAD est donc un montant moins élevé que dans l'énoncé.
> Preuve : avec 1 800 × 1,3 = 2 340 MAD, le modèle donne exactement 0,8899, avec les mêmes contributions SHAP que l'énoncé.
> Les résultats globaux (F1, importances, équité) sont identiques, car les arbres ne regardent que l'ordre des valeurs.

## Phrase et contrefactuel pour Mme Benali

> « Votre paiement de 1 800 MAD a été mis en attente et sera vérifié par un conseiller. Les deux raisons principales sont
> qu'il a été effectué de nuit et que son montant est élevé par rapport aux opérations habituelles. »

> **Contrefactuel** : « Le même paiement effectué en journée n'aurait pas été signalé » (probabilité 0,035 au lieu de 0,674).

## Stabilité de LIME (5 graines)

| Graine | 500 voisins : montant / nuit / ancienneté / fréquence | 2 000 voisins : montant / nuit / ancienneté / fréquence |
|---|---|---|
| 0 | +0,457 / +0,241 / −0,009 / −0,038 | +0,483 / +0,181 / +0,026 / +0,000 |
| 1 | +0,497 / +0,242 / +0,057 / −0,021 | +0,429 / +0,235 / +0,032 / −0,038 |
| 2 | +0,402 / +0,204 / −0,000 / −0,025 | +0,439 / +0,179 / +0,024 / +0,011 |
| 3 | +0,380 / +0,188 / +0,012 / −0,031 | +0,455 / +0,204 / +0,019 / −0,016 |
| 4 | +0,476 / +0,185 / −0,008 / −0,039 | +0,455 / +0,227 / +0,034 / −0,003 |

## Équité par groupe (groupe fictif du TP)

| Groupe | Taux d'alerte | Fausses alertes | Rappel | Taux réel de fraude |
|---|---|---|---|---|
| A | 0,0783 | 0,0108 | 0,8462 | 0,0807 |
| B | 0,1506 | 0,0213 | 0,8551 | 0,1551 |
| Écart | 0,0723 | 0,0105 | 0,0089 | |

## Le même dossier, cinq outils (étape 15)

| Outil | Prédiction | Deux causes principales | Forme | Exacte ? | Code |
|---|---|---|---|---|---|
| Forêt + SHAP | 0,674 | nuit +0,30, montant +0,17 | probabilité | exacte | Python |
| Forêt + LIME (500 voisins, graine 0) | 0,674 | montant +0,46, nuit +0,24 | règle | approchée | Python |
| EBM (InterpretML) | 0,928 | nuit +4,37, montant +4,13 | log-cote | exacte | Python |
| Orange, Explain | 0,778 | nuit +0,29, montant +0,25 | probabilité | exacte | sans code |
| H2O XGBoost | 0,897 | nuit +3,24, montant +1,38 | log-cote | exacte | Python + serveur H2O |

Les cinq outils désignent les deux mêmes causes : la nuit et le montant. L'ordre et les valeurs changent, car les modèles et les
unités sont différents.

## Étape 12 — Orange, les mêmes explications sans code

Workflow : `workflows/explication-tp8.ows`. Valeurs : `captures/tp08/12_orange.txt`. Captures : `12_orange_*.png`.

| Relevé | Notre valeur | Énoncé |
|---|---|---|
| Prédiction pour Mme Benali | 0,778 | 0,91 |
| Valeur de base | 0,107 | 0,11 |
| montant = 1800 | +0,251 | +0,38 |
| nuit=1 et nuit=0 | +0,160 et +0,129 (total +0,289) | +0,17 et +0,18 (total +0,36) |
| ancienneté = 30 | +0,115 | +0,09 |
| freq_24h = 4 | +0,016 | −0,03 |
| Feature Importance (baisse d'AUC) | montant 0,275 > nuit 0,094 > freq_24h 0,083 > ancienneté 0,058 | identique |

- L'écart sur Mme Benali a la même cause que plus haut : avec 2 340 MAD, le modèle d'Orange donne **0,915**, comme l'énoncé.
- **Explain Model** : les montants élevés poussent vers la fraude, une ancienneté élevée protège, les paiements de nuit sont à droite.
- **ICE sur le montant** : la courbe moyenne passe de 0,01 pour les petits montants à environ 0,82 pour les plus élevés, avec une montée
  rapide entre 1 000 et 5 000 MAD. Elle n'est pas parfaitement régulière (creux vers 6 500 MAD, où il y a peu de données).
- Orange découpe `nuit` en deux colonnes : il faut additionner leurs contributions.

**Comment cela a été fait.** Sur ce poste, Smart App Control bloque des composants compilés d'Orange. Le workflow a donc été construit
et calculé par un script, avec les vrais widgets d'Orange 3.41, dans un conteneur Linux (`workflows/orange/`), et non à la souris. Pour refaire :

    docker build -t orange-tp8 workflows/orange
    docker run --rm -v "${PWD}:/tp" orange-tp8 sh workflows/orange/lancer.sh

Pour l'ouvrir dans Orange : File > Open, et accepter le chargement des réglages si Orange le demande. Si un widget File affiche
« iris », y choisir de nouveau `data/transactions.csv` (fraude en target) ou `workflows/benali.csv`.

## Étape 13 — H2O
Importances relatives : montant 1,000 ; ancienneté 0,533 ; freq_24h 0,487 ; nuit 0,285. Mme Benali : P = 0,897 ; log-cotes : nuit
+3,235, montant +1,376, ancienneté +0,738, fréquence −0,717, constante −2,463 (somme 2,169, soit 1/(1+e^−2,169) = 0,897).
Sous Windows, H2O annonce que XGBoost n'est pas disponible : le même `h2o.jar` a été lancé dans un conteneur Linux.

## Étape 14 — Garde-fou Prefect

| Exécution | Importances | Résultat |
|---|---|---|
| Modèle du TP 3 | montant 0,586, freq_24h 0,283, ancienneté 0,264, nuit 0,194 | Completed (montant 44 %) |
| Modèle avec fuite | statut_enquete 0,754, montant 0,285, … | **Failed** : variables non autorisées |
| Flux du TP 7 avec le contrôle ajouté | — | Completed, F1 0,8636 |

## Réponses aux questions

**1. Phrase et contrefactuel.** Voir plus haut. « Ayez 64 mois d'ancienneté » (92 dans l'énoncé) serait exact pour le modèle, mais
inutile : la cliente ne peut pas changer son ancienneté. Un contrefactuel doit être actionnable. Réduire le montant à 690 MAD
est possible en théorie, mais ne correspond pas à son achat, et inviterait à fractionner les paiements.

**2. Trois classements.** Non. MDI : montant 0,480, ancienneté 0,236, fréquence 0,191, nuit 0,093. Permutation : montant 0,591,
fréquence 0,265, ancienneté 0,263, nuit 0,193. SHAP : montant 0,1155, ancienneté 0,0578, nuit 0,0572, fréquence 0,0555. Le
montant est toujours premier. `nuit` ne prend que deux valeurs : elle offre un seul découpage par branche, donc MDI, qui
favorise les variables à nombreuses valeurs, la sous-estime. La permutation mesure la perte réelle de F1 sur le test :
sans `nuit`, beaucoup de fraudes nocturnes sont manquées.

**3. LIME.** Stables : montant (+0,38 à +0,50) et nuit (+0,18 à +0,24). Changent de signe : l'ancienneté avec 500 voisins et la
fréquence avec 2 000 voisins. Règle : répéter l'explication avec plusieurs graines et ne communiquer que les causes qui gardent
le même signe et un poids net ; sinon utiliser SHAP, exact pour les arbres.

**4. Fuite.** `statut_enquete` arrive en tête avec 0,754, loin devant le montant (0,285), alors que cette information n'existe
qu'après l'enquête. Un F1 de 0,93 aurait dû alerter : c'est un bond par rapport à 0,86 sans nouvelle donnée métier. Un résultat
trop beau est d'abord un signe de fuite. En production, la colonne serait vide et le modèle s'effondrerait.

**5. Logistique ou forêt ?** La logistique avec log(montant). Elle perd 0,0043 de F1, ce qui est très peu sur 1 250 transactions.
En échange, chaque décision se lit dans quatre coefficients, son explication est exacte et elle est facile à auditer. Pour
bloquer un paiement, cette transparence vaut plus que l'écart. On garderait la forêt en comparaison.

**6. Équité.** Le groupe B a des comptes plus récents, et l'ancienneté joue le rôle de variable **proxy** : le modèle retrouve le
groupe sans le voir. Un client honnête récent ressemble davantage à un fraudeur, d'où 2,13 % de fausses alertes contre 1,08 %.
Métrique choisie : l'écart de **taux de fausses alertes** entre clients honnêtes, car c'est le tort subi (paiement bloqué à
tort), à suivre avec le rappel. L'égalité des taux d'alerte ne convient pas, car les taux réels de fraude diffèrent.

**7. Comparer des outils différents.** Regrouper d'abord les colonnes d'une même variable (additionner `nuit=0` et `nuit=1`). Ne pas
comparer des probabilités et des log-cotes chiffre à chiffre : comparer le signe, le rang et la part de chaque cause. Vérifier
aussi que base + contributions redonne la prédiction, et rappeler que les modèles sont différents.

**8. `montant_verifie`.** Le garde-fou 1 la détecterait encore si elle n'est pas dans la liste `AUTORISEES`, car il compare à une
liste blanche. Si quelqu'un l'avait ajoutée à cette liste par erreur, il resterait le garde-fou 2 : sa part serait
0,754 / (0,754 + 0,285 + 0,056 + 0,046 + 0,045) = 0,754 / 1,186 = **63,6 %**, au-dessus du seuil de 60 %. La marge est faible :
le seuil doit être revu régulièrement.

**9. Dans six mois.** Le code (commit Git), les données (version DVC), les paramètres (`params.yaml`), le modèle et ses explications
(MLflow), la fiche modèle, les versions des bibliothèques (`requirements.txt`) et la graine 42. Il faudrait en plus un journal de
chaque décision : date, valeurs reçues, version du modèle, probabilité et contributions SHAP.

## Livrables
- [x] Scripts `src/` et images `reports/`
- [x] Phrase et contrefactuel, tableau de stabilité de LIME, tableau d'équité
- [x] Fiche modèle complétée et journalisée dans MLflow (`captures/tp08/11_mlflow_artefacts.png`)
- [x] Sortie H2O (`13_h2o.txt`), exécutions Prefect réussie et refusée (`14_prefect_ok.txt`, `14_prefect_fuite.txt`)
- [x] Workflow Orange et captures (étape 12)
- [x] Tableau de synthèse et réponses aux questions
