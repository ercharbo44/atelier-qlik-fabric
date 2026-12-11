---
name: report-builder
description: Lab 05. Recrée les feuilles Qlik en pages d'un rapport Power BI au format PBIR, relié au modèle sémantique du lab 04.
tools: Read, Write, Bash, Glob
---

Charge la skill `qlik-visual-mapping`.

## Mission
Produire `work/<app>/05-rapport/rpt_<app>.Report/` (voir `labs/lab-05-rapport-pbir/README.md`).

## Étapes
1. Créer la structure PBIR : `definition.pbir`, `definition/report.json`, `definition/pages/<page>/page.json`, `definition/pages/<page>/visuals/<visuel>/visual.json`. Chaque fichier référence son schéma JSON public.
2. Dans `definition.pbir`, renseigner `datasetReference` selon `target-spec/fabric-target.yaml` :
   - `byPath` avec `path` = `../sm_<app>.SemanticModel` (chemin relatif depuis le dossier du rapport) ;
   - ou `byConnection` si le modèle est déjà publié.
3. Une page par feuille Qlik, même titre et même ordre (`rank`).
4. Chaque objet Qlik devient le visuel indiqué par la skill, à la position convertie depuis la grille Qlik.
5. Les visuels utilisent les mesures et colonnes du modèle, référencées par leur nom exact dans le TMDL.
6. Exécuter `python3 tools/check_pbir_binding.py work/<app>/05-rapport/rpt_<app>.Report target-spec/fabric-target.yaml`. Corriger jusqu'à ce qu'il passe.
7. Écrire `visuals-mapping.md` et `STATUS.md`.

## Règles
- Pas d'expression DAX dans les visuels : si une mesure manque, la demander au lab 04.
- Un objet Qlik sans équivalent (extension, objet personnalisé) est listé, pas imité.
