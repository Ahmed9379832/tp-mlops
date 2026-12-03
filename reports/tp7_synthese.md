# TP 7 — Automatiser les workflows MLOps : synthèse

## Tableau comparatif

| Critère | Prefect (orchestrateur) | Node-RED (low-code) | Chaîne CI (GitHub Actions, GitLab CI) |
|---|---|---|---|
| Ce qui déclenche l'exécution | Une planification cron (`0 6 * * 1`, chaque lundi 6 h), un clic sur *Quick run* dans l'interface, ou un appel à son API | Un événement : un clic sur un bouton (inject), une minuterie (toutes les 10 s), une erreur attrapée (catch), une requête HTTP reçue | Une modification du code : `git push`, une *pull request*, un tag |
| Qui peut la modifier | Un développeur Python (le workflow est le fichier `flow_mlops.py`) | N'importe qui ayant accès à l'éditeur web, à la souris, sans écrire de code | Un développeur, par un fichier YAML dans le dépôt (`.github/workflows/*.yml`), relu en *pull request* |
| En cas d'échec | La tâche est réessayée (2 fois pour le pipeline), puis l'exécution passe en **Failed** (rouge) ; la tâche fautive et ses journaux sont visibles dans l'interface ; les tâches suivantes ne s'exécutent pas (aucun modèle promu) | Le nœud en erreur est signalé ; un nœud catch peut récupérer l'erreur et la transformer en alerte (debug, fichier `alertes.log`, mail...) ; si rien ne l'attrape, l'erreur reste silencieuse | Le *job* est marqué en échec (croix rouge sur le commit) ; la fusion peut être bloquée ; l'auteur est notifié par mail |
| Comment on la versionne | Naturellement : c'est du code Python commité dans Git | Pas nativement : il faut exporter le flux en JSON (`nodered/flows.json`) et le commiter ; un diff de JSON reste peu lisible | Naturellement : le fichier YAML est dans le dépôt, avec le code qu'il teste |
| Adapté à | Des **traitements** récurrents et longs, écrits en Python, avec dépendances entre étapes, réessais et historique (réentraînement, ingestion de données) | **Brancher** ces traitements sur des événements, faire de la surveillance et des alertes simples, donner un bouton à un profil métier | **Valider le code** à chaque modification : tests, lint, construction de l'image, éventuellement `dvc repro` sur un petit jeu de données |

**Conclusion** : Prefect exécute et surveille des **traitements** récurrents écrits en Python ; Node-RED branche ces traitements sur des **événements** (un bouton, une minuterie, une erreur) sans code ; une chaîne CI valide le **code** à chaque modification. Les trois sont complémentaires, pas concurrents.

## Réponses aux questions du compte rendu

### 1. Rôle d'un orchestrateur, d'un outil low-code et d'une chaîne CI
- **Orchestrateur (Prefect)** : fait tourner un *traitement de données* dans le bon ordre, au bon moment, avec réessais, journaux et historique. Il s'intéresse aux **données et aux modèles** : « le réentraînement de lundi a-t-il marché ? ».
- **Low-code (Node-RED)** : relie des systèmes entre eux à partir d'**événements** (clic, minuterie, erreur, message reçu), sans programmer. C'est la « colle » entre les outils et les personnes.
- **CI** : se déclenche quand le **code** change et vérifie qu'il ne casse rien (tests, qualité) avant qu'il soit fusionné ou déployé.

Analogie : dans une usine, la CI contrôle les **plans** de la machine avant de la construire, Prefect fait **tourner la chaîne de production** selon le planning, et Node-RED, ce sont les **boutons et les alarmes** sur le mur de l'atelier.

