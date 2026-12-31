# Contribuer

## Branches (gitflow)

| Branche | Part de | Fusionne dans | Rôle |
|---|---|---|---|
| `main` | | | versions livrées, taguées `vX.Y.Z` |
| `develop` | `main` | | intégration, branche par défaut |
| `feature/<nom>` | `develop` | `develop` | nouveauté |
| `release/<x.y.z>` | `develop` | `main` et `develop` | préparation d'une version |
| `hotfix/<nom>` | `main` | `main` et `develop` | correctif urgent |

Pas de commit direct sur `main` ni `develop` : passer par une pull request.

## Commits (Conventional Commits)

`type(portée): description`

- Types : `feat`, `fix`, `perf`, `refactor`, `docs`, `chore`, `test`, `build`, `revert`.
- Portées : `scene1`, `scene2`, `scene3`, `scene4`, `commun`, `unity`, `git`.
- Rupture : `!` après la portée, ou `BREAKING CHANGE:` en pied de message.

Exemple : `perf(scene2): fusionne les meshes de la place`

## Binaires

Les `.blend`, textures, modèles et lightmaps passent par Git LFS : `git lfs install` avant de cloner.
Ils ne se fusionnent pas : une seule personne à la fois sur un même fichier.
