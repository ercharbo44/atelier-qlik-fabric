# Atelier : migrer une application Qlik vers Fabric et Power BI avec des agents

Cet atelier convertit une application Qlik (`.qvf`) en une solution Microsoft Fabric :
- des **tables Delta** dans un Lakehouse, alimentées par des **notebooks** ;
- un **modèle sémantique** en Direct Lake (TMDL) ;
- un **rapport Power BI** (PBIR) relié à ce modèle.

Chaque étape correspond à un **lab**. Chaque lab est pris en charge par un **agent** spécialisé. Les savoir-faire propres à Qlik sont regroupés dans des **skills**.

## Organisation du dépôt

| Dossier | Contenu |
|---|---|
| `doc/` | Explications pour les participants : flux Qlik vs Fabric, anatomie d'un QVF, formats Qlik, architecture agentique |
| `source/qvf/` | Les applications Qlik à migrer. L'exemple `Hands_on_Tutorial - Ch06 - end.qvf` y est fourni. Déposez-y vos propres `.qvf` |
| `source/qvd/` | Les fichiers QVD lus par le script Qlik, si vous en disposez |
| `source/schemas/` | Descriptions JSON des tables (format décrit dans `source/README.md`) |
| `target-spec/` | Spécifications de la cible Fabric : workspace, Lakehouse, nommage, modèle, rapport |
| `labs/` | Un dossier par étape, avec ce qu'il faut faire et le résultat attendu |
| `.claude/agents/` | Les agents de la conversion |
| `.claude/skills/` | Les skills Qlik utilisées par les agents |
| `tools/` | Scripts déterministes (extraction, schéma QVD, contrôle PBIR, parité) |
| `work/<app>/` | Les sorties produites pour chaque application, une sous-dossier par lab |

## Les labs

| Lab | Étape | Agent | Sortie dans `work/<app>/` |
|---|---|---|---|
| 01 | Extraction | `qlik-extractor` | `01-extraction/` |
| 02 | Inventaire et tri | `inventory-analyst` | `02-inventaire/` |
| 03 | Données : notebooks et Delta | `data-engineer` | `03-donnees/` |
| 04 | Modèle sémantique | `semantic-modeler` | `04-modele/` |
| 05 | Rapport PBIR | `report-builder` | `05-rapport/` |
| 06 | Contrôle de parité | `parity-checker` | `06-parite/` |
| 07 | Documentation | `documentation-writer` | `07-documentation/` |
| 08 | Revue et déploiement | `release-manager` + revue humaine | `08-livraison/` |

L'agent `migration-orchestrator` enchaîne les labs pour une application et s'arrête aux points de validation humaine.

## Prérequis
- Python 3.9+ avec `pyarrow` (`pip install pyarrow`), pour extraire les données du QVF.
- Un workspace Fabric (labs 03 à 08) et Power BI Desktop pour ouvrir le modèle et le rapport.
- **Aucun moteur Qlik n'est nécessaire** : tout part du fichier `.qvf` (métadonnées et données).

## Démarrer

1. Ouvrir ce dossier dans Claude Code (ou un autre client compatible avec les agents et skills au format `.claude/`).
2. Renseigner `target-spec/fabric-target.yaml`.
3. Déposer un `.qvf` dans `source/qvf/`.
4. Lancer : `Utilise l'agent migration-orchestrator pour migrer source/qvf/<mon app>.qvf`.
   Ou suivre les labs un par un, en appelant chaque agent.

## Principes

- **Le code fait ce qui doit être reproductible** (extraction, contrôles). Les agents font ce qui demande de l'interprétation (traduction, modélisation).
- **Tout est fichier texte et versionné** : JSON de Qlik en entrée ; notebooks, TMDL et PBIR en sortie.
- **Un humain valide** la sécurité (section access), les choix de modélisation communs à plusieurs apps, et la mise en production.
