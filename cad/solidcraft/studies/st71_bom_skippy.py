# DirtWing — st71 : BOM du siège, du pied de mât, des nageoires et des cale-pieds (Skippy), tirée du modèle.
# Règles : livrables/nomenclature/REGLES_NOMENCLATURE.md. Usage : py -3.13 st71_bom_skippy.py [siege-selle-11.sc]
# Chaque volume du modèle est affecté à une ligne ou exclu avec un motif ; sinon le script échoue.
import collections
import csv
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import dw_common as dw            # noqa: E402
import st31_maquette as M         # noqa: E402

OUT = os.path.join(HERE, "..", "..", "..", "livrables", "nomenclature")
RHO = {"alu 7075": 2.80, "acier": 7.85, "inox": 7.85, "verre/epoxy": 1.95, "carbone/epoxy": 1.55, "PA imprime": 1.05, "POM": 1.41, "PE-UHMW": .95, "PU": 1.20,
       "Dyneema": .97, "EVA": .15, "roulement": 5.5, "neoprene": .25, "velcro": 1.0, "sangle PA": 1.0}
# motifs de volumes hors de cette BOM
SKIP = ((r"^pi-", "pilote"), (r"^sa-aile-", "aile exclue de la masse"), (r"^sa-(roue|pont-dalle|pont-palier|pivot-bras)", "piece de Gaspard, repere"),
        (r"(repere|-point|doigt|sa-prog-moyeu|cablep)", "repere de calcul ou d'animation"), (r"^sa-(noix-verrou)", "repere"))
