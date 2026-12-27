# Socle commun des scripts DirtWing pour SolidCraft (cad/solidcraft/dwNN_*.py).
# Les scripts SONT la CAO : le client Python lance un SolidCraft sans fenêtre, le
# script construit, se contrôle par des nombres, et enregistre le modèle dans
# cad/solidcraft/model/dirtWing.sc (artefact régénérable, non commité).
# Méthode : .claude/skills/dirtwing-cao-solidcraft/SKILL.md

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
MODEL_DIR = os.path.join(HERE, "model")
# Un composant peut vivre dans son propre fichier (essai d'assemblage, étude st18) : DIRTWING_MODEL
# désigne alors le fichier que les scripts ouvrent et enregistrent, toujours sous model/.
MODEL = os.path.join(MODEL_DIR, os.environ.get("DIRTWING_MODEL") or "dirtWing.sc")

# SolidCraft construit depuis les sources n'installe pas de solidcraft-cli :
# le lanceur voisin fait tourner l'application en mode CLI. Sans effet si
# SOLIDCRAFT_CLI est déjà défini (SolidCraft installé, autre binaire).
if os.name == "nt":
    os.environ.setdefault("SOLIDCRAFT_CLI", os.path.join(HERE, "solidcraft-cli.cmd"))

try:
    import solidcraft as sc
except ImportError:
    # Client non installé : on prend celui du dépôt SolidCraft (variable
    # DIRTWING_SOLIDCRAFT_SRC, sinon le dépôt voisin de dirtWing).
    src = os.environ.get("DIRTWING_SOLIDCRAFT_SRC") or os.path.join(
        os.path.dirname(REPO), "rattle-craft", "solidcraft", "python", "src")
    sys.path.insert(0, src)
    import solidcraft as sc

# Liaisons à ramener à 0 avant d'enregistrer (pose neutre du modèle), dans l'ordre.
# Chaque script qui crée une liaison pilotable l'ajoute ici.
NEUTRAL_JOINTS = []


def is_draft():
    """Vrai si une session d'essai en direct est ouverte (trial.py serve)."""
    from solidcraft._daemon import daemon_running
    return daemon_running()


def open_model():
    """Session sur le modèle DirtWing.
    - Session d'essai ouverte : on travaille dessus (BROUILLON, jamais enregistré).
    - Sinon : SolidCraft sans fenêtre sur model/dirtWing.sc (créé s'il n'existe pas)."""
    if is_draft():
        return sc.session(report=False)
    os.makedirs(MODEL_DIR, exist_ok=True)
    exists = os.path.exists(MODEL)
    return sc.headless(design=MODEL if exists else None, allow_paths=[MODEL_DIR])


def save(d):
    """Enregistre le modèle — sauf en brouillon : seul un script rejoué à froid
    écrit dirtWing.sc, pour qu'aucun essai en direct ne s'y glisse."""
    if is_draft():
        print("BROUILLON : modele non enregistre (trial.py stop, puis relancer le script)")
        return
    to_neutral(d)
    d.call("file.save", path=MODEL)


def to_neutral(d):
    """Ramène les liaisons pilotables à 0 (pose neutre)."""
    if not NEUTRAL_JOINTS:
        return
    present = {j["name"] for j in d.call("joint.list")["joints"]}
    for name in NEUTRAL_JOINTS:
        if name in present:
            d.call("joint.drive", joint=name, value=0)


class Checks:
    """Contrôles chiffrés d'un script : une ligne OK/ECART par valeur, et
    `failures` pour le code de sortie."""

    def __init__(self, tol=1e-6):
        self.tol, self.failures, self.count = tol, [], 0

    def equal(self, name, measured, expected, tol=None):
        """Compare un nombre ou une liste de nombres à sa valeur attendue
        (tolérance relative, absolue sous 1)."""
        t = self.tol if tol is None else tol
        m = list(measured) if isinstance(measured, (list, tuple)) else [measured]
        e = list(expected) if isinstance(expected, (list, tuple)) else [expected]
        ok = len(m) == len(e) and all(
            abs(x - y) <= t * max(1.0, abs(y)) for x, y in zip(m, e))
        self._line(name, ok, m, e)

    def true(self, name, condition, detail=""):
        self._line(name, bool(condition), detail, "")

    def _line(self, name, ok, measured, expected):
        self.count += 1

        def f(v):
            return ("(" + ", ".join("{:.4f}".format(x) for x in v) + ")"
                    if isinstance(v, list) else str(v))
        print("  {:<5} {:<38} {} {}".format(
            "OK" if ok else "ECART", name, f(measured),
            "" if ok or expected == "" else "attendu " + f(expected)))
        if not ok:
            self.failures.append(name)

    def summary(self, script):
        print("{} : {} controles, {} ecart(s)".format(script, self.count, len(self.failures)))
        return 1 if self.failures else 0


