# De SQL Server au rapport : Qlik et Fabric

Le même scénario dans les deux architectures. Chaque étape Qlik a son équivalent Fabric :
- les QVD propriétaires deviennent des tables Delta ouvertes dans OneLake ;
- l'application de restitution Qlik se scinde en deux items distincts : un modèle sémantique et un rapport Power BI.

## Flux Qlik (aujourd'hui)

```mermaid
flowchart LR
    A[(SQL Server<br/>tables relationnelles)] --> B[App d'extraction .qvf<br/>SQL SELECT puis STORE]
    B --> C[[Fichiers QVD<br/>une table par fichier,<br/>format propriétaire]]
    C --> D[App de restitution .qvf<br/>LOAD des QVD,<br/>modèle associatif]
    D --> E[Feuilles Qlik<br/>dans le même .qvf]
```

Séparer extraction et restitution permet à plusieurs applications de réutiliser les mêmes QVD sans réinterroger SQL Server. Le rapport n'est pas un fichier à part : il est dans le même `.qvf` que le modèle.

## Flux Fabric (cible)

```mermaid
flowchart LR
    A[(SQL Server<br/>inchangé)] --> B[Notebook<br/>dans cet atelier]
    B --> C[[Lakehouse OneLake<br/>tables Delta, format ouvert]]
    C --> D[Modèle sémantique<br/>Direct Lake, mesures DAX]
    D --> E[Rapport Power BI<br/>item distinct du modèle]
```

Dans un projet réel, l'ingestion peut aussi passer par Mirroring, un pipeline ou un Dataflow Gen2. L'atelier utilise des notebooks et des fichiers Delta (lab 03).

## Correspondance étape par étape

| Étape | Qlik | Fabric |
|---|---|---|
| Source | SQL Server | SQL Server |
| Extraction / ingestion | App d'extraction (.qvf) | Notebook (ou Mirroring, pipeline) |
| Stockage | Fichiers QVD | Tables Delta dans un Lakehouse |
| Modèle | App de restitution (.qvf), modèle associatif | Modèle sémantique Direct Lake |
| Restitution | Feuilles du .qvf | Rapport Power BI (PBIR) |

## Ce qui change avec la migration

- **Stockage** : le QVD, propriétaire et lisible seulement par Qlik, laisse la place à des tables Delta (Parquet) que tous les moteurs Fabric lisent.
- **Modèle** : en Direct Lake, le modèle lit les colonnes depuis les tables Delta à la demande, sans rechargement par import.
- **Restitution** : le rapport est séparé du modèle, ce qui permet à plusieurs rapports de partager un même modèle sémantique.
- **Logique** : le script Qlik (LOAD, APPLYMAP, CONCATENATE) devient des notebooks, et les expressions et le Set Analysis deviennent du DAX.
