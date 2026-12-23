# Fiche modele - detection-fraude (foret du TP 3)
## Usage prevu
Signaler une transaction pour verification humaine. Le client recoit une raison et un contrefactuel.
## Usages exclus
Blocage definitif sans revue humaine (loi 09-08, art. 11). Octroi de credit.
## Donnees
transactions.csv, 5 000 lignes, 11,4 % de fraudes, version DVC du TP 4 (v2 : montants x 1,3).
## Performances (test, 1 250 transactions)
F1 0.8636 - precision 0.8769 - rappel 0.8507.
## Explicabilite
SHAP (TreeExplainer) par decision ; graphiques globaux journalises dans MLflow.
Variables les plus influentes : montant, puis anciennete, nuit, freq_24h.
## Equite (groupe A/B fictif du TP)
Fausses alertes : A 1,08 % ; B 2,13 %. Variable proxy identifiee : anciennete.
## Alternatives interpretables mesurees
Logistique + log(montant) : F1 0.8593. EBM : F1 0.8538.
## Limites connues
- Donnees synthetiques : les performances sur de vraies transactions ne sont pas connues.
- Montants v2 : le jeu d'entrainement a ete multiplie par 1,3 au TP 4. Les seuils en MAD ont donc
  augmente de 30 % : 1 800 MAD donne P = 0,6738 ici, contre 0,8899 avec les donnees v1.
  Un changement d'echelle des montants (inflation, autre devise) fausse le modele sans aucune erreur visible.
- Fraudes manquees : rappel 0,8507, soit environ 15 fraudes sur 100 non detectees.
- Seuil de decision fixe a 0,5, non optimise selon le cout d'une fraude ou d'une fausse alerte.
- LIME instable : le signe de l'anciennete (500 voisins) et de freq_24h (2 000 voisins) change selon la
  graine. Seuls le montant et la nuit peuvent etre communiques au client.
- Anciennete = variable proxy : les clients recents, plus nombreux dans le groupe B, subissent deux fois
  plus de fausses alertes. Le groupe A/B est fictif : une mesure sur de vrais groupes reste a faire.
- Effet non monotone : sans contrainte, le risque appris peut remonter localement avec l'anciennete.
- Aucune surveillance de la derive n'est en place ; seul le F1 est controle au reentrainement.
## Revue
Auteurs : Ahmed Slimi et [binome] - revue prevue dans 6 mois.
