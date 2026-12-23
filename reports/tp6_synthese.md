# TP 6 — Plateformes AutoML et service : compte rendu

Auteur : Ahmed Slimi. Scripts : `src/h2o_automl.py`, `src/flaml_automl.py`, `src/promouvoir.py`, `src/client.py`.
Tableau comparatif : `reports/tp6_comparaison.md`. Sorties et captures : `captures/tp06/`.
Les modèles servis datent du 05/11/2026. Les captures et les mesures ont été refaites le 23/12/2026.

## Résultats

- **H2O AutoML** : 10 modèles et 2 ensembles. Le premier du classement est un Stacked Ensemble (AUC 0,9870 en validation
  croisée), F1 sur le test **0,8623**. Le meilleur modèle simple est un GBM (AUC 0,9856) ; ses variables les plus
  importantes sont le montant (50 %), la fréquence (20 %), l'ancienneté (17 %) et la nuit (14 %).
- **FLAML** (25 essais) : LightGBM, F1 0,8359.
- **Registre** : `fraude-h2o` version 1 et `fraude-flaml` version 2 portent l'alias `production`.
- **Clients** : les deux services répondent « fraude » pour le même paiement ; médiane d'environ 61 ms (H2O) et 8 ms (FLAML).
- **Panne contrôlée** : après un redémarrage de H2O, le port 8100 répond en erreur 400,
  `Object 'StackedEnsemble_AllModels_1_AutoML_2_…' not found`. Le port 8101 (FLAML) continue de répondre. En relançant le
  service 8100, le modèle est rechargé et tout refonctionne.

> **Écarts avec l'énoncé.** F1 de 0,8623 pour H2O au lieu de 0,8464 : XGBoost n'est pas disponible dans H2O sous Windows,
> les modèles essayés sont donc différents. L'écart de latence entre H2O et FLAML est d'environ 8 fois, et non 50 : la
> première mesure, en novembre, donnait environ 440 ms pour H2O.

## Réponses aux questions

**1. Stacked Ensemble.** C'est un modèle qui combine les prédictions de plusieurs autres modèles, grâce à un petit modèle
final. Il est souvent un peu meilleur, mais il est difficile d'expliquer une décision : la raison est répartie sur tous les
modèles. Pour un client dont la carte est bloquée, un modèle seul est plus facile à justifier.

**2. `max_models`, `seed` et Deep Learning exclu.** Avec un nombre de modèles fixe et une graine, on retrouve le même
résultat : notre relance de décembre redonne exactement 0,8623. Le Deep Learning de H2O n'est pas reproductible, car il
calcule sur plusieurs cœurs en parallèle. Avec `max_runtime_secs=60`, le nombre de modèles dépendrait de la vitesse du
poste : le gagnant pourrait changer.

**3. Écart de latence.** Pour H2O, chaque appel est envoyé au serveur Java, converti en tableau H2O, calculé par tous les
modèles de l'ensemble, puis relu. FLAML calcule directement en Python avec un seul petit modèle. Pour un paiement en temps
réel, je choisis FLAML entre les deux.

**4. « Object … not found ».** Le service MLflow ne contient pas le modèle : il interroge un serveur H2O qui le garde en
mémoire. C'est une dépendance cachée. Un simple contrôle « le port répond » ne la voit pas. Pour la détecter, on envoie
régulièrement une vraie prédiction de test et on déclenche une alerte si le code n'est pas 200, par exemple avec un flux
planifié comme au TP 7.

**5. Modèle à mettre en production.** La forêt manuelle du TP 3 : meilleur F1 (0,8669), pas de serveur supplémentaire et
explicable. Autres critères : latence, taille, dépendances, reprise après une panne. Si la latence devient la priorité, FLAML
répond environ 6 fois plus vite et pèse 44 Ko, contre 0,03 de F1 en moins.

**6. Reconstruire le modèle H2O dans deux ans.** Il faut garder le script et son commit, les données versionnées par DVC, la
graine et `max_models`, la version exacte de H2O, de Java et de Python, et le système utilisé (sous Linux, XGBoost
s'ajoute et le résultat change). Il est prudent de garder aussi l'installateur de H2O, car le modèle enregistré n'est lisible
que par la même version.
