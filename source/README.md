# Sources de la migration

Ne modifiez pas ces fichiers : les agents les lisent mais n'y écrivent jamais.

| Dossier | À déposer |
|---|---|
| `qvf/` | Les applications Qlik à migrer (`.qvf`). Un exemple est fourni : `Hands_on_Tutorial - Ch06 - end.qvf` (tutoriel Northwind) |
| `qvd/` | Les fichiers QVD lus par le script, si vous les avez |
| `parquet/` | Optionnel : tables exportées par Qlik avec `tools/qlik/export_qvf_tables.qvs`. Dans l'atelier, les données sont extraites du QVF par `tools/qvf_to_parquet.py` vers `work/` |
| `schemas/` | Une description JSON des tables par application : `<nom de l'app>.tables.json` |

## Description des tables (`schemas/`)

Le format est défini par `schemas/table-schema.schema.json`. Pour chaque table : son rôle, le QVD source, les champs (renommages et expressions), les jointures, et les associations entre tables (champs de même nom).

L'exemple `Hands_on_Tutorial - Ch06 - end.tables.json` a été produit à partir du script du QVF. Les types et nombres de lignes ont été déduits des données contenues dans le QVF (`tools/qvf_to_parquet.py`).

Dans l'atelier, les données réelles viennent du QVF lui-même (`tools/qvf_to_parquet.py`, lab 01) : ni QVD ni Qlik ne sont nécessaires.
