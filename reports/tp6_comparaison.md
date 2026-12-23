| Critere              | Manuel (TP 3)        | H2O AutoML                  | FLAML              |
|----------------------|----------------------|-----------------------------|--------------------|
| F1 sur le jeu test   | 0.8669               | 0.8464                      | 0.8359             |
| Modele retenu        | foret 300            | Stacked Ensemble (10 + meta)| LightGBM           |
| Latence mediane      | a mesurer (port 8000)| ~440 ms (p95 ~470 ms)       | ~6 ms (p95 ~7 ms)  |
| Taille du modele     | 7.8 Mo               | 4.7 Mo                      | 44 Ko              |
| Dependances en prod  | Python               | Python + Java 8-17          | Python             |
|                      |                      | + serveur H2O demarre       | (lightgbm)         |
| Explicabilite        | bonne (une foret,    | faible (meta-modele sur     | bonne (un seul     |
|                      | importances)         | 10 modeles)                 | modele, importances)|
| Survit a un redemarrage | oui               | non (modele perdu en memoire)| oui               |

Commentaire : l'AutoML H2O a le meilleur AUC en validation croisee (0.9867) mais pas le
meilleur F1 sur le jeu test, et il coute environ 75 fois plus de latence que FLAML pour la
meme decision, plus une dependance Java et un serveur qui doit rester en vie. Pour une
autorisation de paiement en temps reel, on retient FLAML (ou la foret manuelle du TP 3 si les
quelques points de F1 en plus comptent davantage que la taille).
