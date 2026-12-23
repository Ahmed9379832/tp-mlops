# TP 2 — Pipeline MLOps simple : compte rendu

Auteur : Ahmed Slimi. Scripts : `params.yaml`, `src/preparer.py`, `src/entrainer.py`, `src/evaluer.py`, `pipeline.py`, `MLproject`.
Sorties et captures : `captures/tp02/`. L'exécution refusée et `mlflow run` ont été refaits le 23/12/2026.

## Schéma du pipeline

```
params.yaml ──────┬─────────────────────┬──────────────────────────────┐
                  ▼                     ▼                              ▼
transactions.csv → preparer.py → train.csv → entrainer.py → model.pkl → evaluer.py → F1 ≥ 0,82 ?
                        └────────→ test.csv ───────────────────────────↗    oui → registre fraude-tp2
                                                                            non → statut=refuse, code 1
```

## Résultats

| Exécution | Réglage | F1 | Précision | Rappel | Décision |
|---|---|---|---|---|---|
| pipeline (octobre) | profondeur 12 | 0,8636 | 0,8769 | 0,8507 | accepté, version 1 |
| pipeline (garde-fou) | profondeur 2 | **0,2013** | 1,0 | 0,1119 | **refusé**, code de sortie 1, aucune version |
| `mlflow run` | profondeur 12 | 0,8636 | 0,8769 | 0,8507 | accepté, version 2 |

Toutes les valeurs sont celles de l'énoncé. Les défis bonus ne sont pas traités, sauf la mesure du modèle de base
(`src/mesurer.py`) : 8,15 Mo et 31,4 ms pour 1 250 lignes.

## Réponses aux questions

**1. Pourquoi l'entraînement ne refait pas le découpage ?** Le découpage est fait une seule fois, puis écrit dans deux
fichiers. Si l'entraînement le refaisait avec une autre graine, des lignes de test passeraient dans l'apprentissage : le score
serait trop optimiste, et deux modèles ne seraient plus comparés sur les mêmes lignes.

**2. Exécution parente et enfants.** La parente montre le résultat global (paramètres, F1, décision). Les enfants montrent
chaque étape : sa durée et son statut. On voit tout de suite quelle étape est lente ou a échoué, sans mélanger les
pipelines entre eux.

**3. Seuil de 0,82.** Dans l'énoncé, il est fixé un peu sous le F1 connu. Dans un vrai projet, on le choisit avec le métier :
le score du modèle déjà en production, le coût d'une fraude manquée et d'une fausse alerte, et la variation normale du F1
(plusieurs graines). Un seuil sur le rappel peut aussi être utile : le modèle refusé a une précision de 1,0 mais ne détecte
que 11 % des fraudes.

**4. Deux étudiants, deux `params.yaml` non versionnés.** Ils obtiennent des résultats différents avec le même code, sans
pouvoir dire pourquoi. Il faut versionner `params.yaml` dans Git et journaliser les paramètres dans MLflow.

**5. Étape la plus coûteuse sur de vraies données.** Souvent la préparation (lecture, jointures, nettoyage de gros volumes),
ou l'entraînement si le modèle est lourd. Conséquence : il ne faut pas la relancer si rien n'a changé. C'est ce qu'apporte
le cache de DVC au TP 4.

**6. Avec `stratify`, le modèle est-il moins bon ?** Non. L'algorithme et les réglages sont les mêmes ; c'est le jeu de test
qui change. Vérifié ici : F1 de 0,8636 sans stratification (20 fraudes manquées sur 134) et 0,7849 avec (38 sur 142). Avec si peu de fraudes, quelques cas difficiles suffisent à déplacer le F1. On ne compare donc que des
scores mesurés sur les mêmes lignes ; pour juger le modèle lui-même, il faut une validation croisée.
