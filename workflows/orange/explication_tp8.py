"""TP 8, etape 12 : construit le workflow Orange, le calcule, releve les valeurs et enregistre
workflows/explication-tp8.ows et les captures. A lancer dans le conteneur orange-tp8 (voir Dockerfile).
Utilise les vrais widgets d'Orange, avec les reglages demandes par l'enonce."""
import os, sys, time
from importlib.metadata import entry_points
import numpy as np
from AnyQt.QtCore import QModelIndex, Qt
from AnyQt.QtWidgets import QApplication
os.environ.setdefault("QTWEBENGINE_DISABLE_SANDBOX", "1")
app = QApplication(sys.argv[:1])

from orangewidget.workflow.widgetsscheme import WidgetsScheme
from orangecanvas.registry import WidgetRegistry
from orangecanvas.scheme import SchemeNode, SchemeLink
import io
from orangewidget.workflow import discovery

RACINE, SORTIE = "/tp", "/tp/captures/tp08"
reg = WidgetRegistry()
disc = discovery.WidgetDiscovery(reg)
disc.run(entry_points(group="orange.widgets"))
scheme = WidgetsScheme(title="Explication TP 8", description="Dossier de Mme Benali : SHAP, ICE et importances sans code")

def scheme_to_ows(s):
    b = io.BytesIO()
    s.save_to(b, pretty=True, pickle_fallback=True)
    return b.getvalue()

def attendre(cond, limite=240, quoi=""):
    fin = time.time() + limite
    while time.time() < fin:
        app.processEvents()
        if cond():
            return
        time.sleep(0.02)
    raise TimeoutError(quoi)

def pause(s):
    fin = time.time() + s
    attendre(lambda: time.time() > fin, s + 5)

def noeud(qname, titre, pos):
    n = SchemeNode(reg.widget(qname), title=titre, position=pos)
    scheme.add_node(n)
    return n, scheme.widget_for_node(n)

def relier(a, sortie, b, entree):
    s = next(c for c in a.output_channels() if c.name == sortie)
    e = next(c for c in b.input_channels() if c.name == entree)
    scheme.add_link(SchemeLink(a, s, b, e))

E = "orangecontrib.explain.widgets."
f1, w_f1 = noeud("Orange.widgets.data.owfile.OWFile", "transactions.csv", (100, 250))
ech, w_ech = noeud("Orange.widgets.data.owdatasampler.OWDataSampler", "Data Sampler", (250, 250))
rf, w_rf = noeud("Orange.widgets.model.owrandomforest.OWRandomForest", "Random Forest", (420, 120))
fi, w_fi = noeud(E + "owpermutationimportance.OWPermutationImportance", "Feature Importance", (640, 60))
em, w_em = noeud(E + "owexplainmodel.OWExplainModel", "Explain Model", (640, 180))
ice, w_ice = noeud(E + "owice.OWICE", "ICE", (640, 300))
ep, w_ep = noeud(E + "owexplainprediction.OWExplainPrediction", "Explain Prediction", (640, 420))
f2, w_f2 = noeud("Orange.widgets.data.owfile.OWFile", "benali.csv", (420, 470))

# File : fraude en target / categorical ; nuit categorielle (choix d'Orange pour 0/1)
def ouvrir(w, chemin, types):
    w.add_path(chemin)
    w.load_data()
    m = w.domain_editor.model()
    for i in range(m.rowCount(QModelIndex())):
        nom = m.index(i, 0).data()
        for col, val in types.get(nom, {}).items():
            m.setData(m.index(i, col), val, Qt.ItemDataRole.EditRole)
    w.apply_domain_edit()
    print(os.path.basename(chemin), "->", [(v.name, type(v).__name__) for v in w.data.domain.attributes])

ouvrir(w_f1, RACINE + "/data/transactions.csv", {"fraude": {1: "categorical", 2: "target"}, "nuit": {1: "categorical"}})
ouvrir(w_f2, RACINE + "/workflows/benali.csv", {"nuit": {1: "categorical"}, "anciennete": {1: "numeric"},
                                              "freq_24h": {1: "numeric"}, "montant": {1: "numeric"}})

# Data Sampler : 75 %, replicable, stratifie ; Random Forest : 100 arbres, entrainement replicable
w_ech.sampling_type, w_ech.sampleSizePercentage = w_ech.FixedProportion, 75
w_ech.use_seed, w_ech.stratify = True, True
w_rf.n_estimators, w_rf.use_random_state = 100, True
w_rf.settings_changed()

relier(f1, "Data", ech, "Data")
relier(ech, "Data Sample", rf, "Data")
for n in (fi, em, ice):
    relier(rf, "Model", n, "Model")
    relier(ech, "Remaining Data", n, "Data")
