# TP 4 — Versionner les données et le pipeline avec DVC : compte rendu

Auteur : Ahmed Slimi. Fichiers : `dvc.yaml`, `dvc.lock`, `data/transactions.csv.dvc`, `tp4/`. Sorties : `captures/tp04/`.
Les démonstrations ont été refaites le 23/12/2026 dans un clone du dépôt. Le stockage distant `C:\dvcstore` n'existait plus
sur ce poste : il a été recréé et rempli avec `dvc push` à partir du cache local.

## Résultats

**Gros fichier dans Git (étape 1).** Le CSV fait 32,9 Mo. `.git` passe de 28 à 41 Mo après le commit, et reste à 41 Mo après
la suppression.

**Deux versions des données (tags Git `v1` et `v2`).** Première ligne : 493,42 MAD en v1, 641,45 MAD en v2 (montants × 1,3).
`git checkout` puis `dvc checkout` passent de l'une à l'autre.

**Pipeline et cache.**

| Commande | Étapes exécutées | F1 |
|---|---|---|
| `dvc repro --force` | les trois | 0,8636 |
| `dvc repro` juste après | aucune (`didn't change, skipping`) | 0,8636 |
| `dvc repro` avec `max_depth: 6` | entraînement et évaluation | 0,8306 |
| retour à `max_depth: 12` | aucune (`is cached`) | 0,8636 |

**Trois expériences (`dvc exp show`).**

| Arbres / profondeur | F1 | Précision | Rappel |
|---|---|---|---|
| 300 / 12 (référence) | **0,8636** | 0,8769 | 0,8507 |
| 300 / 8 | 0,8594 | 0,9016 | 0,8209 |
| 300 / 16 | 0,8626 | 0,8828 | 0,8433 |
| 600 / 20 | 0,8593 | 0,8760 | 0,8433 |

Aucune ne bat la référence : on garde 300 / 12.

**Clone puis `dvc pull`.** Le clone n'a pas le CSV ; après `dvc pull`, son empreinte est la même que sur le poste :
`21e203794a21e494f757ce4d886c6265`.

> **À savoir.** Dans un clone neuf, `dvc pull` ne télécharge que les données de la version courante. Pour revenir à `v1`, il
> faut d'abord `dvc fetch --all-tags`, sinon `dvc checkout` signale un fichier manquant.

## Réponses aux questions

**1. Pourquoi `.git` ne diminue pas ?** Git garde tout l'historique. Supprimer le fichier crée un nouvel état, mais l'ancien
commit doit rester accessible, donc son contenu aussi. Il faudrait réécrire l'historique pour l'enlever.

**2. Que contient le `.dvc` et où sont les données ?** L'empreinte md5, la taille et le chemin du fichier. Les données sont
dans le cache local (`.dvc/cache`), rangées par empreinte, et dans le stockage distant (`C:\dvcstore`) après `dvc push`.

**3. `git checkout v1` sans `dvc checkout`.** Git remet le code et le pointeur de v1, mais le CSV reste celui de v2. On
entraînerait donc l'ancien code sur les mauvaises données, sans message d'erreur. `dvc status` permet de le voir.

**4. `max_depth` modifié : pourquoi la préparation n'est pas relancée ?** Dans `dvc.yaml`, elle ne dépend que des données, de
son script et des paramètres `preparation`. `max_depth` appartient à `entrainement` : seules les étapes suivantes sont
concernées. DVC compare les empreintes enregistrées dans `dvc.lock`.

**5. DVC et MLflow.** DVC versionne les données et sait refaire le pipeline à l'identique. MLflow enregistre et compare les
exécutions, puis gère les modèles et leur mise en production. Ils se complètent : DVC dit avec quoi le modèle a été fabriqué,
MLflow dit ce qu'il vaut et lequel est servi.
