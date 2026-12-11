# Labs

Chaque lab correspond à une étape de la conversion et à un agent. Les labs se suivent : chacun lit les sorties du précédent dans `work/<app>/`.

| Lab | Étape | Agent |
|---|---|---|
| `lab-01-extraction` | Extraire le QVF et le schéma des QVD | `qlik-extractor` |
| `lab-02-inventaire` | Inventorier et classer ce qu'il faut migrer | `inventory-analyst` |
| `lab-03-donnees-notebook-delta` | Notebooks PySpark et tables Delta | `data-engineer` |
| `lab-04-modele-semantique` | Modèle Direct Lake en TMDL, mesures DAX | `semantic-modeler` |
| `lab-05-rapport-pbir` | Rapport PBIR relié au modèle | `report-builder` |
| `lab-06-controle-parite` | Comparer les chiffres Qlik et Power BI | `parity-checker` |
| `lab-07-documentation` | Documenter la solution migrée | `documentation-writer` |
| `lab-08-revue-deploiement` | Revue humaine et déploiement | `release-manager` |
