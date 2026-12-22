# DirtWing / SolidCraft — essais de commandes EN DIRECT, avant d'écrire un script.
# Voir .claude/skills/dirtwing-cao-solidcraft/SKILL.md.
#
#   py -3.13 cad/solidcraft/trial.py serve        ouvre le brouillon (bloquant : en tâche de fond)
#   py -3.13 cad/solidcraft/trial.py status
#   py -3.13 cad/solidcraft/trial.py stop         jette le brouillon
#   py -3.13 cad/solidcraft/trial.py doc  joint.as_built          doc + schémas d'une commande
#   py -3.13 cad/solidcraft/trial.py cmd  joint.list '{"summary": true}'
#   py -3.13 cad/solidcraft/trial.py tool measure '{"summary": true}'
#
# Le brouillon part du modèle enregistré (s'il existe) et n'y est jamais réécrit.

import json
import os
import sys

import dw_common as dw


def main(argv):
    if not argv:
        print("usage : trial.py serve|status|stop | doc|cmd|tool <nom> ['{json}']")
        return 2
    op, reste = argv[0], argv[1:]

    if op in ("serve", "status", "stop"):
        from solidcraft.__main__ import main as session
        args = [op]
        if op == "serve":
            os.makedirs(os.path.dirname(dw.MODEL), exist_ok=True)
            if os.path.exists(dw.MODEL):
                args += ["--in", dw.MODEL]
            args += ["--allow-path", os.path.dirname(dw.MODEL)]
        return session(args)

    if op not in ("doc", "cmd", "tool") or not reste:
        print("usage : trial.py doc|cmd|tool <nom> ['{json}']")
        return 2
    if not dw.is_draft():
        print("Aucun brouillon ouvert : lancer d'abord `trial.py serve` en tache de fond.")
        return 2

    nom = reste[0]
    params = json.loads(reste[1]) if len(reste) > 1 else {}
    with dw.open_model() as d:
        try:
            if op == "doc":
                # Forme compacte : les schémas complets font des dizaines de Ko.
                s = d.describe(nom)
                e = s.get("input", {})
                lignes = [nom + " — " + " ".join((e.get("description") or "").split())]
                for k, v in (e.get("properties") or {}).items():
                    oblig = "*" if k in (e.get("required") or []) else " "
                    lignes.append(" {}{} : {}".format(
                        oblig, k, " ".join((v.get("description") or "").split())[:400]))
                r = "\n".join(lignes)
            elif op == "cmd":
                r = d.call(nom, **params)
            else:
                r = d.tool(nom, **params)
        except dw.sc.SolidCraftError as e:
            print("REFUS : {}".format(e))
            return 1
        print(json.dumps(r, indent=1, ensure_ascii=False) if not isinstance(r, str) else r)
        for n in d.notes:
            print("note : {}".format(n))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
