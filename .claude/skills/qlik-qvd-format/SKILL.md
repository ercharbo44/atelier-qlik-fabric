---
name: qlik-qvd-format
description: Structure d'un fichier QVD (en-tête XML, tables de symboles, table d'index), lecture du schéma et chargement en DataFrame / Delta avec PyQvd. À utiliser pour tout travail sur des fichiers .qvd.
---

# Le format QVD

## Structure
Un QVD contient **une seule table**, en trois parties :
1. **En-tête XML** UTF-8 (`<QvdTableHeader>`), terminé par CRLF puis un octet nul. Seule partie lisible directement.
2. **Tables de symboles** : les valeurs distinctes de chaque champ, stockées champ après champ (« byte-stuffed »).
3. **Table d'index** : une ligne par enregistrement ; chaque champ y est un index de symbole compacté en bits (« bit-stuffed »).

## En-tête : champs utiles
| XML | Sens |
|---|---|
| `TableName`, `NoOfRecords`, `RecordByteSize` | Nom, nombre de lignes, taille d'une ligne d'index |
| `Offset`, `Length` (racine) | Position et taille de la table d'index, comptées après l'en-tête |
| `QvdFieldHeader/FieldName` | Nom du champ |
| `NoOfSymbols` | Cardinalité (valeurs distinctes) |
| `Offset`, `Length` (champ) | Position et taille des symboles du champ |
| `BitOffset`, `BitWidth`, `Bias` | Lecture de l'index dans la ligne ; index final = valeur lue + `Bias` ; un index négatif code NULL |
| `NumberFormat/Type` | Format d'affichage (`DATE`, `TIMESTAMP`, `MONEY`, `INTEGER`, `REAL`, `ASCII`, `UNKNOWN`...) |
| `Tags/String` | `$numeric`, `$integer`, `$text`, `$ascii`, `$key`, `$date`, `$timestamp`... |

## Types de symboles (premier octet)
`1` entier 4 octets · `2` double 8 octets · `4` texte terminé par un nul · `5` entier + texte (dual) · `6` double + texte (dual).

## Typage cible (Delta)
| Indices dans l'en-tête | Type Delta |
|---|---|
| `$date` ou `NumberFormat` `DATE` | `date` (valeur = jours depuis le 1899-12-30) |
| `$timestamp` ou `TIMESTAMP` | `timestamp` (partie entière = jours, partie décimale = fraction de jour) |
| `$integer` | `bigint` |
| `$numeric` sans `$integer` | `double` ou `decimal` (`decimal` pour les montants `MONEY`) |
| `$text` / `$ascii` | `string` |
| Dual (types 5 et 6) | choisir : nombre, texte, ou deux colonnes ; le documenter |

## Lire un QVD
- Schéma seul, sans dépendance : `python3 tools/qvd_header.py fichier.qvd`.
- Données avec PyQvd (`pip install pyqvd`) :
  ```python
  from pyqvd import QvdTable
  tbl = QvdTable.from_qvd("Files/qvd/Orders.qvd")
  pdf = tbl.to_pandas()
  ```
  Vérifier l'API de la version installée. Pour les gros fichiers, lire par morceaux si la version le permet.
- Dans un notebook Fabric : convertir en DataFrame Spark avec un schéma explicite, puis `df.write.format("delta").mode("overwrite").saveAsTable("raw.<table>")`.

## Pièges
- Les dates arrivent comme des nombres : toujours les convertir explicitement.
- Un QVD peut avoir été écrit par une version récente de Qlik Sense avec des variantes d'en-tête : lire l'en-tête avant de supposer un format.
- Un QVD produit par `STORE` d'une table issue de jointures n'a plus de lien avec ses sources : retrouver la logique dans le script.