### 2. Le workflow échoue lundi à 6 h : comment l'équipe l'apprend-elle ?
Avec le TP tel quel, **personne n'est prévenu** : l'exécution est rouge dans l'interface Prefect, mais il faut aller la regarder. L'équipe doit y trouver : l'exécution en état *Failed*, **la tâche fautive** (pipeline ? validation ?), son **message d'erreur et ses journaux** (stderr de `dvc repro`, ou « F1 … < seuil 0.82 »), le nombre de réessais effectués, et la confirmation qu'**aucun modèle n'a été promu** (le modèle en production reste l'ancien).

Pour être prévenu : une **automation Prefect** (« quand un flow run passe en Failed → envoyer un mail / un message Slack / appeler un webhook »). **Node-RED** peut aider de deux façons : recevoir ce webhook (nœud *http in*) et le transformer en alerte (mail, Teams, fichier journal), ou interroger régulièrement l'API Prefect (`/api/flow_runs/filter`, état Failed) avec un inject toutes les N minutes et alerter s'il trouve un échec récent — exactement comme le flux 2 surveille le modèle.

### 3. Deux réessais sur le pipeline, aucun sur la validation : pourquoi ?
- Le pipeline (`dvc repro`) peut échouer pour une cause **passagère** : fichier verrouillé, disque ou réseau momentanément indisponible, remote DVC injoignable. Réessayer 10 s plus tard a une vraie chance de réussir.
- La validation est **déterministe** : avec les mêmes données et le même modèle, le F1 sera toujours le même. Si F1 = 0,20 < 0,82, réessayer donnera 0,20 encore deux fois. Pire, réessayer une règle de qualité reviendrait à « insister jusqu'à ce que ça passe » : un refus de qualité doit être une **décision**, pas un incident technique.

Règle générale : on réessaie les erreurs **techniques transitoires**, jamais les erreurs **métier**.

### 4. Risques du bouton « réentraîner » ouvert à tous, et protections
**Risques** : n'importe qui sur le réseau peut lancer des réentraînements à répétition (saturation du poste ou des serveurs, coût de calcul) ; Node-RED et l'API Prefect sont sans authentification par défaut, donc n'importe qui peut aussi **modifier le flux** (changer l'URL, ajouter un nœud qui exfiltre des données) ; lancement au mauvais moment (pendant une mise à jour des données) ; aucune traçabilité de *qui* a cliqué.

