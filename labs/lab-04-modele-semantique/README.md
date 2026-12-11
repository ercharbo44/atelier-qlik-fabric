# Lab 04 : Modèle sémantique

**Agent** : `semantic-modeler` · **Skills** : `qlik-associative-model`, `qlik-expression-to-dax`, `qlik-section-access`
**Entrée** : `02-inventaire/`, `03-donnees/`, `target-spec/`
**Sortie** : `work/<app>/04-modele/sm_<app>.SemanticModel/` (TMDL)

## Objectif
Construire le modèle sémantique Direct Lake qui remplace le modèle associatif Qlik.

## À faire
1. Créer les tables en Direct Lake sur les tables `curated`.
2. Créer les relations (une par association Qlik), en remplaçant les clés synthétiques et les boucles par un schéma en étoile.
3. Relier `dim_date` : une relation active (date principale), les autres inactives.
4. Traduire les mesures, de la classe A à la classe C. Ranger les mesures dans des dossiers.
5. Si section access : proposer des rôles RLS, **sans les activer** avant validation humaine.

Outil conseillé : Power BI Modeling MCP Server (en préversion), qui travaille sur les fichiers TMDL.

## Résultat attendu
- Le dossier `sm_<app>.SemanticModel/` (TMDL), qui s'ouvre dans Power BI Desktop.
- `measures-mapping.md` : expression Qlik → mesure DAX, classe, statut.
- `STATUS.md`
