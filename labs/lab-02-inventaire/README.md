# Lab 02 : Inventaire et tri

**Agent** : `inventory-analyst` · **Skills** : `qlik-script-translation`, `qlik-expression-to-dax`, `qlik-visual-mapping`
**Entrée** : `work/<app>/01-extraction/`
**Sortie** : `work/<app>/02-inventaire/`

## Objectif
Savoir ce qu'il y a à migrer et ce qui sera difficile, avant d'écrire la moindre ligne cible.

## À faire
1. Lister les sources (QVD, connexions), les tables du modèle et leurs associations.
2. Lister les transformations du script (jointures, ApplyMap, champs calculés, boucles, SUB).
3. Lister toutes les expressions (bibliothèque et objets) et les classer :
   - **A** : traduction directe (`Sum`, `Count`, `Avg`...) ;
   - **B** : traduction par motif connu (`TOTAL`, Set Analysis simple, `If`) ;
   - **C** : analyse nécessaire (`Aggr`, `Above`, `RangeSum`, Set Analysis avec `P()`/`E()`, expressions dynamiques).
4. Lister les objets visuels par feuille, avec leur équivalent Power BI.
5. Signaler la présence de **section access**.

## Résultat attendu
- `inventory.json` : le même contenu, structuré pour les labs suivants.
- `inventory.md` : synthèse lisible (volumes, répartition A/B/C, risques).
- `STATUS.md`

## Validation humaine
Relire la classification et le périmètre avant le lab 03.
