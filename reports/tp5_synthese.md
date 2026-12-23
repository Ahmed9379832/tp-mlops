# TP 5 — AutoML et outils low-code : compte rendu

Auteur : Ahmed Slimi. Scripts : `src/reference.py`, `src/automl.py`. Workflows : `workflows/fraude-tp5.ows`, `tp5-fraude.knwf`.
Modèle Orange : `models/fraude-gb.pkcls`. Tableau : `reports/comparatif.md`. Sorties et captures : `captures/tp05/`.

> **Partie KNIME incomplète.** Le fichier `tp5-fraude.knwf` contient les 12 nœuds, tous exécutés (trois modèles et trois
> Scorers), mais il a été exporté sans les résultats, et le composant AutoML de l'étape 10 n'y est pas. KNIME n'est pas
> installé sur ce poste : les trois captures de Scorer et la vue AutoML manquent, et aucun F1 n'est donné ici.
> `08_knime_workflow.png` est l'image du workflow enregistrée par KNIME dans le fichier.

## FLAML (expérience `tp5-automl`)

| Recherche | Modèle retenu | F1 |
|---|---|---|
| Référence (régression logistique) | | 0,7407 |
| 10 s | XGBoost | 0,8359 |
| 60 s | XGBoost | 0,8550 |
| 120 s | LightGBM | 0,8636 |

La recherche de 60 s a été refaite le 23/12/2026 avec un journal (`reports/flaml.log`) : 8 essais enregistrés (5 LightGBM,
3 XGBoost), LightGBM retenu, F1 **0,8636**. Ce n'est pas le même résultat que l'exécution de 60 s du tableau : le budget est
en secondes, donc le nombre d'essais dépend du poste et de sa charge. Par défaut, FLAML n'écrit dans le journal que les
essais qui améliorent le score, et non tous les essais.

## Orange (test : 1 250 lignes, classe 1)

| Modèle | F1 avant | F1 après | Énoncé (avant → après) |
|---|---|---|---|
| Logistic Regression | 0,781 | 0,781 | 0,781 |
| kNN | **0,491** | **0,780** (normalisation) | 0,478 → 0,780 |
| Tree | 0,756 | 0,756 | 0,756 |
| Random Forest | 0,813 (10 arbres) | 0,833 (100 arbres) | 0,813 → 0,833 |
| Gradient Boosting | **0,837** | **0,837** | 0,837 |

Matrice du Gradient Boosting : 1 093 / 15 / 29 / 113, comme l'énoncé.

> **Écart avec l'énoncé.** Le kNN non normalisé donne 0,491 au lieu de 0,478 : nos données sont la v2 (montants × 1,3), et ce
> modèle est le seul sensible à l'échelle des montants. Les captures ont été refaites le 23/12/2026 en rouvrant le workflow
> d'origine avec `workflows/orange/captures_tp5.py`, sans le modifier.

## Réponses aux questions

**1. kNN : 0,904 d'exactitude mais 0,478 de F1** (chez nous 0,906 et 0,491). Seules 11 % des transactions sont des fraudes :
répondre toujours « pas de fraude » donnerait déjà 0,886 d'exactitude. Le F1 montre que le kNN rate 6 fraudes sur 10. Le kNN
calcule des distances : le montant, en centaines de dirhams, écrase l'ancienneté, la fréquence et la nuit. Avec la
normalisation, les quatre variables comptent autant.

**2. Sans « Replicable training ».** On ne sait plus si un changement de F1 vient d'une vraie amélioration ou du hasard, et on
ne peut pas refabriquer le modèle en production. Réglage équivalent : la case de graine aléatoire (*random seed*) dans KNIME,
`random_state` dans scikit-learn, `seed` dans FLAML. À noter : FLAML limité en temps reste dépendant de la vitesse du poste.

**3. 29 fraudes manquées, 15 fausses alertes.** La fraude manquée coûte le plus cher : la banque perd l'argent, alors qu'une
fausse alerte coûte une vérification. Pour déplacer l'équilibre, on baisse le seuil de décision, 0,5 par défaut : moins de
fraudes manquées, mais plus de fausses alertes.

**4. Number to String.** Dans KNIME, les nœuds de classification attendent une cible de type texte (nominale), et `fraude` est
lue comme un nombre. Dans Orange, on met la colonne en *categorical* avec le rôle *target*. Si on l'oublie, Orange fait une
régression (il affiche MSE et R² au lieu du F1), et KNIME ne propose pas la colonne comme cible.

**5. Composant AutoML de KNIME et FLAML.** *Réponse d'après l'énoncé, le composant n'ayant pas été exécuté.* Les deux
automatisent le choix du modèle et de ses réglages ; KNIME prépare aussi les données et produit un workflow de déploiement.
Restent à notre charge : la qualité des données, la métrique, le budget et la décision de mise en production. FLAML laisse un
journal des essais qui ont amélioré le score, et ici des exécutions MLflow ; KNIME laisse un classement dans sa vue et le workflow enregistré.

**6. Versionner les trois fichiers.** `.ows` est du texte (XML) : dans Git. `.knwf` est une archive, petite mais dont on ne peut
pas lire les différences : Git accepte le fichier, DVC s'il grossit. `.pkcls` est un modèle binaire : DVC ou registre MLflow ; il est
ici dans Git car il est demandé comme livrable et ne pèse que 320 Ko. Pour servir en production, il manque à Orange une API
(il faut écrire du code Python), et à KNIME Analytics Platform le serveur KNIME Business Hub, qui est payant. Il manque aussi
la surveillance et le retour arrière.

**7. Intérêt du low-code.** Il n'est pas remis en cause. L'écart est de 0,03 de F1, et les découpages ne sont pas les mêmes.
Je le recommande aux analystes et aux experts métier, pour explorer, comparer et expliquer rapidement. Pour un modèle servi en
production, je préfère du code versionné et testé.
