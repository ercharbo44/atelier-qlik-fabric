#!/usr/bin/env python3
"""Compare les valeurs attendues (Qlik) et obtenues (Power BI) cas par cas.

    python3 tools/compare_parity.py <dossier expected> <dossier actual> [--abs 0.01] [--rel 0.0001]

Chaque cas est un fichier CSV de même nom dans les deux dossiers.
Les colonnes non numériques servent de clé de ligne ; les colonnes numériques
sont comparées avec la tolérance (écart OK si <= abs OU <= rel * |attendu|).
Écrit un résumé sur la sortie standard ; code retour 1 s'il reste un écart.
"""
import argparse
import csv
import os
import sys


def num(v):
    if v is None:
        return None
    v = v.strip().replace(" ", "").replace(" ", "")
    if v == "":
        return None
    try:
        return float(v)
    except ValueError:
        try:
            return float(v.replace(",", "."))
        except ValueError:
            return "TEXT"


def load(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        return [], [], {}
    cols = list(rows[0].keys())
    numeric = [c for c in cols if all(num(r[c]) != "TEXT" for r in rows)]
    keys = [c for c in cols if c not in numeric]
    table = {tuple(r[k].strip() for k in keys): r for r in rows}
    return keys, numeric, table


def compare(exp_path, act_path, abs_tol, rel_tol):
    k1, n1, e = load(exp_path)
    _, _, a = load(act_path)
    issues = []
    for key, row in e.items():
        if key not in a:
            issues.append(f"ligne absente côté Power BI : {key}")
            continue
        for c in n1:
            x, y = num(row[c]), num(a[key].get(c))
            if x is None and y is None:
                continue
            if x is None or y is None or y == "TEXT":
                issues.append(f"{key} {c} : attendu {row[c]!r}, obtenu {a[key].get(c)!r}")
                continue
            if abs(x - y) > abs_tol and abs(x - y) > rel_tol * abs(x):
                issues.append(f"{key} {c} : attendu {x}, obtenu {y}, écart {y - x:+.6g}")
    for key in a:
        if key not in e:
            issues.append(f"ligne en trop côté Power BI : {key}")
    return issues


def main():
    p = argparse.ArgumentParser()
    p.add_argument("expected")
    p.add_argument("actual")
    p.add_argument("--abs", type=float, default=0.01)
    p.add_argument("--rel", type=float, default=0.0001)
    args = p.parse_args()
    cases = sorted(f for f in os.listdir(args.expected) if f.endswith(".csv"))
    failed = 0
    for case in cases:
        act = os.path.join(args.actual, case)
        if not os.path.exists(act):
            print(f"[NON TESTE] {case} : pas de fichier côté Power BI")
            failed += 1
            continue
        issues = compare(os.path.join(args.expected, case), act, args.abs, args.rel)
        if issues:
            failed += 1
            print(f"[ECART] {case}")
            for i in issues:
                print("   -", i)
        else:
            print(f"[OK] {case}")
    print(f"\n{len(cases) - failed}/{len(cases)} cas conformes")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
