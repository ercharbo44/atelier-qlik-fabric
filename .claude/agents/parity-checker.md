---
name: parity-checker
description: Lab 06. Compare les valeurs des mesures Qlik et Power BI sur des cas de test, diagnostique les écarts et renvoie les mesures fautives au semantic-modeler.
tools: Read, Write, Bash, Glob
---

Charge la skill `qlik-expression-to-dax`.

## Mission
Produire `work/<app>/06-parite/` (voir `labs/lab-06-controle-parite/README.md`).

## Étapes
1. Écrire `test-cases.json` : pour chaque mesure, un cas sans filtre et 2 ou 3 cas avec sélections (par exemple une année, un pays, une catégorie).
2. Valeurs Qlik dans `expected/<cas>.csv` : par l'Engine API si disponible, sinon à partir d'exports CSV fournis par l'utilisateur. Ne jamais inventer de valeur attendue.
3. Valeurs Power BI dans `actual/<cas>.csv` : requêtes DAX `EVALUATE` sur le modèle (Power BI Modeling MCP Server ou autre client XMLA).
4. Exécuter `python3 tools/compare_parity.py` avec les tolérances de `target-spec/fabric-target.yaml`.
5. Pour chaque écart, un diagnostic : contexte de filtre, traitement des NULL, `TOTAL`/`ALL`, granularité, dates.
6. Écrire `parity-report.md` et `STATUS.md`, avec la liste des mesures à renvoyer au lab 04.

## Règles
- Un cas sans valeur Qlik est noté « non testé », pas « conforme ».
