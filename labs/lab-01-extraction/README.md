# Lab 01 : Extraction

**Agent** : `qlik-extractor` · **Skills** : `qlik-qvf-extraction`, `qlik-qvd-format`
**Entrée** : `source/qvf/<app>.qvf`, `source/qvd/*.qvd` (optionnel)
**Sortie** : `work/<app>/01-extraction/`

## Objectif
Transformer l'application Qlik et ses QVD en fichiers texte lisibles par les labs suivants.

## À faire
1. Extraire les métadonnées (script, mesures, dimensions, feuilles) :
   `python3 tools/extract_qvf.py source/qvf/<app>.qvf work/<app>/01-extraction`
2. Parcours B (QVF seul) : `python3 tools/qvf_to_parquet.py source/qvf/<app>.qvf work/<app>/01-extraction/data` (voir plus bas).
3. Parcours A (QVD d'origine) : `python3 tools/qvd_header.py source/qvd/*.qvd > work/<app>/01-extraction/qvd-schemas.json`.
4. Compléter `source/schemas/<app>.tables.json` s'il n'existe pas, à partir du script et de `data/_schema.json` (copie dans `work/`, jamais dans `source/`).

## Données : deux parcours
- **Parcours A, QVD d'origine** (projet réel) : déposer les QVD dans `source/qvd/` et lire leur schéma avec `tools/qvd_header.py`. Le lab 03 traduira alors tout le script Qlik.
- **Parcours B, QVF seul** (atelier) : reconstruire les données du modèle depuis le QVF, comme ci-dessous.

### Parcours B : extraire les données du QVF
Le QVF ne contient pas les fichiers QVD (`qvd_header.py` ne fonctionne pas dessus), mais il contient les **données du modèle**. On les reconstruit sans Qlik :
```
python3 tools/qvf_to_parquet.py source/qvf/<app>.qvf work/<app>/01-extraction/data
```
- Une table du modèle = un fichier `.parquet` (et `.csv`), plus `_schema.json` (champs, types déduits, valeurs distinctes, NULL).
- Ce sont les tables **après** le script Qlik : jointures faites, champs calculés, dates décalées.
- Décodeur écrit pour l'atelier par rétro-ingénierie : **contrôler** les nombres de lignes et un total connu avant de continuer.
  Contrôle sur l'exemple : `Orders` = 2155 lignes, 830 `OrderID` distincts, somme de `SalesAmount` = 1 265 793,04.

Avec un accès Qlik, deux alternatives officielles : `qlik app unbuild` (métadonnées) et `tools/qlik/export_qvf_tables.qvs` (données, par `BINARY` + `STORE`).

## Résultat attendu
```
01-extraction/
  script.qvs            script de chargement
  measures.json         mesures de bibliothèque
  dimensions.json       dimensions de bibliothèque
  variables.json
  sheets/*.json         une feuille par fichier, objets enfants inclus
  masterobjects/*.
  data/*.parquet        une table du modèle par fichier (+ .csv)
  data/_schema.json     champs, types déduits, cardinalités
  qvd-schemas.json      schéma de chaque QVD (si QVD fournis)
  STATUS.md
```

## Comprendre le schéma d'un QVD

Même sans QVD dans l'atelier, ce format est à connaître : c'est celui des fichiers d'une architecture Qlik réelle, et le modèle stocké dans le QVF suit le même principe (valeurs distinctes + index compactés en bits).

Un QVD contient **une seule table**, en trois parties consécutives :

```
+------------------------------+
| En-tête XML (UTF-8)          |  <QvdTableHeader> ... </QvdTableHeader>, puis CRLF et un octet nul
+------------------------------+
| Tables de symboles           |  valeurs distinctes de chaque champ, champ après champ
+------------------------------+
| Table d'index (lignes)       |  une ligne = des index de symboles compactés en bits
+------------------------------+
```

**L'en-tête XML** est la seule partie lisible directement. C'est lui qui donne le schéma :

| Élément | Signification |
|---|---|
| `TableName` | Nom de la table au moment du `STORE` |
| `NoOfRecords` | Nombre de lignes |
| `RecordByteSize` | Taille d'une ligne dans la table d'index, en octets |
| `Offset`, `Length` (racine) | Position et taille de la table d'index après l'en-tête |
| `Fields/QvdFieldHeader` | Un bloc par champ : |
| ↳ `FieldName` | Nom du champ |
| ↳ `NoOfSymbols` | Nombre de valeurs distinctes |
| ↳ `Offset`, `Length` | Position et taille de ses symboles |
| ↳ `BitOffset`, `BitWidth` | Où lire l'index du champ dans une ligne, et sur combien de bits |
| ↳ `Bias` | Décalage ajouté à l'index lu (une valeur négative permet de coder les NULL) |
| ↳ `NumberFormat/Type` | Format d'affichage : `DATE`, `TIMESTAMP`, `MONEY`, `INTEGER`, `REAL`, `ASCII`, `UNKNOWN`... |
| ↳ `Tags` | Marqueurs Qlik : `$numeric`, `$integer`, `$text`, `$ascii`, `$key`, `$date`, `$timestamp` |

**Les symboles** commencent chacun par un octet de type :

| Octet | Type | Contenu |
|---|---|---|
| `1` | entier | 4 octets |
| `2` | flottant | 8 octets (double) |
| `4` | texte | chaîne terminée par un octet nul |
| `5` | dual entier | 4 octets + texte |
| `6` | dual flottant | 8 octets + texte |

**Conséquences pour la migration**
- Une date est un nombre (jours depuis le 30/12/1899) ; le type vient de `NumberFormat` et des `Tags`, pas du stockage. À convertir explicitement en `date` ou `timestamp`.
- Les valeurs **duales** (nombre + texte) n'ont pas d'équivalent en Delta : choisir la partie à garder, ou créer deux colonnes.
- `NoOfSymbols` donne la cardinalité de chaque colonne sans lire les données : utile pour repérer les clés et dimensionner le modèle.

Référence : documentation Qlik « Working with QVD files » et documentation de la bibliothèque PyQvd (format QVD).

## Charger les données dans Fabric

Avant d'exécuter le lab 03, charger les fichiers `.parquet` et le manifeste
`_schema.json` de `work/app/01-extraction/data/` dans le Lakehouse Fabric
`lh_qlik_migration`, au chemin **`Files/qlik_extract/app/`**.
Conserver les noms des fichiers, notamment `_schema.json` ; les fichiers CSV
et les autres JSON d'extraction ne sont pas nécessaires à cette étape.
Attacher ce Lakehouse par défaut aux notebooks du lab 03.
