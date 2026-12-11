# Conventions de nommage Fabric

| Objet | Règle | Exemple |
|---|---|---|
| Slug d'application | Nom du `.qvf` sans extension, en minuscules, suites de caractères non alphanumériques → `_` | `hands_on_tutorial_ch06_end` |
| Workspace | `ws-<domaine>-<env>` | `ws-qlik-migration-dev` |
| Lakehouse | `lh_<domaine>` | `lh_qlik_migration` |
| Table raw | `raw.<qvd en snake_case>` | `raw.order_details` |
| Table curated | `curated.<table Qlik en snake_case>`, dimensions préfixées `dim_`, faits `fact_` | `curated.fact_orders`, `curated.dim_customer` |
| Colonne | Garder le nom du champ Qlik (lisible par les métiers) | `SalesAmount` |
| Notebook | `nb_<app>_<étape>` | `nb_hands_on_tutorial_ch06_end_raw` |
| Modèle sémantique | `sm_<app>` | `sm_hands_on_tutorial_ch06_end` |
| Rapport | `rpt_<app>` | `rpt_hands_on_tutorial_ch06_end` |
| Mesure DAX | Libellé de la mesure Qlik | `Sales $` |
| Page de rapport | Titre de la feuille Qlik | `Customer Analysis` |

Règles :
- Pas d'accents ni d'espaces dans les noms d'items Fabric et de tables.
- Les libellés visibles par les utilisateurs (mesures, pages, colonnes affichées) gardent les noms Qlik.
