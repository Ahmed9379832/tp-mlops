# TP 11 — Applications web et mobile : compte rendu

Auteurs : Ahmed Slimi et [binôme]. Dossier : `tp11-projet/`. Parcours mobile : **React Native (Expo)**.
Contrat, plan de tests et trace : `tp11-projet/bilan-tp11.md`. Captures : `captures/tp11/`.

> Mme Benali obtient 0,6738 et non 0,8899 (données v2, montants × 1,3 ; explication dans le README du projet).

## Réponses aux questions

**1. Montant de −5 dans Flask v1.** Le modèle est une suite de comparaisons (« montant ≤ seuil ? ») : −5 passe simplement du côté
des petits montants et donne 0,0011. Il ne sait pas qu'un montant négatif n'existe pas. On vérifie maintenant à trois endroits :
le schéma Pydantic de l'API, les `BORNES` de Flask v2 et le formulaire Django (plus le navigateur). L'application mobile ne
vérifie pas elle-même : elle s'appuie sur le 422 de l'API.

**2. Nouvelle version du modèle.** Avec Flask, il faut recopier `model.pkl` et redéployer chaque application, avec le risque que deux
applications donnent deux réponses. Avec Django, on met à jour l'API seule : toutes les applications en profitent. En échange, le
site dépend de l'API et doit gérer sa panne.

**3. Fichiers Django.** `models.py` décrit la table de l'historique ; `forms.py` les champs et leurs bornes ; `views.py` le traitement
(formulaire, appel de l'API, enregistrement) ; `urls.py` relie une adresse à une vue ; `admin.py` affiche l'historique. La base garde
le dossier (montant, ancienneté, fréquence, nuit), que le journal de l'API n'écrit pas : le site en a besoin pour son métier et son
accès est protégé par un compte, alors qu'un journal est lu par beaucoup de personnes et d'outils. `id_requete` relie les deux.

**4. CORS.** C'est une règle du **navigateur** : une page venue de `localhost:8081` ne peut appeler `localhost:8000` que si l'API
l'autorise. Django appelle depuis le serveur et le téléphone depuis une application native : aucun navigateur, donc pas de
CORS (le journal ne montre pas de ligne `OPTIONS` pour Django). Pour le port 8090 : ajouter `http://localhost:8090` à
`ORIGINES_WEB`, redémarrer l'API, vérifier avec `verifier_cors.py`.

**5. `localhost` dans l'émulateur.** Il désigne l'émulateur lui-même, pas le poste. `10.0.2.2` est un alias du poste qui n'existe que
dans l'émulateur ; dans Chrome, l'appel attend puis échoue. `kIsWeb` vaut vrai dans un navigateur et choisit alors `localhost`.
Pour un vrai téléphone : l'adresse IP du poste sur le même wifi (`http://192.168.x.y:8000`).

**6. Tester la couche service d'abord.** Si l'écran affiche une erreur plus tard, on sait que la communication marche déjà : le
problème vient de l'écran. C'est aussi plus rapide (cinq situations en une commande). Sans délai d'attente, le cas 5
resterait bloqué sans message ; avec 3 s, il répond en 3 010 ms.

**7. Quatre états.** Saisie, chargement, résultat, erreur. Le bouton est désactivé pendant l'appel pour éviter les doubles envois
(deux prédictions, deux lignes de journal, quota de 60 par minute consommé) et montrer que la demande est en cours.

**8. Passage au conteneur.** Le contrat n'a pas changé : même adresse, même port, mêmes champs, même en-tête, même `.env`. Les
applications dépendent du contrat, pas de la façon dont l'API est lancée.

**9. La clé.** Elle reste secrète dans Django, car elle ne quitte pas le serveur. Dans l'application mobile, elle est livrée à tous et
peut être extraite : elle identifie l'application, elle ne protège rien. Pour le grand public : connexion de l'utilisateur (OAuth2 /
OpenID Connect) avec un jeton de courte durée, ou un serveur intermédiaire qui garde la clé, plus une limite par utilisateur.
(Ici la clé de démonstration figure aussi dans `src/config.js`, donc dans Git : elle ne doit servir à rien d'autre.)

**10. HTTP en clair.** Côté API : HTTPS avec un certificat reconnu, en général sur un proxy (Nginx, passerelle). Côté application :
adresse `https://...` et suppression de `usesCleartextTraffic`.

## Livrables
- [x] `tp11-projet/` : api, web_flask, web_django, app_mobile, README, .gitignore (sans `.env`, base ni `node_modules`)
- [x] `bilan-tp11.md` complété
- [x] Captures : Flask, Django, administration, quatre états mobiles, plan de tests
- [x] Trace référence / journal (`17_plan_de_tests.txt`)
- [ ] Test 8 sur un vrai téléphone : seulement simulé (navigateur hors ligne)
- [ ] Bonus APK : non réalisé (Android Studio requis)
