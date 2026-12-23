# TP 3 — Registre de modèles et service : compte rendu

Auteur : Ahmed Slimi. Scripts : `src/train_complet.py`, `tp3/`. Sorties et captures : `captures/tp03/`.
Les trois exécutions datent du 15/10/2026. Le modèle `fraude` ne figurait plus dans le registre : il a été enregistré à
nouveau le 23/12/2026 à partir de ces mêmes exécutions, avec les scripts du dossier `tp3/`.

## Résultats

| Version de `fraude` | Exécution | F1 | Précision | Rappel | AUC | Alias |
|---|---|---|---|---|---|---|
| 1 | rf-500-16 | 0,8669 | 0,8837 | 0,8507 | 0,9872 | `production` |
| 2 | rf-300-12 | 0,8636 | 0,8769 | 0,8507 | 0,9884 | `staging` |
| 3 | rf-200-8 | 0,8549 | 0,9008 | 0,8134 | 0,9885 | |

- **Retour arrière** : l'alias `production` passe à la version 2, puis revient à la version 1. Les deux répondent `[1]`.
- **Appel valide** (port 8000) : code 200, `{"predictions": [1]}`.
- **Appel invalide** : code 400, `Model is missing inputs ['anciennete', 'freq_24h', 'nuit']`.

> **À savoir.** Les modèles ont été créés avec Python 3.14 sur un autre poste et rechargés ici avec Python 3.12. MLflow
> affiche un avertissement de versions, mais les prédictions sont correctes.

> **Numéro de commit.** Les captures et les tags MLflow indiquent le commit `e7af81b`. L'adresse e-mail des premiers commits a
> été corrigée le 23/12/2026, ce qui a changé leur numéro : ce commit s'appelle maintenant `91c0a83`. Son contenu est le même.

## Réponses aux questions

**1. Trois éléments du dossier du modèle.** `MLmodel` : la fiche du modèle (format, signature, identifiant de l'exécution).
`model.skops` : le modèle entraîné. `requirements.txt` : les versions des bibliothèques, pour recréer le même environnement.

**2. Version et alias.** Une version est un numéro fixe : la version 1 désignera toujours le même modèle. Un alias est une
étiquette que l'on déplace : `production` peut viser la version 1 aujourd'hui et la 2 demain. La version sert à tracer,
l'alias sert à déployer.

**3. Expliquer une décision d'il y a six mois.** On cherche dans le journal du service quelle version a répondu, puis dans le
registre l'exécution qui l'a produite. Elle donne les paramètres, le commit et la version des données. On peut alors
recharger exactement ce modèle et refaire la prédiction. Il faut donc que le service enregistre la version utilisée.

**4. Commit et version des données dans les tags.** Le même code avec d'autres données donne un autre modèle, et
inversement. Avec les deux, on peut reconstruire le modèle. Exemple ici : commit `e7af81b`, données `transactions v1`.

**5. Intérêt de la signature pour l'équipe de l'API (TP 10).** C'est un contrat : elle connaît les noms et les types attendus
sans lire le code d'entraînement. Une requête incomplète est refusée avec un message clair, au lieu de produire une
prédiction fausse.
