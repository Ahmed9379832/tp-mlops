import mlflow
from mlflow import MlflowClient
mlflow.set_tracking_uri('http://127.0.0.1:5000')
RUN_ID = '43a4294fcefd4354b22676d46a3b41a0'
mv = mlflow.register_model(f'runs:/{RUN_ID}/model', 'fraude-tp1')
MlflowClient().set_registered_model_alias('fraude-tp1', 'production', mv.version)
print('version', mv.version, 'promue en production')