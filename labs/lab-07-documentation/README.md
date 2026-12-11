# Lab 07 : Documentation

**Agent** : `documentation-writer`
**Entrée** : tous les dossiers `01` à `06`
**Sortie** : `work/<app>/07-documentation/`

## Objectif
Produire la documentation de la solution migrée, pour les relecteurs du lab 08 et pour l'équipe qui l'exploitera.

## À faire
Générer à partir des fichiers produits, sans rien inventer :
1. **Vue d'ensemble** : application Qlik d'origine, items Fabric créés, flux de données (schéma Mermaid).
2. **Dictionnaire de données** : tables Delta et colonnes, avec leur origine Qlik.
3. **Catalogue des mesures** : nom, DAX, expression Qlik d'origine, statut de parité.
4. **Rapport** : pages et visuels, écarts avec l'app Qlik.
5. **Décisions et écarts** : choix de modélisation, expressions non reproduites, points ouverts.
6. **Exploitation** : ordre d'exécution des notebooks, rafraîchissement, sécurité.

## Résultat attendu
```
07-documentation/
  README.md   01-vue-ensemble.md   02-dictionnaire-donnees.md   03-mesures.md
  04-rapport.md   05-decisions-ecarts.md   06-exploitation.md   STATUS.md
```
