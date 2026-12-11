# Formats de fichiers Qlik — référence pour la migration Qlik vers Fabric / Power BI

> Document de connaissance pour le projet de migration. Les points marqués **[à vérifier]** n'ont pas été confirmés par une source officielle.
> Dernière mise à jour : 2026-12-09

---

## 1. Vue d'ensemble

| Extension | Nom | Catégorie | Produit | Lisible hors Qlik | Contenu |
|---|---|---|---|---|---|
| `.qvw` | QlikView Worksheet / Document | Application | QlikView (historique) | Non (propriétaire) | Script + modèle de données en mémoire + interface (feuilles, objets, variables, macros) |
| `.qvf` | Qlik View File (app) | Application | Qlik Sense, Qlik Cloud, QlikView ≥ 12.70 | Non (propriétaire) | Script + modèle de données + interface |
| `.qvd` | QlikView Data | Données | QlikView, Qlik Sense, Qlik Cloud | Oui, via parseurs open source | Une seule table, stockage dictionnarisé |
| `.qvx` | QlikView data eXchange | Données | Connecteurs, ETL tiers | Oui (format ouvert et documenté) | Une seule table, en-tête XML + données |
| `.qvs` | Script externe | Code | Tous | Oui (texte brut) | Script de chargement inclus par `$(Include=...)` **[à vérifier]** |
| `.json` | Métadonnées sérialisées | Métadonnées | Qlik Sense / Cloud | Oui | App décomposée, thèmes, extensions **[à vérifier]** |

---

## 2. Fichiers d'application

### 2.1 `.qvw` — application QlikView historique

- Format historique des applications QlikView, autrefois appelées « documents ».
- Contient le script de chargement, le modèle de données associatif déjà chargé et toute la couche visuelle : feuilles, objets, variables, expressions, déclencheurs, actions, macros.
- Format propriétaire, non lisible dans un éditeur de texte.
- QlikView permet de choisir le niveau de compression du QVW : aucune, moyenne ou élevée.

### 2.2 `.qvf` — application Qlik Sense / Qlik Cloud (et QlikView récent)

- Format actuel des applications Qlik Cloud Analytics, Qlik Sense et QlikView.
- Introduit dans QlikView en mai 2021, puis devenu le format par défaut des nouveaux documents à partir de QlikView 12.70 (mai 2022). Le QVW reste supporté et demeure le format de stockage des QVW existants.
- Raison avancée par Qlik : avoir un format commun à QlikView et Qlik Sense pour faciliter l'intégration avec Qlik Cloud.
- **Point d'attention :** un QVF QlikView et un QVF Qlik Sense ne sont **pas** compatibles entre eux.
- Format propriétaire, non lisible dans un éditeur de texte.
- Emplacement local de Qlik Sense Desktop : `C:\Users\<user>\Documents\Qlik\Sense\Apps`.

### 2.3 Conversion QVW → QVF (Qlik Sense)

- Méthode simple : glisser-déposer le QVW dans Qlik Sense Desktop. L'opération **n'est pas réversible**, il faut garder une copie du QVW.
- **Limite majeure :** seuls le script et les données sont convertis. Les objets de feuille, variables, expressions, déclencheurs, actions et macros ne sont **pas** repris.
- Outil plus complet : le convertisseur QlikView vers Qlik Sense du Dev Hub, avec Qlik Sense Desktop comme prérequis.
- Un document QlikView qui utilise la **section access** ne peut pas être importé directement dans Qlik Sense. Il faut le convertir à la main.
- Certaines variables propres à QlikView ne sont pas exportées.

**Conséquence pour la migration :** la conversion QVW → QVF ne sert à rien comme étape intermédiaire vers Power BI. Mieux vaut extraire directement le script et les expressions depuis la source.

---

## 3. Fichiers de données

### 3.1 `.qvd` — QlikView Data

C'est le format pivot des architectures Qlik, généralement organisé en couches : extraction (QVD bruts), transformation (QVD transformés), puis applications.

**Structure** : une seule table par fichier, en trois parties.
1. **En-tête XML** en UTF-8 (`<QvxTableHeader>` / `<QvdTableHeader>`) : nombre d'enregistrements, noms et types des champs, offsets et longueurs des blocs binaires, format numérique et tags (`$numeric`, `$text`, `$key`...). L'en-tête est séparé du binaire par CRLF suivi d'un octet nul.
2. **Tables de symboles** (format « byte-stuffed ») : les valeurs distinctes de chaque champ, stockées par colonne.
3. **Table d'index / données** (format « bit-stuffed ») : les enregistrements, sous forme de références vers les symboles.

