| Critere                 | Manuel (TP 3)            | H2O AutoML                    | FLAML                |
|-------------------------|--------------------------|-------------------------------|----------------------|
| F1 sur le jeu test      | 0.8669                   | 0.8623                        | 0.8359               |
| Modele retenu           | foret 500 arbres, prof. 16 | Stacked Ensemble (AllModels) | LightGBM            |
| Latence mediane         | ~46 ms (p95 53 a 71 ms)  | ~61 ms (p95 70 a 77 ms)       | ~8 ms (p95 8 a 9 ms) |
| Taille du modele        | 22.2 Mo                  | 4.7 Mo                        | 44 Ko                |
| Dependances en prod     | Python                   | Python + Java 8-17            | Python (lightgbm)    |
|                         |                          | + serveur H2O demarre         |                      |
| Explicabilite           | bonne (une foret,        | faible (meta-modele sur       | bonne (un seul       |
|                         | importances)             | plusieurs modeles)            | modele, importances) |
| Survit a un redemarrage | oui                      | non (modele perdu en memoire) | oui                  |

Latences mesurees le 23/12/2026 sur le meme poste : 3 series de 50 appels par service (ports 8000, 8100, 8101).

Corrections par rapport a la premiere version de ce tableau :
- F1 de H2O : 0.8464 etait la valeur de l'enonce ; notre execution MLflow et une relance donnent 0.8623
  (XGBoost n'existe pas dans H2O sous Windows, la liste des modeles essayes est donc differente).
- Latence de H2O : ~440 ms avaient ete releves en novembre ; la nouvelle mesure donne ~61 ms.
- Modele manuel : le F1 de 0.8669 est celui de la foret 500/16 (22.2 Mo). La taille de 7.8 Mo indiquee avant
  est celle de la foret 300/12 (models/model.pkl), dont le F1 est 0.8636.

Commentaire : l'AutoML H2O est proche du reglage manuel en F1, mais sa latence est environ 8 fois celle de
FLAML, et il demande Java et un serveur qui doit rester en vie. Pour un paiement en temps reel, on retient la
foret manuelle si le F1 compte le plus, ou FLAML si la latence et la taille comptent davantage.
