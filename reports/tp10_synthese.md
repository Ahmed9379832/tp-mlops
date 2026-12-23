# TP 10 — API REST sécurisée : compte rendu

Auteurs : Ahmed Slimi et [binôme]. Dossier : `tp10-api/`. Mesures et tableau de sécurité : `tp10-api/bilan-tp10.md`.
Sorties : `captures/tp10/`. Tests automatiques : 5 réussis sur 5.

> Mme Benali obtient 0,6738 et non 0,8899 (données v2, montants × 1,3) ; 2 340 MAD redonne 0,8899. Le test
> `test_prediction_benali` vérifie donc 0,6738.

## Réponses aux questions

**1. Flask 500 ou FastAPI 422 ?** FastAPI aide le développeur : la réponse est en JSON, dit que l'erreur vient du client (4xx) et
nomme le champ fautif (`body, montant`). Le 500 de Flask laisse croire que le serveur est en panne, dans une page HTML
sans explication.

**2. 404, 405, 422.** 404 : l'adresse n'existe pas (`POST /predict`). 405 : l'adresse existe, mais pas avec cette méthode
(`GET /v1/predict`). 422 : adresse et méthode correctes, mais données refusées par le schéma (montant = −5, champ `pays`).

**3. Chargement du modèle.** Médianes : 31,7 ms (chargé une fois) et 88,2 ms (rechargé à chaque requête), soit un rapport de
**2,8**. Les cinq tests passent aussi avec `main_lent.py` (vérifié) car ils contrôlent les réponses, pas la durée. Un test de
performance l'aurait détecté, par exemple une latence médiane maximale vérifiée avec `charge.py`.

**4. Deux processus.** 39 req/s avec 1 processus, 65 avec 2 (× 1,7). La limite de 60 par minute n'est plus exacte : chaque
processus a son propre compteur en mémoire, donc un client peut obtenir jusqu'à 120 réponses. Il faut un compteur
partagé (Redis) ou une passerelle.

**5. Clé de 43 caractères en HTTP ?** Non. L'espion lit la clé telle qu'elle passe, quelle que soit sa longueur. Il faut toujours
combiner une clé forte **et** HTTPS : la première empêche de deviner, le second empêche d'écouter.

**6. Essais de clés illimités.** Limiter aussi les échecs, par adresse IP : par exemple 10 réponses 401 en une minute entraînent un
blocage temporaire (429) avec un délai croissant, et une alerte. À placer avant la vérification de la clé, ou dans la passerelle.
La longueur de la clé rend déjà l'attaque irréaliste, mais la limite protège aussi le serveur de la charge.

**7. `.env` dans deux fichiers.** `.gitignore` l'empêche de partir dans le dépôt, `.dockerignore` l'empêche d'entrer dans l'image :
ce sont deux chemins de fuite différents. En production, la clé vient d'un coffre à secrets (Vault, coffre du fournisseur cloud,
Secret Kubernetes) et est injectée au lancement.

**8. `nuit = 7` accepté.** L'erreur 500 se voit : le client sait qu'il n'a pas de réponse. Ici le brouillon répond 0,6738 avec un
code 200 : une décision est prise sur une donnée absurde et personne n'est prévenu. Une erreur silencieuse est plus
dangereuse qu'une panne visible.

**9. Code ou déploiement ?**

| Assurée par | Pratiques |
|---|---|
| Le code de l'API | 2 clé d'API, 4 validation, 5 limite de débit, 6 erreurs discrètes, 8 journal |
| Le déploiement | 1 HTTPS (serveur ou proxy), 7 conteneur sans privilèges |
| Les deux | 3 secrets : le code lit l'environnement, le déploiement fournit la clé sans l'écrire dans l'image |

En production, la limite de débit (5) passe aussi souvent du côté de la passerelle.

## Livrables
- [x] `tp10-api/` sans `.env`, `certs` ni modèle (vérifié avec `git check-ignore`)
- [x] `bilan-tp10.md` complété
- [x] Flask et FastAPI (`02_`), espion (`09_`), dictionnaire (`10_`), conteneurs (`15_`) : sorties de terminal en texte
- [x] Réponses aux questions
