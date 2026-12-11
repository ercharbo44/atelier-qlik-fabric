---
name: qlik-expression-to-dax
description: Classer (A/B/C) et traduire les expressions Qlik (agrégations, TOTAL, Set Analysis, Aggr, Above, RangeSum, FirstSortedValue, conditions) en mesures DAX, avec les pièges de contexte de filtre.
---

# Expressions Qlik vers DAX

## Classification
| Classe | Critère | Exemples |
|---|---|---|
| A | Agrégation simple sur un champ ou une expression de ligne | `Sum(X)`, `Count(DISTINCT X)`, `Sum(A*B)`, `Num(..., '0.00%')` |
| B | Motif connu avec équivalent direct | `TOTAL`, `TOTAL <dim>`, Set Analysis à valeurs fixes, `If` simple, `Rank` |
| C | Analyse nécessaire | `Aggr`, `Above`/`Below`/`RangeSum(Above())`, `FirstSortedValue`, `Column(n)`, `RowNo()`, Set Analysis avec `P()`/`E()`, `$`-expansions dynamiques, `GetSelectedCount` |

## Correspondances
| Qlik | DAX |
|---|---|
| `Sum(X)` | `SUM(T[X])` |
| `Sum(A*B)` | `SUMX(T, T[A] * T[B])` |
| `Count(DISTINCT X)` | `DISTINCTCOUNT(T[X])` |
| `Sum(TOTAL X)` | `CALCULATE(SUM(T[X]), ALLSELECTED())` si l'on veut garder les sélections de l'utilisateur ; `ALL()` sinon |
| `Sum(TOTAL <D> X)` | `CALCULATE(SUM(T[X]), ALLSELECTED(), VALUES(T[D]))` ou `ALLEXCEPT` selon le contexte |
| `Sum({<F={'v'}>} X)` | `CALCULATE(SUM(T[X]), T[F] = "v")` (remplace la sélection sur F) |
| `Sum({1} X)` | `CALCULATE(SUM(T[X]), ALL())` |
| `Sum({$<F=>} X)` | `CALCULATE(SUM(T[X]), REMOVEFILTERS(T[F]))` |
| `Sum({<F*={'v'}>} X)` (intersection avec la sélection) | `CALCULATE(SUM(T[X]), KEEPFILTERS(T[F] = "v"))` |
| `Sum({<F+={'v'}>} X)` (ajout à la sélection) | union des valeurs filtrées et de `"v"` : `CALCULATE(SUM(T[X]), TREATAS(UNION(VALUES(T[F]), {"v"}), T[F]))`, à vérifier au lab 06 |
| `Aggr(Sum(X), D1, D2)` puis `Max(...)` | `MAXX(SUMMARIZE(T, T[D1], T[D2]), CALCULATE(SUM(T[X])))` |
| `FirstSortedValue(P, -Aggr(Sum(X), P))` | `TOPN(1, VALUES(T[P]), CALCULATE(SUM(T[X])))` puis lire P (attention aux ex æquo : Qlik renvoie NULL) |
| `Above(Sum(X))` | `OFFSET(-1, ...)` ou `WINDOW` sur la dimension de la table, ordre explicite |
| `RangeSum(Above(Sum(X), 0, RowNo()))` (cumul) | `WINDOW(1, ABS, 0, REL, ...)` ou cumul sur `RANKX` |
| `Rank(TOTAL Sum(X))` | `RANKX(ALLSELECTED(T[D]), CALCULATE(SUM(T[X])))` |
| `If(cond, a, b)` | `IF(cond, a, b)` |
| `GetSelectedCount(F)` | `COUNTROWS(FILTERS(T[F]))` avec `ISFILTERED(T[F])` |
| `If(RowNo()=0, total, ligne)` | `IF(ISINSCOPE(T[D]), ligne, total)` |
| `Column(n)` | référencer la mesure n par son nom |

## Pièges
- **Sélections vs filtres** : `TOTAL` ignore les dimensions du graphique mais garde les sélections ; c'est en général `ALLSELECTED`, pas `ALL`.
- **Set Analysis remplace, CALCULATE remplace aussi** : `{<F={'v'}>}` et `CALCULATE(..., T[F]="v")` remplacent la sélection sur F. Pour croiser avec la sélection, utiliser `KEEPFILTERS`.
- **Champs liés** : un Set Analysis sur un champ d'une autre table filtre via l'association ; en DAX il faut que la relation propage le filtre dans le bon sens.
- **NULL** : Qlik ignore les NULL dans les agrégations comme DAX, mais `Count(X)` et `COUNTROWS` ne comptent pas la même chose.
- **Fonctions inter-lignes** (`Above`, `RowNo`, `Column`) dépendent du tri et des dimensions du visuel : préciser l'ordre et la dimension dans la mesure DAX.
- Toujours vérifier une traduction B ou C par le lab 06.
