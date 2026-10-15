# Etape 2 : inspecter le modele packagé (chemins MLflow 3 : mlartifacts/<exp>/models/m-.../artifacts)
import glob, os, mlflow
mlflow.set_tracking_uri('http://127.0.0.1:5000')
exp = mlflow.get_experiment_by_name('tp3-registre')
dossiers = sorted(glob.glob(f'mlartifacts/{exp.experiment_id}/models/*/artifacts'),
                  key=os.path.getmtime)
dossier = dossiers[-1]                       # le dernier modele journalise
print('dossier :', dossier)
print('contenu :', '  '.join(sorted(os.listdir(dossier))))
print('\n--- debut du fichier MLmodel ---')
print(''.join(open(os.path.join(dossier, 'MLmodel')).readlines()[:40]))
