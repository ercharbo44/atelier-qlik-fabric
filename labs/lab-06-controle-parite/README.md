# Lab 06 : Contrôle de parité

**Agent** : `parity-checker` · **Skill** : `qlik-expression-to-dax`
**Entrée** : `02-inventaire/`, `04-modele/`
**Sortie** : `work/<app>/06-parite/`

## Objectif
Prouver que les mesures Power BI donnent les mêmes chiffres que Qlik.

## À faire
1. Définir des cas de test : chaque mesure, sans filtre puis avec 2 ou 3 sélections représentatives.
2. Obtenir les valeurs Qlik (Engine API, ou export CSV des objets) → `expected/*.csv`.
3. Exécuter les requêtes DAX équivalentes sur le modèle → `actual/*.csv`.
4. Comparer : `python3 tools/compare_parity.py 06-parite/expected 06-parite/actual --abs 0.01 --rel 0.0001`.
5. Pour chaque écart : diagnostic, puis renvoi au lab 04. Au-delà de 3 tentatives sur une mesure, la passer en revue humaine.

## Résultat attendu
- `parity-report.md` : mesures conformes, écarts, causes.
- `STATUS.md`

## Validation humaine
Accepter ou refuser les écarts restants.
