"""TP 5, etapes 5 et 6 : rouvre workflows/fraude-tp5.ows (sans le modifier), le calcule et enregistre
les captures Test and Score avant / apres amelioration et la matrice de confusion.
A lancer dans le conteneur orange-tp8 (voir Dockerfile)."""
import os, sys, time
from importlib.metadata import entry_points
from AnyQt.QtCore import QModelIndex, Qt
from AnyQt.QtWidgets import QApplication
app = QApplication(sys.argv[:1])
from orangewidget.workflow.widgetsscheme import WidgetsScheme
from orangewidget.workflow import discovery
from orangecanvas.registry import WidgetRegistry
from orangecanvas.registry.qt import QtWidgetRegistry
from orangecanvas.scheme.readwrite import scheme_load, PickleFallback
from orangecanvas.document.schemeedit import SchemeEditWidget
from sklearn.metrics import f1_score, precision_score, recall_score, accuracy_score, confusion_matrix

SORTIE = "/tp/captures/tp05"
reg = WidgetRegistry()
discovery.WidgetDiscovery(reg).run(entry_points(group="orange.widgets"))
sc, err = WidgetsScheme(env={"basedir": "/tp/workflows"}), []
with open("/tp/workflows/fraude-tp5.ows", "rb") as f:
    scheme_load(sc, f, reg, err.append, pickle_fallback=PickleFallback.UNRESTRICTED)
print("erreurs de lecture :", err)
N = {n.title: n for n in sc.nodes}
W = {t: sc.widget_for_node(n) for t, n in N.items()}
W["Save Model"].auto_save = False  # ne pas reecrire models/fraude-gb.pkcls

def pause(s):
    fin = time.time() + s
    while time.time() < fin:
        app.processEvents()
        time.sleep(0.02)

ts = W["Test and Score"]
def calculer():
    pause(3)
    fin = time.time() + 60
    while time.time() < fin and (sc.signal_manager.has_pending() or ts.isInvalidated() or not ts.isReady()
                                 or any(s.results is None for s in ts._learner_slots())):
        pause(0.2)
    pause(1)

def slots():
    return list(ts.learners.values()) if hasattr(ts, "learners") else []
ts._learner_slots = slots

# le chemin enregistre est celui du premier poste : on redesigne le fichier et la cible
w = W["File"]
w.add_path("/tp/data/transactions.csv")
w.load_data()
m = w.domain_editor.model()
for i in range(m.rowCount(QModelIndex())):
    if m.index(i, 0).data() == "fraude":
        m.setData(m.index(i, 1), "categorical", Qt.ItemDataRole.EditRole)
        m.setData(m.index(i, 2), "target", Qt.ItemDataRole.EditRole)
w.apply_domain_edit()

def releve(titre):
    print(f"\n=== {titre}")
    print(f"{'modele':22s}    CA     F1   Prec  Recall")
    for s in slots():
        r = s.results.value if hasattr(s.results, "value") else s.results
        a, p = r.actual, r.predicted[0]
        print(f"{s.learner.name:22s} {accuracy_score(a,p):.3f}  {f1_score(a,p):.3f}  {precision_score(a,p):.3f}  {recall_score(a,p):.3f}")
        if s.learner.name == "Gradient Boosting":
            print("   matrice", confusion_matrix(a, p).tolist())

def capture(w, nom, taille):
    w.resize(*taille); w.show(); pause(1.5)
    w.grab().save(f"{SORTIE}/{nom}.png"); w.hide()

calculer()
print("reglages : target", ts.class_selection, "| methode", ts.resampling, "| arbres", W["Random Forest"].n_estimators,
      "| echantillon", W["Data Sampler"].sampleSizePercentage, W["Data Sampler"].use_seed, W["Data Sampler"].stratify)
ts.class_selection = "1"; ts._on_target_class_changed() if hasattr(ts, "_on_target_class_changed") else None
pause(1)
apres = W["Random Forest"].n_estimators
releve("apres amelioration (workflow tel qu'enregistre)")
capture(ts, "06_orange_scores_apres", (900, 480))
cm = W["Confusion Matrix"]
i = [k for k, nom in enumerate(cm.learners) if nom == "Gradient Boosting"][0]
cm.selected_learner = [i]; cm._learner_changed() if hasattr(cm, "_learner_changed") else cm._update(); pause(1)
capture(cm, "06_orange_matrice_gb", (800, 420))
capture(W["ROC Analysis"], "06_orange_roc", (900, 620))
ed = SchemeEditWidget(); ed.setRegistry(QtWidgetRegistry(reg)); ed.setScheme(sc); ed.resize(1050, 620); ed.show(); pause(1.5)
ed.grab().save(f"{SORTIE}/06_orange_workflow.png")

# etat de l'etape 5 : sans normalisation et avec 10 arbres
sc.remove_link(next(l for l in sc.links if l.source_node is N["Preprocess"]))
rf = W["Random Forest"]; rf.n_estimators = 10; rf.settings_changed(); rf.commit.now() if hasattr(rf, "commit") else rf.apply()
calculer()
releve("avant amelioration (sans Preprocess, 10 arbres)")
capture(ts, "05_orange_scores_avant", (900, 480))
sys.stdout.flush(); os._exit(0)