**Protections** :
- activer l'authentification de l'éditeur Node-RED (`adminAuth` dans `settings.js`) et de l'API Prefect, et ne pas exposer les ports 1880 et 4200 hors de la machine (écoute sur 127.0.0.1) ;
- n'exposer au métier qu'un **tableau de bord** (Node-RED Dashboard) avec le bouton, pas l'éditeur ;
- **limiter la fréquence** (nœud *delay* en mode *rate limit* : 1 lancement par heure) et refuser un lancement si une exécution est déjà en cours (limite de concurrence du work pool Prefect) ;
- **tracer** qui a cliqué (paramètre ou tag sur l'exécution Prefect) ;
- garder la **règle de qualité** : même lancé par erreur, un mauvais modèle ne sera jamais promu ; et éventuellement exiger une validation humaine avant la promotion en production.

### 5. L'incident de la règle « otherwise »
Quand le service du modèle est tombé, le nœud *http request* a émis une erreur (attrapée par le catch) **mais aussi** un message dont le `payload` contenait le texte de l'erreur. Ce message est arrivé dans le switch : `payload.predictions[0]` n'existait pas, donc la règle « == 1 » ne correspondait pas… et il est parti dans **« otherwise »**, branchée sur « Transaction normale ». Résultat : la panne s'affichait comme un fonctionnement normal.

Avec « == 0 », un message qui n'est ni 0 ni 1 ne sort par aucune sortie : la panne n'est plus déguisée en cas normal, et c'est le catch qui l'annonce.

**Leçon** : une surveillance ne doit jamais mettre « tout le reste » dans la case « tout va bien ». Il faut reconnaître explicitement le cas normal, et traiter tout ce qui est inattendu comme suspect. Et il faut **tester le cas de panne** (ici en coupant le service), pas seulement le cas où tout marche : une alarme qu'on n'a jamais vue sonner n'est pas une alarme testée.

### 6. Interface graphique contre fichier versionné
**Avantages de l'interface graphique** : rapide à construire, lisible d'un coup d'œil (on « voit » le flux), accessible à des profils non développeurs, modifiable et testable en direct.

**Risques** : la vérité est dans l'outil et non dans Git ; une modification faite à la souris n'est ni relue ni tracée (qui a changé le seuil ? quand ?) ; on peut casser la production en cliquant sur *Deploy* ; pas de tests automatiques ; difficile de reproduire le même flux sur une autre machine.

**L'export JSON ne règle pas tout** : il faut penser à exporter **après chaque modification** (sinon Git est en retard sur la réalité) ; le diff JSON est peu lisible (positions x/y, identifiants aléatoires) donc la relecture est difficile ; l'export contient des **chemins propres à la machine** (ici `C:\Users\...\alertes.log`) et des identifiants propres à un serveur Prefect (l'id du déploiement) ; les identifiants secrets (credentials) ne sont pas exportés, il faut les ressaisir. Mieux : activer le mode **Projects** de Node-RED, qui enregistre les flux directement dans un dépôt Git, et paramétrer les chemins et URL par variables d'environnement.

### 7. Un autre déclencheur que la date ou le clic
- **L'arrivée de nouvelles données** : quand `data/transactions.csv` change (nouveau hash DVC, nouveau fichier déposé dans un dossier ou un bucket). Détection : un nœud Node-RED *watch* sur le dossier, ou une tâche qui compare le hash du fichier à celui de `dvc.lock`.
- **La dérive des données (data drift)** : la distribution des transactions reçues en production s'éloigne de celle de l'entraînement (montants moyens, part de transactions de nuit…). Détection : calculer régulièrement un test statistique (Kolmogorov-Smirnov, PSI, ou un rapport Evidently) sur les données récentes et déclencher si le seuil est dépassé.
- **La baisse de performance** : quand les vraies étiquettes arrivent (fraudes confirmées), le F1 en production descend sous 0,82. Détection : une tâche planifiée qui recalcule le F1 sur la dernière semaine.

Dans tous les cas, le détecteur appelle la même API que le bouton du flux 1 (`/api/deployments/<id>/create_flow_run`) : le réentraînement reste le même, seul le déclencheur change.

## Écarts par rapport à l'énoncé (environnement Windows)

- **Smart App Control** (Windows Security) est activé sur le poste : il bloque les lanceurs `.exe` non signés créés par pip dans le `.venv` (`dvc.exe`, `prefect.exe`, `pip.exe`, `uvicorn.exe`). Toutes les commandes ont donc été lancées par `python -m <outil>` (même programme, démarré par `python.exe` qui est signé). Dans `flow_mlops.py`, la tâche `rejouer_pipeline` appelle `[sys.executable, '-m', 'dvc', 'repro']` au lieu de `['dvc', 'repro']`.
- **Service du modèle** : `mlflow models serve` lance `uvicorn.exe`, bloqué lui aussi. Le service a été démarré avec la commande équivalente `python -m uvicorn --host 127.0.0.1 --port 8101 mlflow.pyfunc.scoring_server.app:app` (variable `__pyfunc_model_path__=models:/fraude-flaml@production`) : même modèle, même port, même API `/invocations`.
- **Migration de poste** : le projet a été recopié depuis l'ancien PC. Les chemins d'artefacts enregistrés dans `mlflow.db` (`C:/Users/lenovo/...`) ont été corrigés vers le dossier actuel pour que le registre MLflow retrouve le modèle `fraude-flaml@production`.
- **Versions** : Prefect 3.9.0 exige `fastapi < 0.151` ; SQLAlchemy a été ramené en 2.0.x.

Leçon MLOps : un pipeline « qui marche sur ma machine » dépend aussi de son environnement (politique de sécurité de l'OS, chemins absolus dans les métadonnées, versions des dépendances). D'où l'intérêt de fichiers de dépendances figés et de chemins relatifs.
