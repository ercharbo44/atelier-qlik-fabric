# Lab 03 : Données avec notebooks et tables Delta

**Agent** : `data-engineer` · **Skills** : `qlik-qvd-format`, `qlik-script-translation`
**Entrée** : `source/qvd/` (parcours A) ou `01-extraction/data/` (parcours B), `01-extraction/`, `02-inventaire/`, `target-spec/fabric-target.yaml`
**Sortie** : `work/<app>/03-donnees/`

## Objectif
Reproduire le chargement Qlik dans Fabric : des notebooks PySpark qui produisent des tables Delta dans le Lakehouse.

## Deux parcours, selon les données disponibles

| | Parcours A : depuis les QVD (cible normale) | Parcours B : depuis le QVF seul (atelier sans QVD) |
|---|---|---|
| Données en entrée | Les QVD d'origine (`source/qvd/`) | Les Parquet reconstruits au lab 01 (`01-extraction/data/`) |
| Ce qu'elles représentent | Les tables **avant** le script Qlik | Les tables **après** le script Qlik |
| Dépôt dans le Lakehouse | `Files/qvd/` | `Files/qlik_extract/<app>/` |
| Notebook `raw` | Lire chaque QVD (PyQvd), typer les dates, écrire `raw.<qvd>` | Lire chaque Parquet, écrire `raw.<table>` |
| Notebook `curated` | **Traduire tout le script** : jointures, `ApplyMap`, champs calculés, puis mise en étoile | Mise en étoile, nommage cible, retrait des colonnes binaires : le script est déjà appliqué |
| Ce que l'on apprend | La traduction du script Qlik (le cœur d'une vraie migration) | La modélisation cible, sans dépendre des QVD |

Le parcours A est celui d'un projet réel. Le parcours B permet de faire l'atelier avec le seul QVF. Si le temps le permet, on peut faire B puis comparer : les tables `curated` du parcours A doivent redonner les mêmes chiffres que les Parquet du parcours B (contrôle utile avant le lab 06).

## À faire
1. Choisir le parcours et l'indiquer dans `STATUS.md`.
2. **Notebook `raw`** selon le parcours (tableau ci-dessus), en mode overwrite.
3. **Notebook `curated`** :
   - parcours A : traduire le script Qlik (skill `qlik-script-translation`). `Mapping` + `ApplyMap` → jointure gauche sur une petite table, avec valeur par défaut ;
   - dans les deux cas : viser un schéma en étoile (une table de faits, des dimensions), sans recopier les jointures Qlik faites pour aplatir.
4. **Notebook `calendar`** : une seule table de dates `curated.dim_date` couvrant toutes les dates du modèle.
5. Sans aucune donnée : créer les tables vides avec le schéma de `source/schemas/<app>.tables.json`.

## Résultat attendu
```
03-donnees/
  nb_<app>_raw.Notebook/notebook-content.py
  nb_<app>_curated.Notebook/notebook-content.py
  nb_<app>_calendar.Notebook/notebook-content.py
  table-mapping.md       table Qlik -> table Delta, champ par champ
  STATUS.md
```
Les notebooks sont au format source Git de Fabric, pour pouvoir être synchronisés avec le workspace.
