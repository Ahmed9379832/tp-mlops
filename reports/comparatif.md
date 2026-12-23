| Approche               | F1 cl. 1 | Temps humain | Temps machine | Cout  | Explicabilite              | Export              |
|------------------------|----------|--------------|---------------|-------|----------------------------|---------------------|
| Manuel (TP 3)          | 0.8669   | ~2 h         | 5 min         | 0 MAD | totale                     | MLflow              |
| FLAML 60 s             | 0.8550   | 5 min        | 1 min         | 0 MAD | bonne                      | MLflow              |
| Orange, Grad. Boosting | 0.837    | ~45 min      | < 1 min       | 0 MAD | bonne (widgets Explain)    | .pkcls              |
| KNIME, meilleur modele | non releve | ~45 min    | non releve    | 0 MAD | bonne                      | .knwf               |
| KNIME, composant AutoML| non realise | -         | -             | 0 MAD | -                          | workflow de deploiement |

Temps humains : estimations tirees des durees prevues par l'enonce, pas des mesures. FLAML : 0.8359 en 10 s,
0.8550 en 60 s, 0.8636 en 120 s (runs MLflow tp5-automl).

Commentaire :
1. Manuel : a choisir quand le modele est important et doit etre explique et maintenu longtemps.
2. FLAML : a choisir pour obtenir vite un bon modele dans un projet Python, ou une reference a battre.
3. Orange : a choisir pour explorer des donnees et convaincre un metier sans ecrire de code.
4. KNIME : a choisir quand des analystes doivent refaire et partager un traitement complet, sans code.
5. Les ecarts de un ou deux centiemes ne sont pas significatifs : le partage des donnees n'est pas le meme.