# (code, designation, motif, matiere, voie, facteur de masse, etat, remarque)
R = (
    ("DW-500-M01", "Socle du fut", r"^sa-pied-socle", "alu 7075", "CNC", 1, "ok", ""),
    ("DW-500-M02", "Fut et moyeu", r"^sa-pied-(fut|moyeu)", "alu 7075", "CNC", 1, "ok", "monobloc a confirmer"),
    ("DW-500-M03", "Assiette et berceaux du cone", r"^sa-pied-(assiette|berceau)", "alu 7075", "CNC", 1, "ok", "chemin des galets : durete a verifier"),
    ("DW-500-S01", "Goujon d'arret et tete", r"^sa-pied-goujon", "acier", "achat", 1, "a_preciser", "goupille du commerce a choisir"),
    ("DW-500-M04", "Tourelle : tube, platine, croix, bras de galets", r"^sa-tourelle-(tube|platine|croix|bras|joue)", "alu 7075", "CNC", 1, "ok", ""),
    ("DW-500-S02", "Galet de cone", r"^sa-tourelle-galet", "roulement", "achat", 1, "a_preciser", "galet a aiguilles a choisir"),
    ("DW-500-S03", "Tourillon de galet", r"^sa-tourelle-tourillon", "acier", "achat", 1, "ok", ""),
    ("DW-510-M01", "Flasque du puits", r"^sa-puits-flasque", "alu 7075", "CNC", 1, "ok", ""),
    ("DW-510-M02", "Traverse du puits", r"^sa-puits-traverse", "alu 7075", "CNC", 1, "ok", ""),
    ("DW-510-M03", "Chemin trempe", r"^sa-puits-chemin", "acier", "CNC", 1, "ok", "trempe apres usinage"),
    ("DW-510-P01", "Tampon de fin de course", r"^sa-puits-tampon", "PU", "3D ou moulage", 1, "ok", ""),
    ("DW-510-P02", "Levre anti-sable", r"^sa-puits-(levre|soufflet)", "PU", "achat plaque", 1, "ok", ""),
    ("DW-510-S01", "Vis M6 tete cylindrique, traverses", r"^sa-puits-(vis|tete)", "inox", "achat", 1, "ok", ""),
    ("DW-510-M04", "Noix : came et moyeu", r"^sa-noix-(came|moyeu)", "alu 7075", "CNC", 1, "ok", ""),
    ("DW-600-C01", "Plaque de femur", r"^sa-femur-plaque", "verre/epoxy", "presse", 1, "ok", "1 046 mm de long : voir largeur de presse"),
    ("DW-600-C02", "Langue de femur", r"^sa-femur-langue", "verre/epoxy", "presse", 1, "ok", ""),
    ("DW-600-M10", "Bras aminci", r"^sa-femur-bras", "alu 7075", "CNC", 1, "a_preciser", "matiere a confirmer"),
    ("DW-600-M01", "Entretoise de femur", r"^sa-femur-entretoise", "alu 7075", "tube debite", .40, "a_preciser", "dessinee pleine, tube a retenir"),
    ("DW-600-P01", "Bourrelet de bord", r"^sa-(femur|meta)-bourrelet", "EVA", "decoupe", 1, "ok", ""),
    ("DW-600-M02", "Attache et rotule du harnais", r"^sa-femur-(attache$|bille)", "acier", "achat", 1, "a_preciser", "rotule du commerce a choisir"),
    ("DW-600-M03", "Axe de la selle", r"^sa-femur-axe-barre", "acier", "CNC", 1, "ok", ""),
    ("DW-600-C04", "Plaque de metatarse", r"^sa-meta-plaque", "verre/epoxy", "presse", 1, "ok", ""),
    ("DW-600-M04", "Bras de galets du metatarse", r"^sa-meta-galet-bras", "alu 7075", "CNC", 1, "ok", ""),
    ("DW-600-S01", "Axe de galets", r"^sa-meta-galet-axe", "acier", "achat stub", 1, "ok", "dia 16, long 164"),
    ("DW-600-S02", "Galet et son roulement", r"^sa-meta-galet-(av|ar)-", "roulement", "achat", 1, "ok", ""),
    ("DW-600-S03", "Bagues, entretoises, rondelles, circlips de galets", r"^sa-meta-galet-(bague|entretoise|rondelle|clip|arret)", "acier", "achat", 1, "ok", ""),
    ("DW-600-M05", "Joue de metatarse", r"^sa-meta-joue", "acier", "CNC", 1, "ok", ""),
    ("DW-600-M06", "Oeil de tibia haut", r"^sa-haut-oeil", "alu 7075", "CNC", 1, "ok", ""),
    ("DW-600-M07", "Oeil de tibia bas", r"^sa-bas-oeil", "alu 7075", "CNC", 1, "ok", ""),
    ("DW-600-M08", "Traverse de tibia", r"^sa-bas-traverse", "alu 7075", "CNC", 1, "ok", ""),
    ("DW-600-P02", "Palier lisse de genou et cheville", r"^sa-(haut|bas)-bague", "POM", "achat", 1, "a_preciser", "bague du commerce a choisir"),
    ("DW-600-S04", "Roulement 20 x 32", r"^sa-bas-roulement", "roulement", "achat", 1, "a_preciser", "reference a choisir"),
    ("DW-600-S05", "Axe de genou dia 20", r"^sa-pivot-genou", "acier", "CNC", 1, "ok", "tube possible, a calculer"),
    ("DW-600-S06", "Axe de cheville dia 25", r"^sa-pivot-cheville", "acier", "CNC", 1, "ok", "tube possible, a calculer"),
    ("DW-600-M09", "Butee haute : ergot et oreille", r"^sa-(haut-butee|meta-butee-oreille)", "acier", "CNC", 1, "ok", ""),
    ("DW-600-S07", "Axe de butee", r"^sa-(femur|meta)-butee-axe", "acier", "achat", 1, "ok", ""),
    ("DW-600-P03", "Tampon de butee", r"^sa-(femur|meta)-butee-gomme", "PU", "achat", 1, "ok", ""),
    ("DW-600-S08", "Point d'attache de sangle", r"^sa-(femur|haut|bas|meta)-attache-", "acier", "achat", 1, "ok", ""),
    ("DW-600-K01", "Sangle de securite", r"^sa-sangle", "Dyneema", "confection", 1, "ok", "6 mm genou, 4 mm cheville"),
    ("DW-610-C01", "Lame ressort", r"^sa-lame\d+-ressort", "verre/epoxy", "presse", 1, "ok", "modele en 12 segments : 2 lames"),
    ("DW-610-M01", "Chape de lame : joues et semelle", r"^sa-lame\d+-(joue|semelle)", "alu 7075", "CNC", 1, "ok", ""),
    ("DW-610-S01", "Roulement de lame", r"^sa-lame\d+-roulement", "roulement", "achat", 1, "a_preciser", "reference a choisir"),
    ("DW-620-M01", "Came a deux gorges", r"^sa-came[hb]-roue", "alu 7075", "CNC", 1, "ok", ""),
    ("DW-620-S01", "Roulement de came et poulie", r"^sa-(came[hb]|poul[fi]|rea)-roulement|^sa-femur-roulement", "roulement", "achat", 1, "a_preciser", "references a choisir"),
    ("DW-620-M02", "Poulie", r"^sa-(poul[fi]|rea)-roue", "alu 7075", "CNC", 1, "ok", ""),
    ("DW-620-S02", "Axe de poulie", r"^sa-(femur|meta)-axe-poulie|^sa-mobile-(axe|pied|flasque)", "acier", "CNC", 1, "ok", ""),
    ("DW-620-S03", "Ancre de cable", r"ancre", "acier", "achat", 1, "a_preciser", "terminaison a choisir"),
    ("DW-620-K01", "Cable Dyneema de la patte", r"cable", "Dyneema", "confection", 1, "a_preciser", "longueur reelle a developper"),
    ("DW-700-C01", "Coque de selle, caisson de 3 mm", r"^sa-barre-coque", "carbone/epoxy", "moule et presse", .42, "ok", "dessinee pleine ; creux moule sur 16 mm"),
    ("DW-700-X01", "Ame mousse de la selle", r"^$", "EVA", "decoupe", 1, "manque", "a dessiner"),
    ("DW-700-C02", "Chape et traverse de selle", r"^sa-barre-(chape|traverse)", "carbone/epoxy", "presse", 1, "a_preciser", "oeil dia 16 : bague metal a ajouter"),
    ("DW-700-P01", "Mousse de selle et housse", r"^sa-barre-mousse", "EVA", "decoupe", 1, "ok", "housse a ajouter"),
    ("DW-800-C01", "Nageoire", r"^sa-pont-nageoire-[gd]$", "verre/epoxy", "presse", None, "a_preciser", "dessinee pleine : ame et peaux a definir"),
    ("DW-800-P01", "Jonc souple d'arete", r"^sa-pont-nageoire-bord", "PU", "achat profile", 1, "ok", ""),
    ("DW-800-P02", "Semelle de nageoire", r"^sa-pont-nageoire-semelle", "PE-UHMW", "decoupe", 1, "ok", ""),
    ("DW-800-S01", "Vis M6 de nageoire", r"^sa-pont-nageoire-vis", "inox", "achat", 1, "ok", "56 mm"),
    ("DW-800-S02", "Insert M6", r"^sa-pont-nageoire-insert", "inox", "achat", 1, "ok", "10 x 15"),
    ("DW-810-C01", "Coque du plateau", r"^sa-cale-plateau-[gd]-coque", "verre/epoxy", "presse", 1, "ok", ""),
    ("DW-810-P01", "Tapis du plateau", r"^sa-cale-plateau-[gd]-tapis", "EVA", "decoupe", 1, "ok", ""),
    ("DW-810-C02", "Joncs de verre noirs du palonnier", r"^sa-cale-palonnier-[gd]-jonc", "verre/epoxy", "debit", 1, "ok", "dia 10, 12 et 8"),
    ("DW-810-P02", "Connecteur de palonnier", r"^sa-cale-palonnier-[gd]-connecteur", "PA imprime", "3D", .65, "ok", "jonc deduit"),
    ("DW-810-M01", "Demi-coquille de platine haute", r"^sa-cale-palonnier-[gd]-platine-demi", "alu 7075", "CNC", 1, "ok", ""),
    ("DW-810-M02", "Platine du pied", r"^sa-cale-palonnier-[gd]-platine-pied", "alu 7075", "CNC", 1, "ok", ""),
    ("DW-810-S01", "Vis M8 de reglage, ecrous, rondelle bombee", r"^sa-cale-reglage", "inox", "achat", 1, "ok", ""),
    ("DW-810-S02", "Vis M4 de platine", r"^sa-cale-vis-platine", "inox", "achat", 1, "ok", "ecrou freine a ajouter"),
    ("DW-810-S03", "Vis M5 de sangle", r"^sa-cale-vis-s", "inox", "achat", 1, "ok", ""),
    ("DW-810-M03", "Equerre et passant de sangle", r"^sa-cale-(patte|passant)", "alu 7075", "CNC", 1, "ok", ""),
    ("DW-810-K01", "Sangle, neoprene et velcro", r"^sa-cale-sangle", "neoprene", "confection", 1.6, "ok", "facteur : sangle tissee et velcro plus denses"),
)
# necessaire et absent du modele : (code, designation, quantite ou "", remarque)
MISSING = (
    ("DW-500-S04", "Vis du socle sur la planche et inserts", "", "interface avec Gaspard : nombre et entraxe a figer"),
    ("DW-500-S05", "Bagues de guidage du tube de tourelle dans le fut", 2, "1 mm de jeu dessine, aucun palier"),
    ("DW-500-S06", "Vis ou soudure tourelle / puits / croix", "", "assemblage non defini"),
    ("DW-500-S07", "Joint ou soufflet du cone", 1, "sable"),
    ("DW-510-S02", "Vis de fixation des quatre chemins trempes", 8, "chemins rapportes sans fixation dessinee"),
    ("DW-600-S09", "Vis des entretoises de femur, deux par entretoise", 16, "aucune vis dessinee"),
    ("DW-600-S10", "Vis langue, bras et joues sur les plaques", "", "assemblage non defini"),
    ("DW-600-S11", "Arrets des axes de genou et de cheville", 4, "circlip ou vis en bout"),
    ("DW-600-S12", "Vis de l'ergot et de l'oreille de butee", 8, ""),
    ("DW-600-S13", "Vis de liaison bras de galets / metatarse", "", "assemblage non defini"),
    ("DW-610-S02", "Vis de serrage des lames dans leurs semelles", 8, "lame non percee : serrage a etudier"),
    ("DW-610-S03", "Axes et arrets des chapes de lame", 4, ""),
    ("DW-620-S04", "Axes, entretoises et circlips des poulies", "", "a compter poulie par poulie"),
    ("DW-620-S05", "Tendeur ou reglage de longueur du cable", 1, "aucun reglage dessine"),
    ("DW-620-P01", "Guides contre le saut de gorge", 5, "un par poulie ou came"),
    ("DW-700-S01", "Palier et arrets de l'axe de selle", 2, "chape composite sur axe acier dia 16"),
    ("DW-700-P02", "Housse de selle et fixations", 1, ""),
    ("DW-810-S04", "Ecrous freines M4 des platines et ecrous de sangle", "", ""),
    ("DW-810-S05", "Vis de la languette sur la tourelle", 4, "languette en contact, aucune fixation dessinee"),
    ("DW-900-X01", "Colle structurale epoxy", "", "palonnier, inserts"),
    ("DW-900-X02", "Moules et contre-moules", "", "plaques, lames, nageoires, plateaux, selle"),
    ("DW-900-X03", "Graisse anti-grippage et freinfilet", "", ""),
)
COLS = "code;designation;quantite;matiere;fabrication;masse_unitaire_g;masse_totale_g;origine_masse;corps_cad;etat;remarque;prix_bas_eur;prix_haut_eur;source_prix;lot".split(";")
COUNT = {"DW-500-M02": 1, "DW-500-M03": 1, "DW-500-S01": 1, "DW-500-M04": 1, "DW-510-P02": 4, "DW-510-S01": 8, "DW-510-M04": 1, "DW-600-M02": 1, "DW-600-S03": 4, "DW-610-C01": 2, "DW-610-M01": 4, "DW-620-K01": 1, "DW-620-S02": 3,
         "DW-700-C02": 1, "DW-700-P01": 1, "DW-600-M09": 2, "DW-810-S01": 6, "DW-810-S03": 16, "DW-810-M03": 4, "DW-810-K01": 2}      # plusieurs volumes pour une piece