relier(rf, "Model", ep, "Model")
relier(ech, "Data Sample", ep, "Background Data")
relier(f2, "Data", ep, "Data")

TOUS = (w_fi, w_em, w_ice, w_ep)

def fini():
    return not scheme.signal_manager.has_pending() and all(w.task is None for w in TOUS)

def calculer(quoi):
    pause(3)
    attendre(fini, 300, quoi)
    pause(1)

calculer("calcul initial")
# Target class = 1 dans Explain Model, ICE et Explain Prediction ; variable montant dans ICE
for w in (w_em, w_ice, w_ep):
    c = w._target_combo
    i = [c.itemText(k) for k in range(c.count())].index("1")
    c.setCurrentIndex(i)
    c.activated[int].emit(i)
w_ice.feature = next(v for v in w_ice.data.domain.attributes if v.name == "montant")
w_ice.set_list_view_selection()
calculer("classe 1")

# ---- valeurs relevees
def erreurs(w):
    return [str(m) for g in w.message_groups for m in g.active]
for w in (w_f1, w_ech, w_rf, w_f2) + TOUS:
    if erreurs(w):
        print("message", w.name, ":", erreurs(w))
print("variable cible :", w_ep.background_data.domain.class_var, w_ep.background_data.domain.class_var.values)
print("apprentissage", len(w_ep.background_data), "lignes ; reste", len(w_em.data), "lignes ; arbres", len(w_ep.model.skl_model.estimators_))

r = w_ep._OWExplainPrediction__results
k = w_ep.target_index
print(f"\nExplain Prediction (Mme Benali), classe cible {w_ep._target_combo.currentText()}")
print(f"prediction {r.predictions[0][k]:.4f} ; valeur de base {r.base_value[k]:.4f}")
contrib = {a.name: v for a, v in zip(r.transformed_data.domain.attributes, r.values[k][0])}
for nom, v in sorted(contrib.items(), key=lambda t: -abs(t[1])):
    print(f"  {nom:12s} {v:+.4f}")
print(f"  total nuit   {sum(v for n, v in contrib.items() if n.startswith('nuit')):+.4f}")
print(f"  base + contributions = {r.base_value[k] + sum(contrib.values()):.4f}")

d = w_ep.data.copy()
with d.unlocked():
    d.X[0, d.domain.index("montant")] = 2340
print(f"  verification : montant 2340 (= 1800 x 1,3) -> {w_ep.model(d, w_ep.model.Probs)[0][k]:.4f}")

imp = w_fi.results.x.mean(axis=1)
print(f"\nFeature Importance (baisse de {w_fi._score_combo.currentText()}, {w_fi.n_repeats} permutations)")
for j in np.argsort(-imp):
    print(f"  {w_fi.results.names[j]:12s} {imp[j]:.4f}")

ri = w_ice._OWICE__results
x, y = np.asarray(ri.x_data).ravel(), np.asarray(ri.y_average[w_ice.target_index]).ravel()
print("\nICE, courbe moyenne, classe 1, variable", w_ice.feature.name)
for j in np.linspace(0, len(x) - 1, 12).astype(int):
    print(f"  {x[j]:10.1f} -> {y[j]:.3f}")

# ---- captures
for w, nom, taille in ((w_fi, "feature_importance", (820, 420)), (w_em, "explain_model", (900, 460)),
                       (w_ice, "ice_montant", (900, 560)), (w_ep, "explain_prediction", (760, 620))):
    w.resize(*taille)
    w.show()
    pause(1.5)
    w.grab().save(f"{SORTIE}/12_orange_{nom}.png")
    w.hide()

from orangecanvas.document.schemeedit import SchemeEditWidget
from orangecanvas.registry.qt import QtWidgetRegistry
from Orange.widgets.utils.filedialogs import RecentPath
ed = SchemeEditWidget()
ed.setRegistry(QtWidgetRegistry(reg))
ed.setScheme(scheme)
ed.resize(1000, 640)
ed.show()
pause(1.5)
ed.grab().save(f"{SORTIE}/12_orange_workflow.png")

# ---- enregistrement : chemins valables sur le poste, avec repli relatif au dossier du .ows
POSTE = os.environ.get("RACINE_POSTE", RACINE)
w_f1.recent_paths = [RecentPath(POSTE + "/data/transactions.csv", "basedir", "../data/transactions.csv")]
w_f2.recent_paths = [RecentPath(POSTE + "/workflows/benali.csv", "basedir", "benali.csv")]
scheme.sync_node_properties()
with open(RACINE + "/workflows/explication-tp8.ows", "wb") as f:
    f.write(scheme_to_ows(scheme))
print("\nworkflow enregistre : workflows/explication-tp8.ows")
sys.stdout.flush()
os._exit(0)
