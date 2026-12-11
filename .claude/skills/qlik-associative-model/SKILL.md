---
name: qlik-associative-model
description: Comprendre un modèle associatif Qlik (associations par nom de champ, clés synthétiques, références circulaires, tables de liens, faits concaténés, tables îlots, calendriers) et le convertir en schéma en étoile pour un modèle sémantique Power BI.
---

# Du modèle associatif au schéma en étoile

## Comment Qlik associe
Deux tables sont reliées dès qu'elles ont un champ **de même nom**. Il n'y a ni cardinalité ni sens : une sélection filtre dans toutes les directions.

## Situations à repérer et leur traitement
| Qlik | Signe | Traitement Power BI |
|---|---|---|
| Association simple sur une clé | un champ commun, unique d'un côté | relation 1-N, filtre de la dimension vers le fait |
| Clé synthétique | table `$Syn` ; plusieurs champs communs entre deux tables | créer une clé composite dans le notebook, ou revoir le modèle |
| Référence circulaire | tables « lâches » (loosely coupled) | casser la boucle : relations inactives + `USERELATIONSHIP`, ou dénormaliser |
| Table de liens (link table) | table de clés reliant plusieurs faits | dimensions conformes partagées par les faits |
| Faits concaténés | une table de faits avec un champ type (`Source`, `FactType`) | garder une table ou séparer en plusieurs faits selon les mesures |
| Table îlot | aucune association (souvent pour des sélecteurs) | table déconnectée + mesure avec `SELECTEDVALUE` ou paramètre de champ |
| Plusieurs calendriers | un calendrier par champ date | une `dim_date` avec relation active + relations inactives (`USERELATIONSHIP`), ou rôles via tables distinctes |
| Champ dual | nombre et texte | colonne de tri (`Sort by column`) ou deux colonnes |
| Relation N-N | aucune des deux tables n'a de valeurs uniques | table de pont, ou relation N-N avec filtre dans un seul sens |

## Démarche
1. Lister les associations (champs communs) à partir de l'inventaire.
2. Pour chacune, vérifier l'unicité de la clé d'un côté (cardinalité depuis `NoOfSymbols` des QVD ou requête sur Delta).
3. Identifier la ou les tables de faits (celles qui portent les montants et quantités).
4. Rattacher chaque dimension au fait ; aplatir les dimensions en flocon quand c'est simple (ex. Products + Categories).
5. Documenter chaque décision dans `STATUS.md` du lab 04.

## Points d'attention
- Une sélection Qlik filtre « vers le haut » (d'un fait vers une dimension). En Power BI, le filtre va par défaut de la dimension vers le fait. Les feuilles qui comptent des dimensions filtrées par un fait demandent un filtre bidirectionnel ciblé ou une mesure dédiée.
- Les tables de mapping (`Mapping LOAD`) ne font pas partie du modèle.
