# Lab 05 : Rapport PBIR

**Agent** : `report-builder` · **Skill** : `qlik-visual-mapping`
**Entrée** : `01-extraction/sheets/`, `02-inventaire/`, `04-modele/`
**Sortie** : `work/<app>/05-rapport/rpt_<app>.Report/`

## Objectif
Recréer les feuilles Qlik sous forme de pages d'un rapport Power BI au format PBIR.

## À faire
1. Une page par feuille Qlik, avec le même titre.
2. Pour chaque objet Qlik, le visuel Power BI correspondant, placé selon la grille Qlik (24 colonnes × 12 lignes, convertie en pixels).
3. Utiliser les mesures du modèle, jamais d'expressions recopiées dans le visuel.
4. **Vérifier le lien vers le modèle** dans `definition.pbir` :
   ```
   python3 tools/check_pbir_binding.py work/<app>/05-rapport/rpt_<app>.Report target-spec/fabric-target.yaml
   ```
   Le contrôle échoue si le chemin `byPath` ne pointe pas vers le dossier `sm_<app>.SemanticModel` attendu, ou si ce dossier n'existe pas.

## Résultat attendu
- Le dossier `rpt_<app>.Report/` (PBIR) qui s'ouvre dans Power BI Desktop avec le modèle du lab 04.
- `visuals-mapping.md` : objet Qlik → visuel Power BI, et ce qui n'a pas pu être reproduit.
- `STATUS.md`