# --- paramètres -----------------------------------------------------------

def parameters(d):
    """{nom: ligne} des paramètres utilisateur du modèle."""
    r = d.call("parameters.list", filter="user")
    return {p["name"]: p for p in r["parameters"]}


def values(d):
    """{nom: valeur} des paramètres utilisateur, en mm et en degrés."""
    return {n: p["value"] for n, p in parameters(d).items()}


def set_parameters(d, table):
    """Crée ou met à jour chaque (nom, unité, expression, commentaire).
    Les expressions sont AUTORITAIRES : réappliquées à chaque exécution.
    Retourne (créés, modifiés, erreurs)."""
    existing = parameters(d)
    created, changed, errors = [], [], []
    for name, unit, expr, comment in table:
        try:
            if name in existing:
                old = existing[name]
                if (old.get("expression") != expr or old.get("unit") != unit
                        or (old.get("comment") or "") != comment):
                    d.call("parameters.change", name=name, expression=expr,
                           unit=unit, comment=comment)
                    changed.append("{} : {} -> {}".format(name, old.get("expression"), expr))
            else:
                d.call("parameters.add", name=name, expression=expr,
                       unit=unit, comment=comment)
                created.append(name)
        except sc.SolidCraftError as e:  # un paramètre en échec n'arrête pas les autres
            errors.append("{} : {}".format(name, e))
    to_neutral(d)
    return created, changed, errors


# --- chronologie, corps, composants ---------------------------------------

def features(d, prefix):
    """Noms des fonctions et esquisses de la chronologie commençant par `prefix`."""
    r = d.tool("inspect_design", measure=False, sketches=False,
               timeline="summary", bodies=False, joints=False)
    return [f["name"] for f in r["timeline"] if f["name"].startswith(prefix)]


def delete_features(d, prefix):
    """Purge avant régénération : toutes les fonctions et esquisses dont le nom
    commence par `prefix`, de la plus récente à la plus ancienne (une fonction
    part avant l'esquisse ou le corps dont elle dépend). Retourne leur nombre.
    Règle : un script ne touche qu'à ce qui porte ses propres noms."""
    names = features(d, prefix)
    for name in reversed(names):
        try:
            d.call("timeline.delete", feature=name)
        except sc.SolidCraftError:
            pass  # déjà emportée par la suppression de ce qui en dépendait
    return len(names)


def bodies(d):
    """{nom: {volume_mm3, bbox{min,max}, faces, closed}} des corps du modèle."""
    return {b["name"]: b for b in d.tool("measure", summary=True)["bodies"]}


def bbox(body):
    """Boîte englobante d'un corps mesuré : [xmin, ymin, zmin, xmax, ymax, zmax]."""
    return list(body["bbox"]["min"]) + list(body["bbox"]["max"])


def delete_component(d, name):
    """Supprime un composant avec ses fonctions et ses liaisons. Vrai s'il existait."""
    try:
        d.call("component.delete", component=name)
        return True
    except sc.SolidCraftError:
        return False


def delete_joint(d, name):
    try:
        d.call("joint.delete", joint=name)
        return True
    except sc.SolidCraftError:
        return False


def to_component(d, name, prefix, grounded=False):
    """Range dans un composant `name` toutes les fonctions nommées `prefix…`,
    construites à la racine. La géométrie ne bouge pas et reste paramétrique.
    Le premier composant d'un modèle est fixé d'office par SolidCraft : on dit
    donc toujours `grounded` explicitement."""
    d.call("component.create", name=name, parent="root", activate=False, grounded=grounded)
    names = features(d, prefix)
    for i in range(0, len(names), 1000):             # component.move_features : 1000 fonctions au plus par appel
        d.call("component.move_features", features=names[i:i + 1000], component=name)


