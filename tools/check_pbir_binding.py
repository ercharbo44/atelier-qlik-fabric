#!/usr/bin/env python3
"""Vérifie que le rapport PBIR pointe vers le bon modèle sémantique.

    python3 tools/check_pbir_binding.py <dossier .Report> [target-spec/fabric-target.yaml]

Contrôles :
1. definition.pbir existe et contient datasetReference.
2. byPath : le chemin relatif mène à un dossier <nom>.SemanticModel existant,
   contenant definition.pbism, et ce nom correspond à la spec (sm_<app>).
   Le rapport du lab 05 peut aussi référencer le modèle du lab 04 de la même app.
3. byConnection : une chaîne ou un identifiant de modèle est présent.
4. Le rapport est au format PBIR (dossier definition/ présent).
Code retour 0 si tout est conforme, 1 sinon.
"""
import json
import os
import re
import sys


def app_slug_from_report(report_dir):
    name = os.path.basename(os.path.normpath(report_dir))
    m = re.match(r"rpt_(.+)\.Report$", name)
    return m.group(1) if m else None


def spec_values(spec_path):
    """Lecture minimale du YAML (évite une dépendance) : dataset_reference et dataset_path."""
    vals = {}
    if not spec_path or not os.path.exists(spec_path):
        return vals
    for line in open(spec_path, encoding="utf-8"):
        m = re.match(r"\s*(dataset_reference|dataset_path):\s*\"?([^\"#\n]+?)\"?\s*(#.*)?$", line)
        if m:
            vals[m.group(1)] = m.group(2).strip()
    return vals


def main(report_dir, spec_path=None):
    errors, notes = [], []
    pbir = os.path.join(report_dir, "definition.pbir")
    if not os.path.exists(pbir):
        print(f"ECHEC : {pbir} introuvable")
        return 1
    try:
        d = json.load(open(pbir, encoding="utf-8"))
    except json.JSONDecodeError as e:
        print(f"ECHEC : definition.pbir n'est pas du JSON valide ({e})")
        return 1

    if not os.path.isdir(os.path.join(report_dir, "definition")):
        errors.append("dossier definition/ absent : le rapport n'est pas au format PBIR")

    ref = d.get("datasetReference")
    spec = spec_values(spec_path)
    slug = app_slug_from_report(report_dir)
    if not ref:
        errors.append("datasetReference absent de definition.pbir")
    elif "byPath" in ref:
        rel = (ref["byPath"] or {}).get("path")
        if not rel:
            errors.append("byPath sans 'path'")
        else:
            target = os.path.normpath(os.path.join(report_dir, rel))
            notes.append(f"byPath -> {rel} (résolu : {target})")
            if not target.endswith(".SemanticModel"):
                errors.append(f"le chemin ne désigne pas un dossier .SemanticModel : {rel}")
            if not os.path.isdir(target):
                errors.append(f"dossier du modèle introuvable : {target}")
            elif not os.path.exists(os.path.join(target, "definition.pbism")):
                errors.append(f"definition.pbism absent dans {target}")
            expected = spec.get("dataset_path")
            if expected and slug:
                expected = expected.replace("{app_slug}", slug)
                allowed = {os.path.normpath(expected)}
                default_path = os.path.join("..", f"sm_{slug}.SemanticModel")
                lab_dir = os.path.basename(os.path.dirname(os.path.abspath(report_dir)))
                if lab_dir == "05-rapport" and os.path.normpath(expected) == default_path:
                    allowed.add(os.path.join("..", "..", "04-modele", f"sm_{slug}.SemanticModel"))
                if os.path.normpath(rel) not in allowed:
                    errors.append(f"chemin attendu par la spec : {expected}, trouvé : {rel}")
        if spec.get("dataset_reference") == "byConnection":
            errors.append("la spec demande byConnection, le rapport utilise byPath")
    elif "byConnection" in ref:
        conn = ref["byConnection"] or {}
        notes.append(f"byConnection -> {json.dumps(conn, ensure_ascii=False)}")
        if not any(conn.get(k) for k in ("connectionString", "pbiModelDatabaseName", "semanticModelId")):
            errors.append("byConnection sans chaîne de connexion ni identifiant de modèle")
        if spec.get("dataset_reference") == "byPath":
            errors.append("la spec demande byPath, le rapport utilise byConnection")
    else:
        errors.append("datasetReference sans byPath ni byConnection")

    for n in notes:
        print("INFO :", n)
    for e in errors:
        print("ECHEC :", e)
    print("OK : le rapport pointe vers le bon modèle sémantique" if not errors else f"{len(errors)} problème(s)")
    return 0 if not errors else 1


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    sys.exit(main(*sys.argv[1:]))
