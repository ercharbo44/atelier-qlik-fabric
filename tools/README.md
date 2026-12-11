# Outils déterministes

Python 3.9+. Seul `qvf_to_parquet.py` utilise `pyarrow` (optionnel : sans lui, il écrit des CSV).

| Script | Lab | Rôle |
|---|---|---|
| `extract_qvf.py` | 01 | Extrait script, mesures, dimensions, variables, feuilles et objets d'un `.qvf` sans moteur Qlik. **Usage atelier** : format non documenté |
| `qvf_to_parquet.py` | 01 | Reconstruit les tables du modèle de données d'un `.qvf` en Parquet et CSV, sans Qlik, avec `_schema.json`. **Usage atelier** : décodeur par rétro-ingénierie, à contrôler |
| `qvd_header.py` | 01 | Lit l'en-tête XML des QVD et produit leur schéma (champs, cardinalités, formats, type cible proposé) |
| `check_pbir_binding.py` | 05, 08 | Vérifie que `definition.pbir` pointe vers le bon dossier `.SemanticModel` (ou une connexion valide) et respecte `target-spec` |
| `compare_parity.py` | 06 | Compare les CSV attendus (Qlik) et obtenus (Power BI) avec tolérances |
| `qlik/export_qvf_tables.qvs` | 01 | Script Qlik à exécuter dans Qlik Sense : `BINARY` du QVF puis export de chaque table en Parquet ou QVD, avec la liste des champs |

Le contrôle PBIR accepte le chemin voisin défini dans la cible. Avec le patron
par défaut `../sm_{app_slug}.SemanticModel`, un rapport situé dans
`work/<app>/05-rapport/rpt_<app>.Report/` peut aussi pointer vers
`../../04-modele/sm_<app>.SemanticModel` : le modèle du lab 04 reste unique,
sans copie ni lien symbolique. Un chemin personnalisé dans la cible reste
strictement appliqué.

Tests ciblés :

```bash
python3 -m unittest discover -s tools -p 'test_check_pbir_binding.py'
```
