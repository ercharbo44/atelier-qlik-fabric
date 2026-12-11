# Anatomie de l'exemple : `Hands_on_Tutorial - Ch06 - end.qvf`

Application Qlik Sense de tutoriel sur la base Northwind (dernier rechargement le 27/10/2018, version 12.244.6). Le fichier regroupe trois couches :
1. le script, qui lit 14 QVD ;
2. un modèle de 10 tables en étoile autour de `Orders` ;
3. 9 feuilles construites sur une bibliothèque de 4 mesures et 9 dimensions.

Les feuilles marquées « avancée » utilisent des expressions qui demandent le plus de travail de traduction en DAX.

> Ces informations ont été obtenues en décompressant les blocs internes du QVF (voir `tools/extract_qvf.py`). Les relations entre tables sont déduites des noms de champs communs dans le script : Qlik associe automatiquement les champs de même nom.

## 1. Script de chargement

- **Sources** : 14 fichiers QVD lus depuis `lib://QVD/` (variable `vPathQVD`).
- **Onglets** : Main, v. Var, Mapping, Sub Calendar, Orders, Product, Suppliers, Shippers, Employees, Customers, Calendars, plus 3 onglets vides.
- **Transformations** :
  - 6 `LEFT JOIN` (dénormalisation) ;
  - `ApplyMap` ProductID → SupplierID ;
  - `SalesAmount = UnitPrice × Quantity × (1 − Discount)` ;
  - dates décalées de 20 ans (`AddYears`) ;
  - 3 calendriers générés par la `SUB CalendarFromField`.

## 2. Modèle de données (10 tables)

```mermaid
flowchart TB
    P[Products<br/>ProductID, + Categories]
    S[Suppliers<br/>SupplierID]
    SH[Shippers<br/>ShipperID]
    C[Customers<br/>CustomerID, + Demographics]
    O((Orders<br/>table de faits<br/>+ OrderDetails))
    E[Employees<br/>EmployeeID]
    ET[EmployeeTerritories<br/>+ Territories, Region]
    OC[OrderCalendar<br/>OrderDate]
    RC[RequiredCalendar<br/>RequiredDate]
    SC[ShippedCalendar<br/>ShippedDate]
    O --- P
    O --- S
    O --- SH
    O --- C
    O --- E
    E --- ET
    O --- OC
    O --- RC
    O --- SC
```

| Table | Lignes |
|---|---|
| Orders (avec OrderDetails) | 2 155 |
| Products | 77 |
| Suppliers | 29 |
| Shippers | 3 |
| Employees | 9 |
| EmployeeTerritories | 49 |
| Customers | 91 |
| OrderCalendar / RequiredCalendar / ShippedCalendar | 672 / 688 / 666 |

Ces données sont stockées dans le QVF et reconstruites par `tools/qvf_to_parquet.py` (lab 01). Contrôle : 830 commandes, somme de `SalesAmount` = 1 265 793,04.

À noter : `Suppliers` est relié à `Orders` (via le `SupplierID` ajouté par `ApplyMap`), pas à `Products`.

## 3. Interface (9 feuilles)

| Feuille | Contenu | Difficulté |
|---|---|---|
| Dashboard | Vide | - |
| Customer Analysis | 2 KPI, Pareto, table clients | avancée (cumul `RangeSum(Above())`, `Rank`) |
| Reporting | Table détaillée + filtres | simple |
| Conditions | Titres et totaux conditionnels | avancée |
| Total Qualifier | `TOTAL <CategoryName>` | avancée |
| Inter-Record | `Above()` | avancée |
| AGGR | `Aggr()`, `FirstSortedValue()` | avancée |
| Set Analysis | `{<Country={'Brazil'}>}` | avancée |
| My new sheet | Barres Sales $ par année | simple |

**Bibliothèque (master items)**
- 4 mesures : Sales $, Orders #, Quantity #, Avg Discount %
- 9 dimensions, dont la hiérarchie Product Drill
- 4 objets : Default Filter, 2 KPI, Product by Category Share

## Points d'attention pour la migration

- **Jointures** : les 6 `LEFT JOIN` dénormalisent dans le script. Dans Fabric, on peut garder les tables sources séparées dans le Lakehouse et dénormaliser dans la couche de transformation ou dans le modèle.
- **AddYears(+20)** : décalage propre au tutoriel, à ne pas reproduire.
- **Calendriers** : les 3 calendriers générés par la SUB peuvent devenir une seule table de dates, avec une relation active (OrderDate) et deux inactives utilisées via `USERELATIONSHIP`.
- **Expressions** : `TOTAL` → `ALL` / `ALLEXCEPT` ; `Above()` → `OFFSET` ou `WINDOW` ; `Aggr()` et `FirstSortedValue()` → itérateurs (`SUMMARIZE`, `MAXX`, `TOPN`) ; Set Analysis → `CALCULATE` avec filtres ; cumul `RangeSum(Above())` du Pareto → `WINDOW` ou cumul sur `RANKX`.
- **Images** : `Picture` (Categories) et `Photo` (Employees) sont des binaires chargés dans le modèle, à externaliser.
