# TP 11 - Projet fraude : modele + API REST + applications web et mobile

Les commandes utilisent `python -m ...` : sous Windows, Smart App Control peut bloquer uvicorn.exe ou flask.exe.

## API (dossier api/, port 8000)
    cd api
    copy .env.exemple .env        # puis renseigner API_KEY (cle-app-mobile-tp11 pour l'application mobile)
    python -m uvicorn api.main:app --host 0.0.0.0 --port 8000 --env-file .env

ou dans un conteneur :

    docker build -t fraude-api:tp11 api
    docker run -d --name fraude-tp11 -p 8000:8000 --env-file api/.env fraude-api:tp11

Le fichier api/.env (non commite) contient API_KEY et ORIGINES_WEB : les pages web
autorisees a appeler l'API, separees par des virgules (8081 Expo, 8082 Flutter web).
Apres toute modification de .env : redemarrer l'API. Verification : python verifier_cors.py

Le modele (api/models/model.pkl) n'est pas dans Git (.gitignore de tp-mlops). Le recreer depuis tp-mlops :

    python donnees.py                 # seulement si data/transactions.csv manque
    python tp4/donnees_v2.py          # idem : montants x 1,3
    python -m dvc repro
    copy models\model.pkl tp11-projet\api\models\

## Applications web (depuis ce dossier)
    python -m flask --app web_flask/app run --port 5000        # modele dans le site
    cd web_django                                              # appelle l'API
    $env:API_KEY = "cle-app-mobile-tp11"                      # meme cle que dans api/.env (obligatoire)
    python manage.py migrate
    python manage.py createsuperuser
    python manage.py runserver 8080

web_flask/app_v1.py est la version 1 (sans verification des bornes), gardee pour la demonstration.
Historique Django : http://localhost:8080/admin/

## Application mobile
Parcours choisi : React Native (Expo), dossier app_mobile/. Adresse et cle de l'API : src/config.js

    cd app_mobile
    npm install
    npm run web                   # port 8081 (ou npx expo start + Expo Go sur un telephone)
    node essai.mjs                # test de la couche service sans ecran (python muet.py pour le cas 5)

## Contrat
POST /v1/predict, en-tete X-API-Key
- envoi : {montant, anciennete, freq_24h, nuit}
- reponse : {fraude, probabilite, version_modele, id_requete}
- test : Mme Benali (1800, 30, 4, 1) -> probabilite 0.6738 avec notre modele
  (0.8899 dans l'enonce : notre jeu d'entrainement v2 a des montants x 1,3 ; 2340 MAD redonne 0.8899)

## Ports
8000 API, 5000 Flask, 8080 Django, 8081 Expo web, 8082 Flutter web, 8998 serveur muet
