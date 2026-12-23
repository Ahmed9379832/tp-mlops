# Etapes 4 et 6 : pose l'alias production sur la derniere version d'un modele
# usage : python src/promouvoir.py fraude-h2o   (ou fraude-flaml)
import sys, mlflow
from mlflow import MlflowClient
nom = sys.argv[1] if len(sys.argv) > 1 else 'fraude-h2o'
mlflow.set_tracking_uri('http://127.0.0.1:5000')
c = MlflowClient()
v = max(int(m.version) for m in c.search_model_versions(f"name='{nom}'"))
c.set_registered_model_alias(nom, 'production', v)    # derniere version
print(nom, ': version', v, 'promue')
