# Spécifications de la cible Fabric

| Fichier | Contenu |
|---|---|
| `fabric-target.yaml` | Workspace, capacité, Git, Lakehouse et couches, notebooks, modèle sémantique, rapport, sécurité, tolérances de parité |
| `naming-conventions.md` | Règles de nommage des items, tables, colonnes et mesures |

À faire avant le lab 03 : remplacer toutes les valeurs `<A_RENSEIGNER>` de `fabric-target.yaml`.

Architecture cible retenue pour l'atelier :
- ingestion par **notebooks PySpark** qui lisent les QVD et écrivent des **tables Delta** ;
- deux couches dans un même Lakehouse : `raw` (copie des QVD) et `curated` (tables du modèle) ;
- un **modèle sémantique Direct Lake** sur `curated` ;
- un **rapport PBIR** relié au modèle par `definition.pbir`.