def joints(d):
    """Réponse de joint.list, avec `by_name` : {nom: liaison}."""
    r = d.call("joint.list")
    r["by_name"] = {j["name"]: j for j in r["joints"]}
    return r


def screenshot(d, filename, **kw):
    """Capture du modèle (sans fenêtre) écrite dans model/<filename>.
    Les captures ne s'écrivent que dans le dossier autorisé (model/)."""
    kw.setdefault("source", "model")
    kw.setdefault("view", "iso")
    kw.setdefault("width", 1200)
    kw.setdefault("height", 800)
    path = os.path.join(MODEL_DIR, filename)
    d.tool("screenshot", path=path, **kw)
    return path


# --- purges par sous-ensemble ----------------------------------------------
# Un script purge ce qu'il construit ET ce qui s'y accroche en aval (les liaisons ne
# survivent pas à la reconstruction de la pièce qui les porte) : relancer ensuite les
# scripts suivants, dans l'ordre des numéros.

def purge_wheel(d):
    """Retire la monowheel (ce que dw02_wheel construit)."""
    return delete_component(d, "dw-wheel") + delete_features(d, "dw-wheel-")


def purge_swing(d):
    """Retire la structure du bras oscillant (ce que dw03_swingarm construit)."""
    return delete_component(d, "dw-swing") + delete_features(d, "dw-swing-")


RIG_PARTS = ("hs", "sw", "hsm", "a", "am", "b1", "b", "balh1", "balh2", "bal", "c1", "c2", "c", "csm", "el", "er", "palh", "pal", "m1", "m",
             "hl", "hr", "hlm", "hrm", "ql", "qr", "prh1", "prh2", "pr", "pnw", "pc1", "pgl", "pgr", "pngh", "png",
             "bs", "cs", "cb", "ps")       # les quatre derniers : anciens noms, gardés pour la purge


def purge_rig(d):
    """Retire le gréement sous le pont (ce que dw11c_rigging construit) : pièces fixes, pièces mobiles et leurs liaisons."""
    n = sum(1 for x in RIG_PARTS if delete_component(d, "dw-rig-" + x))
    return n + (1 if delete_component(d, "dw-rig") else 0) + delete_features(d, "dw-rig-")


def purge_pod(d):
    """Retire le pod théorique (ce que dw04_pod construit) et ce qui s'y accroche en aval : la butée de détente
    (dw11b_droop_stop) puis le châssis en échelle (dw04b_frame), dont les fonctions retaillent la planche."""
    n = purge_rig(d) + (1 if delete_joint(d, "dw-j-droop-arm") else 0) + (1 if delete_component(d, "dw-droop-arm") else 0) + (1 if delete_component(d, "dw-droop") else 0)
    n += delete_features(d, "dw-droop-") + delete_features(d, "dw-droopcut-")
    n += (1 if delete_component(d, "dw-frame") else 0) + delete_features(d, "dw-frame-") + delete_features(d, "dw-framecut-")
    return n + delete_component(d, "dw-pod") + delete_component(d, "dw-skin") + delete_features(d, "dw-pod-") + delete_features(d, "dw-skin-")


def purge_wings(d):
    """Retire les bras d'aile théoriques (ce que dw05_wings construit)."""
    return sum(delete_component(d, n) for n in ("dw-wing", "dw-wing-l", "dw-wing-r")) + delete_features(d, "dw-wing-")


def purge_mast(d):
    """Retire le pied de mât théorique (ce que dw06_mast construit)."""
    return delete_component(d, "dw-mast") + delete_features(d, "dw-mast-")


def occurrence(d, name):
    """Propriétés d'une occurrence (boîte monde, centre de masse)."""
    return d.call("occurrence.properties", occurrence=name + ":1")


def center(d, name):
    """Centre de masse (monde) d'une occurrence : repère de position d'une pièce mobile."""
    return occurrence(d, name)["total"]["center_of_mass"]


def world_bbox(d, name):
    """Boîte monde d'une occurrence : [xmin, ymin, zmin, xmax, ymax, zmax]."""
    lo, hi = [1e30] * 3, [-1e30] * 3
    for b in occurrence(d, name)["bodies"]:
        lo = [min(a, q) for a, q in zip(lo, b["bbox"]["min"])]
        hi = [max(a, q) for a, q in zip(hi, b["bbox"]["max"])]
    return lo + hi
