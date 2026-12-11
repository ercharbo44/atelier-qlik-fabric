---
name: qlik-visual-mapping
description: Correspondance entre objets Qlik Sense (types de visualisation, grille de feuille, master objects, propriétés) et visuels Power BI au format PBIR, avec conversion des positions.
---

# Objets Qlik vers visuels Power BI

## Types de visuels
| Qlik (`visualization`) | Power BI (`visualType` PBIR) | Remarques |
|---|---|---|
| `barchart` (vertical) | `clusteredColumnChart` | horizontal → `clusteredBarChart` ; empilé → `stackedColumnChart` |
| `linechart` | `lineChart` | |
| `combochart` | `lineClusteredColumnComboChart` | mesures en barres vs ligne à reprendre de la config Qlik |
| `piechart` | `pieChart` | `donutChart` si `donut` activé |
| `kpi` | `card` (ou `cardVisual`) | comparaison de KPI : `kpi` |
| `table` | `tableEx` | |
| `pivot-table` | `pivotTable` | |
| `filterpane` / `listbox` | `slicer` (un par champ) | un filterpane devient plusieurs slicers |
| `text-image` | `textbox` | texte dynamique : mesure DAX dans une carte ou titre dynamique |
| `scatterplot` | `scatterChart` | |
| `treemap` | `treemap` | |
| `gauge` | `gauge` | |
| `waterfallchart` | `waterfallChart` | |
| `map` | `map` ou `azureMap` | vérifier les politiques de cartes du tenant |
| `distributionplot`, `boxplot`, `histogram`, `mekkochart` | pas d'équivalent natif | à lister, ne pas imiter |
| Extension (`qExtendsId` vers une extension) | à analyser au cas par cas | lister dans `visuals-mapping.md` |

## Position
- Une feuille Qlik est une grille : `columns` × `rows` (souvent 24 × 12). Chaque cellule a `col`, `row`, `colspan`, `rowspan`.
- Conversion vers une page Power BI de largeur W et hauteur H (par défaut 1280 × 720) :
  `x = col × W / columns`, `y = row × H / rows`, `width = colspan × W / columns`, `height = rowspan × H / rows`.

## Contenu
- `qHyperCubeDef.qDimensions` → axes / lignes ; `qLibraryId` renvoie à une dimension de bibliothèque.
- `qHyperCubeDef.qMeasures` → valeurs ; `qLibraryId` renvoie à une mesure de bibliothèque, sinon `qDef.qDef` est l'expression à reprendre comme mesure du modèle.
- Objet de bibliothèque utilisé sur une feuille : la cellule référence un objet dont `qExtendsId` pointe vers le master object.
- Titre : `title` (texte) ou `title.qStringExpression.qExpr` (titre calculé → titre dynamique Power BI basé sur une mesure).
- Hiérarchie (`qGrouping: "H"`) → hiérarchie dans le modèle, axe avec drill-down.

## Règles
- Une page par feuille, même titre, même ordre (`rank`).
- Les visuels n'embarquent pas de DAX : ils utilisent les mesures du modèle.
