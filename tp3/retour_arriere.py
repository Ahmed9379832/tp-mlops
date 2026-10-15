# Etape 5 : retour arriere = deplacer l'alias, sans rien reconstruire
from mlflow import MlflowClient
import mlflow, pandas as pd
mlflow.set_tracking_uri('http://127.0.0.1:5000')
c = MlflowClient()
# 8500.0 et non 8500 : la signature attend un nombre a virgule (double) pour montant
X = pd.DataFrame([{'montant': 8500.0, 'anciennete': 3, 'freq_24h': 9, 'nuit': 1}])
c.set_registered_model_alias('fraude', 'production', 2)   # on promeut la v2
print('servi (v2) :', mlflow.pyfunc.load_model('models:/fraude@production').predict(X))
c.set_registered_model_alias('fraude', 'production', 1)   # retour arriere immediat
print('servi (v1) :', mlflow.pyfunc.load_model('models:/fraude@production').predict(X))
