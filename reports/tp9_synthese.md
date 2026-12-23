# TP 9 — Docker et Kubernetes : compte rendu

Auteurs : Ahmed Slimi et [binôme]. Dossier : `fraude-api/`. Sorties et captures : `captures/tp09/`.

> **Écart avec l'énoncé.** Mme Benali obtient **0,6738** et non 0,8899. Notre modèle est entraîné sur les données v2
> du TP 4 (montants × 1,3). Avec 1 800 × 1,3 = 2 340 MAD, le conteneur répond exactement **0,8899**. Le point de contrôle
> reste valable : la même valeur doit sortir dans les trois environnements.

## Mesures

| Étape | Mesure |
|---|---|
| 6. Première construction | installation des bibliothèques : 476,7 s (connexion lente) |
| 9. Reconstruction, bon ordre | **7,5 s** (couche `pip install` reprise du cache) |
| 9. Reconstruction, mauvais ordre | **131,8 s**, dont 123,2 s de `pip install` |
| 10. Transport | fichier .tar de 478 Mo ; même identifiant `4f2e1a426680` avant et après |
| 15. Répartition | 126 requêtes sur 2 pods (75 et 51), 0 erreur |
| 16. Quatre pods | 73 requêtes sur 4 pods (24, 19, 18, 12), 0 erreur |
| 17. Auto-réparation | pod supprimé remplacé, prêt en 11 s |
| 18. Mise à jour 1.0 vers 2.0 | 481 requêtes, **0 erreur** ; les deux versions répondent ensemble environ 14 s |
| 19. Version 2.1 en panne | 738 requêtes, toutes servies par la 2.0, **0 erreur** |

## Avantage / mesure obtenue (question 8)

| Avantage | Mesure obtenue |
|---|---|
| Cohérence | 0,6738 sur le poste (TP 8), dans Docker (étape 7) et dans Kubernetes (étape 14) |
| Portabilité | image exportée, supprimée, rechargée : même identifiant ; chargée ensuite dans le cluster |
| Évolutivité | de 2 à 4 pods en une commande, prêts en 12 s ; pod supprimé recréé sans intervention |

## Réponses aux questions

**1. Image et conteneur.** L'image `python:3.12-slim` est un modèle figé ; chaque `docker run` en crée un conteneur, qui vit
puis s'arrête (« essai » est resté en `Exited` jusqu'à `docker rm`). C'est la recette et le plat. Après une modification de
`api/main.py`, il faut reconstruire l'image (`docker build`), puis supprimer l'ancien conteneur et en lancer un nouveau.

**2. Pourquoi `==` ?** Pour obtenir la même image aujourd'hui et dans six mois. `model.pkl` contient des objets internes de
scikit-learn 1.9.1 : avec une autre version, le chargement peut échouer ou, pire, donner des prédictions différentes sans erreur.

**3. Couches et cache.** 7,5 s contre 131,8 s. Chaque instruction crée une couche ; Docker reprend une couche du cache tant que
ni elle ni les précédentes n'ont changé. Dans le bon ordre, seul `COPY api/` change, donc l'installation est reprise. Dans le
mauvais ordre, `COPY . .` précède `pip install` : le moindre changement de code invalide l'installation.

**4. `RUN`, `CMD`, `0.0.0.0`, `EXPOSE`.** `RUN` s'exécute à la construction et son résultat est enregistré dans l'image ; `CMD`
est la commande lancée au démarrage du conteneur. Avec `127.0.0.1`, le service n'écouterait que l'intérieur du conteneur ;
`0.0.0.0` accepte les connexions venant de l'extérieur. `EXPOSE` ne suffit pas : c'est une documentation. C'est `-p 8000:8000`
qui ouvre le port.

**5. Deployment, Service, étiquette.** Le Deployment maintient le nombre de pods et gère les mises à jour. Le Service donne une
adresse unique et répartit les requêtes. L'étiquette `app: fraude-api` relie les deux. Avec un selector `app: fraude`, le Service
ne trouverait aucun pod : les pods seraient en bonne santé, mais tous les appels échoueraient.

**6. De 0/1 à 1/1.** Le conteneur est démarré mais le modèle se charge encore ; la sonde `/health` ne répond pas. Le pod ne
reçoit du trafic qu'une fois à 1/1. Sans `readinessProbe`, Kubernetes aurait considéré le pod 2.1 prêt dès son démarrage, lui
aurait envoyé des clients et aurait arrêté les pods 2.0 : les clients auraient reçu des erreurs.

**7. Erreurs pendant la mise à jour.** 0 erreur sur 481 requêtes. `preStop: sleep 5` laisse 5 s au pod avant son arrêt, le temps
que le Service cesse de lui envoyer des requêtes et qu'il finisse celles en cours. (Essai facultatif sans `preStop` non réalisé ;
l'énoncé annonce 7 erreurs sur 533.)

**8.** Voir le tableau ci-dessus.

## Remarques
- Le tunnel de l'étape 14 utilise le port 8088, car 8080 était occupé.
- Les versions 2.0 et 2.1 ont été construites à partir de copies : `fraude-api/api/main.py` est resté en version 1.0.

## Livrables
- [x] `fraude-api/` : api, requirements.txt, Dockerfile, .dockerignore, k8s (modèle hors Git : `donnees.py`, `tp4/donnees_v2.py`, `python -m dvc repro`, puis copie dans `models/`)
- [x] Réponse dans Docker (`07_docker_test.txt`, `07_docs.png`) et dans Kubernetes (`14_appel_k8s.txt`)
- [x] Deux durées de reconstruction (`09_bon_ordre.txt`, `09_mauvais_ordre.txt`)
- [x] Pods avant et après suppression (`17_auto_reparation.txt`)
- [x] Client pendant la mise à jour et la panne (`18_client.txt`, `19_client.txt`)
