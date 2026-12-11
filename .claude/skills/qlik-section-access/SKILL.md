---
name: qlik-section-access
description: Repérer et analyser la sécurité Qlik (section access, réduction de données, OMIT) et proposer son équivalent Power BI (RLS, OLS). Toute proposition doit être validée par un humain.
---

# Section access vers RLS / OLS

## Repérer
- Dans le script : bloc `Section Access;` ... `Section Application;`.
- Table de sécurité avec un champ `ACCESS` (`ADMIN`, `USER`) et un champ d'identité : `USERID`, `NTNAME`, et sur Qlik Cloud `USER.EMAIL` ou `USERID` (subject).
- Champs de réduction : champs en majuscules présents à la fois dans la table de sécurité et dans le modèle.
- `OMIT` : champs masqués pour certains utilisateurs.
- Paramètres de l'app : réduction stricte (strict exclusion), qui refuse l'accès si aucune valeur ne correspond.

## Correspondances
| Qlik | Power BI |
|---|---|
| Ligne de sécurité utilisateur → valeur de champ | Table de sécurité dans le Lakehouse + rôle RLS filtrant avec `USERPRINCIPALNAME()` |
| Champ de réduction | Relation de la table de sécurité vers la dimension, ou filtre DAX dans le rôle |
| Valeur `*` (toutes les valeurs listées) | Pas d'équivalent direct : traduire explicitement (rôle sans filtre ou liste complète) |
| `OMIT` | Sécurité au niveau objet (OLS) sur la colonne |
| `ADMIN` | Membre sans filtre (rôle dédié) ou administrateur du workspace |
| Réduction stricte | Comportement par défaut de RLS : aucune ligne si aucune correspondance |

## Règles
- Ne jamais activer de rôle RLS sans validation humaine : écrire la proposition dans `rls-proposal.md` (lab 04).
- Les identités Qlik (domaine\compte) doivent être converties en UPN Entra ID : la table de correspondance vient du métier, pas de l'agent.
- Tester chaque rôle avec « Afficher en tant que » avant livraison.
