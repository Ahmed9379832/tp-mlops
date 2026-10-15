# Etapes 6 et 7 : appeler le service HTTP du modele promu (lance sur le port 8000)
import json, requests
URL = 'http://127.0.0.1:8000/invocations'

print('=== Appel valide ===')
ok = {'dataframe_records': [{'montant': 8500.0, 'anciennete': 3, 'freq_24h': 9, 'nuit': 1}]}
r = requests.post(URL, json=ok)
print('code HTTP :', r.status_code)
print(r.text)

print('\n=== Appel invalide (colonnes manquantes) ===')
ko = {'dataframe_records': [{'montant': 8500.0}]}
r = requests.post(URL, json=ko)
print('code HTTP :', r.status_code)
print(json.dumps(r.json(), indent=2, ensure_ascii=False))