Ce stockage dictionnarisé et en colonnes est proche, sur le principe, de VertiPaq ou de l'encodage dictionnaire de Parquet.

**Types de données :** en mémoire, un QVD ne connaît que quelques types physiques. Une date, par exemple, est stockée comme un nombre et interprétée comme une date au chargement.

**Création :**
- instruction `STORE <table> INTO <fichier>.qvd (qvd);` dans le script ;
- préfixe `BUFFER` devant un `LOAD` ou `SELECT`, qui crée automatiquement un QVD de cache.

**Lecture :**
- La lecture est en général 10 à 100 fois plus rapide qu'avec d'autres sources.
- Deux modes : standard et **optimisé**. Le mode optimisé se perd notamment avec une clause `WHERE` qui force la décompression (sauf `WHERE Exists()` à un seul paramètre **[à vérifier]**), avec un `Map` sur un champ chargé, ou avec des transformations de champs.
- Des fonctions de script (`QvdCreateTime`, `QvdNoOfRecords`, `QvdNoOfFields`, `QvdFieldName`, `QvdTableName`) lisent l'en-tête XML.

**Compatibilité :** les QVD générés par QlikView se lisent dans Qlik Sense. L'inverse n'a historiquement pas toujours été vrai.

**Lecture hors Qlik (clé pour Fabric) :**
- Officiellement, seuls QlikView et Qlik Sense lisent et écrivent les QVD.
- En pratique, des bibliothèques open source les parsent sans installation Qlik :
  - Python : **PyQvd** (`pip install pyqvd`) ;
  - Rust : **openqvd** (lecteur/écrivain « clean-room »).
- Qlik peut maintenant écrire directement en formats ouverts : `STORE ... INTO ... (parquet)`, ainsi que CSV et TXT.

### 3.2 `.qvx` — QlikView data eXchange

- Format **ouvert et documenté** (QVX SDK), conçu pour faire entrer des données externes dans Qlik à haute performance.
- Structure : en-tête XML `QvxTableHeader` en UTF-8, un octet nul après `</QvxTableHeader>`, puis les données au format décrit par l'en-tête.
- Une seule table par fichier.
- Différence avec le QVD : le QVD est propre à Qlik et optimisé pour réduire les transformations internes, alors que le QVX est ouvert et demande des transformations à l'import.
- Usages : sortie de connecteurs personnalisés (QVX SDK), export depuis des ETL tiers comme Alteryx (lecture/écriture depuis la version 10.0), FME ou Informatica.
- Types QVX : `QVX_TEXT`, `QVX_SIGNED_INTEGER`, `QVX_UNSIGNED_INTEGER`, `QVX_IEEE_REAL`, `QVX_PACKED_BCD`, `QVX_BLOB`...

---

## 4. Fichiers texte et métadonnées **[à vérifier]**

### 4.1 `.qvs` — script externe
- Texte brut contenant du script de chargement Qlik.
- Inclus dans une app via `$(Include=lib://.../fichier.qvs)` ou `$(Must_Include=...)`. La variante `Must_Include` produit une erreur si le fichier est absent.
- Se versionne facilement dans Git. C'est souvent là que vit la logique ETL partagée.

### 4.2 `.json`
Cas fréquents :
- **Décomposition d'une app Qlik Sense / Cloud** avec `qlik app unbuild` (qlik-cli) ou des outils de sérialisation de l'Engine API (par exemple serializeapp). On obtient des fichiers séparés : script, variables, mesures et dimensions de la bibliothèque, feuilles, objets visuels avec leurs expressions. `qlik app build` fait l'opération inverse.
- **Thèmes** Qlik Sense (`theme.json`).
- **Extensions** : descripteur `.qext` au format JSON, plus le code JS.

C'est **la source la plus exploitable** pour inventorier automatiquement les expressions (Set Analysis, agrégations) à traduire en DAX, et la structure des feuilles à reconstruire en rapports Power BI.

### 4.3 Autres extensions possibles
- `.qvpx`, `.qvpr`, `.qvo`... : non documentées ici, à qualifier au cas par cas si elles apparaissent dans le périmètre.

---

## 5. Correspondance avec la cible Fabric / Power BI

