# TP 1 — Découvrir la boîte à outils MLOps : compte rendu

Auteur : Ahmed Slimi. Scripts : `donnees.py`, `src/train.py`, `enregistrer.py`, `charger.py`, `run_tp1.sh`.
Captures : `captures/tp01/` (prises pendant la séance du 24/09/2026).

## Les cinq exécutions (expérience `tp1-decouverte`)

| Exécution | F1 | Durée | Énoncé |
|---|---|---|---|
| rf-100-4 | 0,6634 | 9,6 s | 0,6634 |
| rf-200-8 | 0,8549 | 18,0 s | 0,8549 |
| rf-300-12 | 0,8636 | 22,7 s | 0,8636 |
| **rf-500-16** | **0,8669** | 13,5 s | 0,8669 |
| rf-600-24 | 0,8636 | 14,0 s | 0,8631 |

Le meilleur F1 est celui de rf-500-16 : il est enregistré comme `fraude-tp1` version 1, alias `production`. Le modèle
rechargé par son alias répond `[1]`. `run_tp1.sh` rejoue toute la série et redonne les mêmes F1.

> **Écarts avec l'énoncé.** rf-600-24 donne 0,8636 au lieu de 0,8631. Le pointeur DVC fait 102 octets et non 97, avec une
> autre empreinte (`cf9f6f86…`, 85 902 octets) : le CSV généré sous Windows a des fins de ligne différentes de celui de
> l'énoncé (5 001 lignes, soit 5 001 octets de plus). Le contenu est le même.

## Réponses aux questions

**1. Paramètre et métrique.** Un paramètre est un réglage choisi avant l'entraînement, par exemple `max_depth = 16`. Une
métrique est un résultat mesuré après, par exemple `f1_test = 0,8669`. On change les paramètres pour améliorer la métrique.

**2. F1 très proches, durées très différentes.** Je promeus la plus rapide, si l'écart de F1 n'est pas significatif. Ici,
0,003 de F1 représente environ une fraude sur 134 dans le jeu de test. Un modèle plus léger coûte moins cher à réentraîner
et répond plus vite. Attention : la durée d'une seule exécution est peu fiable (rf-500-16 a été plus rapide que rf-300-12) ;
il faut la mesurer plusieurs fois.

**3. Alias plutôt que numéro de version.** Le service demande toujours `models:/fraude-tp1@production`. Pour changer de
modèle ou revenir en arrière, on déplace l'alias dans le registre, sans modifier ni redéployer le code du service.

**4. Fichier `.dvc`.** Il contient l'empreinte md5 du CSV, sa taille, le type d'empreinte et son chemin. Git ne doit pas
suivre le CSV, car il garde chaque version d'un fichier pour toujours : le dépôt grossirait à chaque mise à jour des données.
Des données bancaires n'ont pas non plus leur place dans un dépôt de code partagé.

**5. Deux informations à ajouter.** La version des données (empreinte md5 du `.dvc`) et le commit Git du code. On peut ajouter
les versions exactes de Python et des bibliothèques. Les TP 3 et 4 ajoutent les deux premières.
