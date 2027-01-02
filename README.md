<img src="docs/images/logo.png" alt="Logo d'Outrevoix" width="160">

# Outrevoix : jeu contemplatif VR (EVA)

Jeu contemplatif en 4 scènes (temple terre, la cité, la lune, temple air) pour casque autonome type Meta Quest 2, sur une zone de 15 m × 8 m.

## Installation

```sh
git lfs install
git clone https://github.com/Ugravis/eva-game-contemplatif.git
```

Projet Unity : `unity/jeu-contemplatif-eva` (Unity 6000.3.23f1).

## Arborescence

- `scenes/` : sources Blender, scripts et captures
- `unity/` : projet Unity
- `site/` : site du jeu, outrevoix.ulysse.host ([README](site/README.md))
- `panel/` : panneau qui montre en direct la partie du joueur ([README](panel/README.md))
- `archive/` : fichiers d'avant la reprise
- `docs/images/` : logo
- `docs/SCENES_3D.md` : demandes et décisions sur les scènes 3D et Unity
- `docs/LORE.md` : l'histoire du jeu, en bref
- `docs/narration/` : histoire, sons, musique et interactions (`global.md`, puis un fichier par scène)

Conventions : [CONTRIBUTING.md](CONTRIBUTING.md).
