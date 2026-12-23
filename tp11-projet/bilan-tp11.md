# TP 11 - Bilan
Parcours mobile : React Native (Expo). Appareil : navigateur (Edge, taille telephone 390 x 760).
Captures et sorties : ../captures/tp11/

## Contrat (etape 3)
| Champ envoye | Type | Bornes | | Champ renvoye | Type |
|---|---|---|---|---|---|
| montant | float | > 0 et <= 1 000 000 | | fraude | bool |
| anciennete | int | 0 a 600 (mois) | | probabilite | float |
| freq_24h | int | 0 a 500 | | version_modele | str |
| nuit | int | 0 ou 1 | | id_requete | str |

Codes : 200 prediction, 401 cle absente ou fausse, 422 donnees refusees, 429 plus de 60 requetes par minute.
Adresse : localhost sur le poste ; l'API repond aussi par l'adresse IP du poste sur le reseau (teste : 200 OK).

## Flask et Django (etapes 4 a 9)
| Test | Flask v1 | Flask v2 | Django |
|---|---|---|---|
| Mme Benali | Fraude probable, 0.6738 | Fraude probable, 0.6738 | Fraude probable, 0,6738, modele 1.0.0, ref. f205fa09 |
| montant = -5 | **Transaction normale, 0.0011** | Valeur hors bornes : montant | Assurez-vous que cette valeur est superieure ou egale a 0.01 |
| API arretee | (sans objet) | (sans objet) | Service de prediction indisponible, reessayez plus tard. |

L'enonce attend 0.8899 : ecart explique dans le README (donnees v2, montants x 1,3).

## Couche service (etape 12)
| Cas | Resultat | Duree |
|---|---|---|
| 1. Benali | probabilite 0.6738 | 128 ms |
| 2. montant = -5 | Donnees saisies invalides. | 8 ms |
| 3. mauvaise cle | Application non autorisee. | 3 ms |
| 4. API arretee | Pas de connexion au service. | 6 ms |
| 5. API muette (delai 3 s) | Le service ne repond pas, reessayez. | 3010 ms |

## Plan de tests (etape 17)
| # | Test | Message attendu | Obtenu | Capture |
|---|---|---|---|---|
| 1 | Mme Benali | verdict, probabilite, version, reference | Fraude probable, 0.6738, 1.0.0, ref. d1fb18bc | 17_1_benali.png |
| 2 | montant = -5 | Donnees saisies invalides. | conforme | 17_2_moins5.png |
| 3 | mauvaise cle | Application non autorisee. | conforme | 17_3_mauvaise_cle_benali.png |
| 4 | conteneur arrete | Pas de connexion / Service indisponible | conforme (mobile et Django) | 17_4_arrete_benali.png, 17_4_django_arrete.png |
| 5 | API muette | Le service ne repond pas, reessayez. | conforme, apres 8,4 s | 17_5_muette_benali.png |
| 6 | sans CORS (web) | Pas de connexion au service. | conforme ; console : « blocked by CORS policy » ; journal : OPTIONS 400 | 17_6_sans_cors_benali.png |
| 7 | Django, montant -5 | refuse, aucune ligne dans le journal | conforme (4 requetes POST avant, 4 apres) | 17_7_django_moins5.png |
| 8 | mode avion (tel.) | Pas de connexion au service. | **simule** : navigateur mis hors ligne, message conforme ; non teste sur un vrai telephone | 17_8_horsligne.png |

## Trace (etape 16)
- Reference application : d1fb18bc
- Reference Django : 35f62158
- Lignes du journal du conteneur (17_plan_de_tests.txt) :
  - `prediction id=d1fb18bc version=1.0.0 proba=0.6738 duree_ms=37.3`, precedee de `OPTIONS /v1/predict 200`
  - `prediction id=35f62158 version=1.0.0 proba=0.6738 duree_ms=52.1`, sans ligne OPTIONS (appel de serveur a serveur)

## Non fait
Bonus APK Android et essai sur un telephone reel (il faut Android Studio ou un telephone).
