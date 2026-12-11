---
name: qlik-script-translation
description: Correspondances entre les instructions du script de chargement Qlik (LOAD, JOIN, CONCATENATE, Mapping/ApplyMap, RESIDENT, boucles, SUB, fonctions) et leur traduction en PySpark pour des notebooks Fabric.
---

# Traduire un script Qlik en PySpark

## Lire le script
- Les onglets sont séparés par `///$tab <nom>` et s'exécutent dans l'ordre.
- Une table commence par une étiquette `Nom:` ; sans étiquette, Qlik la nomme d'après la source.
- Deux `LOAD` successifs avec **exactement les mêmes champs** sont concaténés automatiquement.
- Les variables `$(var)` sont remplacées avant exécution : les résoudre d'abord (`SET` / `LET`).
- Après le script, tous les champs de même nom associent les tables : c'est le modèle (voir skill `qlik-associative-model`).

## Correspondances
| Qlik | PySpark |
|---|---|
| `LOAD ... FROM x.qvd (qvd)` | lecture de la table `raw.x` |
| `SQL SELECT ...` | lecture de la source (ou de la table `raw` correspondante) |
| `LOAD ... RESIDENT T` | réutiliser le DataFrame `T` |
| `champ AS nom` | `.withColumnRenamed` / `F.col(...).alias(...)` |
| `WHERE cond` | `.filter(...)` |
| `LEFT JOIN (T) LOAD ...` | `T.join(df, clés, "left")` ; clés = **tous les champs communs** |
| `INNER JOIN`, `OUTER JOIN` | `"inner"`, `"outer"` |
| `LEFT KEEP` / `INNER KEEP` | semi-jointure (`"left_semi"`) : filtre sans fusionner les tables |
| `CONCATENATE (T) LOAD ...` | `unionByName(..., allowMissingColumns=True)` |
| `Mapping LOAD` + `ApplyMap('M', clé, défaut)` | jointure gauche sur la table de mapping + `F.coalesce(col, F.lit(défaut))` ; la première valeur gagne si la clé est en double |
| `GROUP BY` | `.groupBy(...).agg(...)` |
| `DISTINCT` | `.distinct()` |
| `Exists(champ, valeur)` | semi-jointure sur les valeurs **déjà chargées** de ce champ (dépend de l'ordre du script) |
| `Peek()`, `Previous()` | fonctions de fenêtre (`F.lag`) avec un ordre explicite |
| `AutoGenerate n` / `WHILE ... IterNo()` | `spark.range(...)` ou `F.sequence` + `explode` |
| `CrossTable` | `unpivot` / `stack` |
| `IntervalMatch` | jointure sur intervalle (`between`) |
| `Hierarchy`, `HierarchyBelongsTo` | aplatissement de hiérarchie parent-enfant (récursion ou boucle) |
| `SUB ... END SUB` / `CALL` | fonction Python |
| `STORE T INTO x.qvd` | écriture Delta |
| `DROP TABLE`, `DROP FIELD` | ne pas écrire / `.drop(...)` |
| `QUALIFY *` | préfixer les colonnes par le nom de table |

## Fonctions courantes
| Qlik | PySpark |
|---|---|
| `Date(x)`, `Date#(s, fmt)` | `F.to_date` |
| `Year`, `Month`, `Day`, `WeekDay` | `F.year`, `F.month`, `F.dayofmonth`, `F.dayofweek` (attention : base différente) |
| `MonthStart`, `YearStart` | `F.trunc(col, "month")`, `F.trunc(col, "year")` |
| `AddMonths`, `AddYears` | `F.add_months` (×12 pour les années) |
| `If(c, a, b)` | `F.when(c, a).otherwise(b)` |
| `Num#`, `Text` | `cast` |
| `Len`, `Left`, `Right`, `Mid`, `Upper`, `Trim` | `F.length`, `F.substring`, `F.upper`, `F.trim` |
| `Alt(a, b)` | `F.coalesce` |
| `Null()` | `F.lit(None)` |

## Règles de traduction
- Viser le modèle cible en étoile, pas une copie des jointures : une jointure Qlik faite pour « aplatir » peut rester une relation dans le modèle sémantique.
- Les valeurs par défaut d'`ApplyMap` et les comportements implicites (concaténation automatique, ordre des `Exists`) sont la principale source d'écarts : les documenter.
- Le format des dates dépend des variables `SET DateFormat` etc. en tête de script.