SKIN = 3.0      # nageoire : peau de verre par face (mm) [H]


def main(args):
    src = args[0] if args else "siege-selle-11.sc"
    with dw.sc.headless(design=None, allow_paths=[M.k.OUT_DIR]) as d:
        d.call("doc.open", path=os.path.join(M.k.OUT_DIR, src).replace("\\", "/"))
        b = dw.bodies(d)
    left, skip, got = [], collections.Counter(), collections.defaultdict(list)
    for n, v in b.items():
        why = next((w for p, w in SKIP if re.search(p, n)), None)
        row = None if why else next((r[0] for r in R if re.search(r[2], n)), None)
        if why:
            skip[why] += 1
        elif row:
            got[row].append((n, v["volume_mm3"] / 1000))
        else:
            left.append(n)
    rows, tot = [], collections.Counter()
    for code, des, _, mat, how, k, state, note in R:
        w = got.get(code, [])
        if not w and state != "manque":
            print("   sans volume dans", src, ":", code, des)
            continue
        cm3, q = sum(x[1] for x in w), COUNT.get(code, len(w)) or 1
        if k is None:                                                     # nageoire : deux peaux sur la surface projetee, ame mousse 0.08
            area = sum(b[n]["volume_mm3"] / 1000 for n, _ in w)           # cm3
            thick = 17.0                                                  # epaisseur moyenne (mm) = volume / surface projetee [H]
            part = min(1.0, 2 * SKIN / thick)
            g = area * (part * 1.95 + (1 - part) * .08)
        else:
            g = cm3 * RHO[mat] * k
        org = "modele" if k == 1 else "corrige"
        rows.append([code, des, q, mat, how, round(g / q, 1), round(g, 1), org if w else "", w[0][0] + (" +{}".format(len(w) - 1) if len(w) > 1 else "") if w else "", state, note, "", "", "", ""])
        tot[state] += g
        tot[code[:6]] += g
        tot[mat] += g
    for code, des, q, note in MISSING:
        rows.append([code, des, q, "", "achat", "", "", "", "", "manque", note, "", "", "", ""])
    rows.sort(key=lambda r: r[0])
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "BOM_skippy.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(COLS)
        w.writerows(rows)
    total = tot["ok"] + tot["a_preciser"]
    print("{} volumes : {} affectes, exclus {}".format(len(b), sum(map(len, got.values())), dict(skip)))
    print("masse {:.2f} kg : ok {:.2f}, a preciser {:.2f} ; avec 10 % : {:.2f}".format(total / 1000, tot["ok"] / 1000, tot["a_preciser"] / 1000, total * 1.1 / 1000))
    print("ensembles :", {k: round(v / 1000, 2) for k, v in tot.items() if k.startswith("DW-")})
    print("matieres :", {k: round(v / 1000, 2) for k, v in tot.items() if k in RHO})
    print("plus lourds :", [(r[1], r[2], r[6]) for r in sorted((r for r in rows if r[6] != ""), key=lambda r: -float(r[6]))[:14]])
    print("lignes {} dont manquantes {}, a preciser {}".format(len(rows), sum(r[9] == "manque" for r in rows), sum(r[9] == "a_preciser" for r in rows)))
    print("  OK    " if not left else "  ECART ", "volumes non affectes :", left)
    return len(left)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
