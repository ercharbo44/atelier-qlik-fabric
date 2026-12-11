# Consignes pour les agents de cet atelier

## Contexte
Ce dépôt sert à migrer des applications Qlik (`source/qvf/*.qvf`) vers Microsoft Fabric et Power BI. Lire `README.md` pour le déroulé et `target-spec/` pour la cible.

## Conventions
- Une application = un dossier `work/<app-slug>/`. Le slug est le nom du QVF sans extension, en minuscules, chaque suite de caractères non alphanumériques remplacée par `_` (ex. `hands_on_tutorial_ch06_end`).
- Chaque lab écrit uniquement dans son sous-dossier (`work/<app>/0N-.../`) et lit les sorties des labs précédents.
- Chaque lab se termine par un fichier `STATUS.md` : ce qui a été produit, hypothèses, points ouverts.
- Les noms Fabric (workspace, lakehouse, tables, modèle, rapport) viennent de `target-spec/fabric-target.yaml` et `target-spec/naming-conventions.md`. Ne pas en inventer.
- Ne jamais modifier les fichiers de `source/`.

## Règles
- Utiliser les scripts de `tools/` pour les étapes déterministes plutôt que de réécrire leur logique.
- Charger la skill Qlik concernée avant de traiter un sujet Qlik (voir `.claude/skills/`).
- Rédiger la documentation en français, de façon technique et factuelle.
- Ne rien publier ni déployer dans Fabric sans validation humaine explicite (lab 08).
- Toute expression ou règle non traduite avec certitude est listée dans `STATUS.md`, pas devinée.
