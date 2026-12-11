# Lab 08 : Revue et déploiement

**Agent** : `release-manager` · **Humain** : relecteur désigné
**Entrée** : `03-donnees/` à `07-documentation/`, `target-spec/`
**Sortie** : `work/<app>/08-livraison/`, puis une pull request

## Objectif
Faire valider la migration par un humain, puis la déployer dans le workspace Fabric.

## À faire
1. L'agent rassemble les items dans l'arborescence du dossier Git du workspace (`target-spec` → `workspace.git.folder`) :
   notebooks, `sm_<app>.SemanticModel`, `rpt_<app>.Report`.
2. L'agent relance les contrôles : `check_pbir_binding.py`, présence des `STATUS.md`, absence de `<A_RENSEIGNER>`.
3. L'agent ouvre une pull request avec la documentation du lab 07 et le rapport de parité en description.
4. **Le relecteur** valide : sécurité, écarts de parité, choix de modélisation.
5. Après fusion, synchroniser le workspace depuis Git, exécuter les notebooks dans l'ordre, puis vérifier le rapport en ligne.

## Résultat attendu
- `08-livraison/checklist.md` remplie.
- Une pull request approuvée.
- Les items visibles et fonctionnels dans le workspace Fabric.

L'agent ne fusionne pas la PR et ne déploie rien sans l'accord explicite du relecteur.
