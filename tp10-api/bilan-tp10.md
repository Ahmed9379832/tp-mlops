# TP 10 - Bilan
Sorties completes : ../captures/tp10/

## Mesures (etapes 6 et 7)
| Mesure | req/s | mediane | p95 |
|---|---|---|---|
| Modele charge une seule fois | 33 | 31.7 ms | 44.1 ms |
| Modele recharge a chaque appel | 11 | 88.2 ms | 112.7 ms |
| 1 processus, 20 clients | 39 | 507.5 ms | 638.7 ms |
| 2 processus, 20 clients | 65 | 300.6 ms | 511.3 ms |

Mesures faites sur 127.0.0.1. Avec `localhost`, Windows essaie d'abord IPv6 (::1), ce qui ajoute environ 2 s
par nouvelle connexion et fausse completement la mesure.

## Securite (etapes 9 a 16)
| Pratique | Attaque | Brouillon | Version securisee |
|---|---|---|---|
| 1 HTTPS | espion | cle `admin` et dossier client lus en clair | octets chiffres (16 03 01..., 17 03 03...) |
| 2 Cle d'API | dictionnaire | trouvee en 11 essais | 14 essais, 14 refus (401) |
| 3 Secrets | docker history | cle lisible (docker history et printenv) | aucune trace de cle |
| 4 Validation | entrees piegees | 3 predictions absurdes (200), 3 plantages (500) | 6 refus (422) |
| 5 Limite de debit | 100 requetes | 100 reponses 200 | 53 reponses 200, 47 reponses 429 |
| 6 Erreurs discretes | montant = abc | 5 280 caracteres : chemin, ligne de code, bibliotheques ; 21 apres correction | 422, 151 caracteres, rien du code |
| 7 Sans privileges | touch dans models/ | root, fichier pirate cree | utilisateur app, Permission denied |
| 8 Journal | lecture des logs | cle et dossier client ecrits | id, version, probabilite, duree ; 401, 422, 429 visibles |

53 reponses 200 et non 60 : les 7 requetes refusees en 422 juste avant comptent aussi dans la fenetre d'une minute.

## Ecarts par rapport a l'enonce
- Mme Benali : 0.6738 au lieu de 0.8899 (modele entraine sur les donnees v2, montants x 1,3).
  Avec 1 800 x 1,3 = 2 340 MAD, l'API repond bien 0.8899 (04_codes_http.txt).
- Ports : Flask 5010 et FastAPI 8010 a l'etape 2 ; conteneurs 8091 et 8092 a l'etape 15 (ports deja occupes).
- L'environnement garde fastapi 0.150.0 (contrainte de Prefect 3.9.0) ; l'image Docker utilise bien 0.162.2.
  C'est pourquoi le libelle du 422 est « Unprocessable Entity » en local.