| Artefact Qlik | Cible Fabric / Power BI | Approche |
|---|---|---|
| QVD (couches extract / transform) | Lakehouse (tables Delta) | Notebook Python avec PyQvd → Delta, ou régénération en Parquet via `STORE ... (parquet)` côté Qlik puis ingestion |
| QVX | Lakehouse | Parsing de l'en-tête XML et des données, ou export direct depuis l'ETL source vers un format ouvert |
| Script de chargement (`.qvs`, ou extrait du QVF/QVW) | Pipelines, notebooks Spark, Dataflow Gen2 | Traduction assistée par l'IA (LOAD / SELECT / RESIDENT / APPLYMAP / CONCATENATE...) |
| Modèle associatif (QVF/QVW) | Modèle sémantique (Direct Lake / Import) | Repasser en schéma en étoile ; traiter les clés synthétiques et les tables liées |
| Expressions (mesures, Set Analysis) | Mesures DAX | Inventaire depuis le JSON (unbuild), puis traduction assistée et contrôle |
| Feuilles / objets | Rapports Power BI | Reconstruction ; le JSON (unbuild) fournit la structure |
| Section access | RLS / OLS du modèle sémantique | Reconception, pas de conversion directe |

### Points de vigilance
- Le **QVF n'est pas lisible directement** : il faut passer par l'Engine API, qlik-cli ou Qlik Sense pour extraire son contenu.
- **QVW → QVF** n'apporte rien pour aller vers Power BI : les objets visuels, variables et macros sont perdus.
- **Types dans les QVD :** les dates et horodatages sont des nombres avec un format d'affichage. Il faut les retyper explicitement lors de l'écriture en Delta.
- **Valeurs duales** (texte + nombre) dans Qlik : pas d'équivalent direct en Delta, il faut choisir une représentation.
- **Modèle associatif vs relationnel :** les clés synthétiques et les boucles de Qlik doivent être résolues dans le modèle Power BI.

---

## 6. Sources

- Qlik Help — Working with QVD files (Qlik Cloud) : https://help.qlik.com/en-US/cloud-services/Subsystems/Hub/Content/Sense_Hub/Scripting/work-with-QVD-files.htm
- Qlik Help — QVD files (Qlik Cloud scripting) : https://help.qlik.com/en-US/cloud-services/Subsystems/Hub/Content/Sense_Hub/Scripting/QVD-files-scripting.htm
- Qlik Help — QVD files (QlikView May 2024) : https://help.qlik.com/en-US/qlikview/May2024/Subsystems/Client/Content/QV_QlikView/QVD_files.htm
- Qlik Help — QVX file format (QlikView for developers) : https://help.qlik.com/en-US/qlikview-developer/September2025/Subsystems/QVXSDKAPI/Content/QV_QVXSDKAPI/QlikView%20QVX%20File%20Format/QVX-file-format1.htm
- Qlik Help — Manually converting a QlikView document into a Qlik Sense application : https://help.qlik.com/nl-NL/sense/November2026/Subsystems/Hub/Content/Sense_Hub/LoadData/manually-create-app-from-document.htm
- Qlik Community — Handling of .qvw and .qvf files in QlikView 12.70 : https://community.qlik.com/t5/Official-Support-Articles/Handling-of-qwv-and-qvf-files-in-QlikView-12-70-May-2022/ta-p/1993913
- Qlik Community — Difference qvf and qvw : https://community.qlik.com/t5/QlikView-App-Dev/Difference-qvf-and-qvw/td-p/2030263
- Qlik Community — Types of file available in Qlik : https://community.qlik.com/t5/App-Development/Types-of-file-available-in-Qlik/td-p/2538620
- Qlik Community — qvf file size is half of qvw : https://community.qlik.com/message/781573
- Qlik Community — App migration QlikView → Qlik Sense : https://community.qlik.com/t5/Design/App-migration-QlikView-Qlik-Sense/ba-p/1468671
- PyQvd — QVD File Format : https://pyqvd.readthedocs.io/stable/guide/qvd-file-format.html
- openqvd (Rust) : https://docs.rs/crate/openqvd/1.2.0
- Alteryx — QlikView QVX File Format : https://help.alteryx.com/designer/current/en/file-types-support/qlikview-qvx-file-format.html
- FME — QVX Writer : https://docs.safe.com/fme/html/FME-Form-Documentation/FME-ReadersWriters/qvx/qvx.htm
