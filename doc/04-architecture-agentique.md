# Architecture agentique de la conversion

## Principe

La conversion est une chaîne d'agents spécialisés. Chacun lit les fichiers produits par le précédent et écrit les siens dans `work/<app>/`. Le code déterministe (`tools/`) fait l'extraction et les contrôles ; les agents font la traduction et la modélisation.

```mermaid
flowchart LR
    Q[source/qvf] --> L1[01 qlik-extractor]
    L1 --> L2[02 inventory-analyst]
    L2 --> L3[03 data-engineer]
    L3 --> L4[04 semantic-modeler]
    L4 --> L5[05 report-builder]
    L5 --> L6[06 parity-checker]
    L6 -- écarts --> L4
    L6 --> L7[07 documentation-writer]
    L7 --> L8[08 release-manager]
    L8 --> H{{Revue humaine}}
    H --> F[(Fabric)]
```

L'agent `migration-orchestrator` enchaîne ces étapes pour une application.

## Agents et skills

| Agent | Skills Qlik utilisées | Outils |
|---|---|---|
| `qlik-extractor` | qlik-qvf-extraction, qlik-qvd-format | `tools/extract_qvf.py`, `tools/qvf_to_parquet.py`, `tools/qvd_header.py`, qlik-cli |
| `inventory-analyst` | qlik-script-translation, qlik-expression-to-dax, qlik-visual-mapping | - |
| `data-engineer` | qlik-qvd-format, qlik-script-translation | PySpark |
| `semantic-modeler` | qlik-associative-model, qlik-expression-to-dax, qlik-section-access | Power BI Modeling MCP Server |
| `report-builder` | qlik-visual-mapping | `tools/check_pbir_binding.py` |
| `parity-checker` | qlik-expression-to-dax | `tools/compare_parity.py` |
| `documentation-writer` | - | - |
| `release-manager` | - | Git, intégration Git de Fabric |

## Points de validation humaine

| Moment | Ce qui est validé |
|---|---|
| Fin du lab 02 | Périmètre et tri des expressions |
| Lab 04 | Toute règle de sécurité (section access → RLS) |
| Fin du lab 06 | Écarts de parité restants |
| Lab 08 | Mise en production |

## Formats pivots

| Côté | Format | Rôle |
|---|---|---|
| Qlik | JSON / YAML de `qlik app unbuild` | Entrée lisible de l'app |
| Qlik | Parquet reconstruits depuis le QVF | Données du modèle Qlik |
| Qlik | En-tête XML des QVD (si fournis) | Schéma des tables source |
| Fabric | `notebook-content.py` (format Git Fabric) | Notebooks d'ingestion |
| Fabric | Delta | Tables du Lakehouse |
| Power BI | TMDL | Modèle sémantique |
| Power BI | PBIR | Rapport, avec la référence vers le modèle dans `definition.pbir` |
