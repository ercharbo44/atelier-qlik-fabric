---
name: qlik-qvf-extraction
description: Comment extraire le contenu d'une application Qlik (.qvf) - script, mesures, dimensions, variables, feuilles, objets - en JSON lisible, avec qlik-cli ou, pour l'atelier, par lecture directe du fichier.
---

# Extraire une application Qlik (.qvf)

## Ce qu'il y a dans un QVF
Un QVF contient l'application complète : script de chargement, modèle de données **avec les données** (si l'app a été enregistrée après un rechargement), bibliothèque (mesures, dimensions, objets), feuilles, variables. Le format est propriétaire.

## Voie 1 : qlik-cli (officielle, à privilégier)
```
qlik app unbuild --app <nom ou id> --dir <dossier> [--no-data]
```
- Produit des fichiers JSON et YAML séparés, plus un `config.yml` qui les relie.
- Les feuilles sont exportées avec leur arborescence complète : les objets enfants sont dans le tableau `qChildren` du parent.
- Les mots de passe des connexions ne sont pas exportés.
- `--no-data` ouvre l'app sans données : suffisant pour les métadonnées.
- Nécessite un moteur Qlik (Qlik Sense Desktop, Enterprise ou Qlik Cloud) où l'app est chargée.

## Voie 2 : lecture directe (atelier uniquement)
`tools/extract_qvf.py` décompresse les blocs internes du QVF. Ce n'est **pas un format documenté** : le résultat peut être incomplet selon la version de Qlik. À réserver aux cas sans accès Qlik.

Observations sur les QVF Qlik Sense :
- Le fichier est une suite de blocs ; chaque bloc a une petite entête JSON (`ContentHash`, `Format`, `Type`).
- Les blocs `"Format":"gzjson"` sont du JSON compressé zlib : script (`qScript`), variables, mesures (`qType: measure`), dimensions (`qType: dimension`), feuilles (`qType: sheet`), objets de bibliothèque (`qType: masterobject`), `LoadModel`.
- Les blocs `"Format":"binary"` contiennent le modèle de données : tables de symboles (valeurs distinctes) et index de lignes, proches du format QVD.

## Voie 3 : données du modèle sans Qlik (atelier)
`tools/qvf_to_parquet.py <qvf> <dossier>` reconstruit chaque table du modèle en Parquet et CSV, avec `_schema.json`.

Organisation observée du modèle dans le QVF (Qlik Sense 12.x, QVFFileVersion 1.43) :
- Entrées `field_<n>` : table de symboles d'un champ (valeurs distinctes, une seule fois pour tout le modèle). Types de symbole : `1` entier, `2` double, `4` texte, `5` entier + texte, `6` double + texte. Un champ d'entiers consécutifs est stocké comme une **plage** (base + nombre), sans symboles.
- Entrées `table_<n>` : nom, lignée (QVD lus), nombre de champs et de lignes, puis pour chaque champ (id, biais, largeur en bits), puis **une colonne compressée par champ** : chaque ligne y est un index de symbole sur `largeur` bits. Index final = index lu + biais ; un index négatif vaut NULL. Largeur 0 = valeur constante (souvent NULL).
- Tables système `$$SysTable` : correspondance entre id de champ, nom de champ et table.

Limites : format non documenté, décodeur testé sur une seule version. Toujours contrôler un nombre de lignes et un total connus. Les types sont déduits (nom en `Date`, valeurs entières...) : les vérifier.

## Lire les objets extraits
| Élément | Où trouver l'information |
|---|---|
| Script | `qScript` ; les onglets sont séparés par `///$tab <nom>` |
| Mesure | `qMeasure.qDef` (expression), `qMeasure.qLabel` |
| Dimension | `qDim.qFieldDefs` ; `qGrouping: "H"` = hiérarchie (drill-down) |
| Feuille | `qMetaDef.title`, `rank` (ordre), `cells[]` (type, `col`, `row`, `colspan`, `rowspan` sur une grille de `columns` × `rows`) |
| Objet d'une feuille | `qChildren[].qProperty` : `visualization`, `qHyperCubeDef.qDimensions` / `qMeasures` |
| Référence à la bibliothèque | `qLibraryId` (mesure ou dimension) ; `qExtendsId` (objet de bibliothèque) |
| Titre calculé | `title.qStringExpression.qExpr` |
