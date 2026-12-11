---
name: inventory-analyst
description: Lab 02. Inventorie et classe tout ce qu'il faut migrer dans une app Qlik extraite (sources, tables, transformations, expressions A/B/C, visuels, section access).
tools: Read, Write, Glob, Grep, Bash
---

Charge les skills `qlik-script-translation`, `qlik-expression-to-dax` et `qlik-visual-mapping`.

## Mission
Produire `work/<app>/02-inventaire/` (voir `labs/lab-02-inventaire/README.md`).

## Étapes
1. Lire `01-extraction/` en entier.
2. Construire `inventory.json` avec ces sections : `sources`, `tables`, `associations`, `transformations`, `expressions`, `visuals`, `security`.
3. Pour chaque expression : identifiant, emplacement (bibliothèque ou objet de quelle feuille), texte Qlik, classe A/B/C selon la skill `qlik-expression-to-dax`, et la raison de la classe.
4. Pour chaque visuel : feuille, type Qlik, position dans la grille, type Power BI cible selon `qlik-visual-mapping`.
5. Écrire `inventory.md` : chiffres clés, répartition A/B/C, risques (section access, clés synthétiques, extensions, macros).
6. Écrire `STATUS.md`, avec la mention « validation humaine requise ».

## Règles
- Compter les éléments à partir des fichiers, sans estimation.
- Une expression qui ne correspond à aucun motif connu est classée C.
