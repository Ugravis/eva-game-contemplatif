# Site d'Outrevoix

Sept pages, sans bibliothèque ni traceur. Node 20 ou plus suffit.

```bash
cd site
CLE_MODERATION="une-cle-longue" node serveur.mjs   # http://localhost:4790
```

Le serveur construit les pages à chaque démarrage (`node construire.mjs` pour construire seulement). `sortie/` n'est jamais à modifier à la main.

| Élément | Où |
|---|---|
| Textes des pages | `pages/*.html`, avec titre et description sur la première ligne |
| En-tête, pied de page, ordre des pages | `construire.mjs` |
| Style, comportement | `public/site.css`, `public/site.js` |
| Textes des lieux à 360° | `public/site.js`, tableau `L` |
| Voix des joueurs | `donnees/voix.json`, jamais dans git. À sauvegarder |

## Les voix des joueurs
Un message n'apparaît qu'après relecture sur `/moderation`, avec la clé. Sans clé de 12 caractères au moins, la relecture est coupée. Les remarques privées n'apparaissent que là.

## Refaire les images à 360°
1. Dans Unity : menu « EVA », « Panoramas pour le site ».
2. `python3 outils/panoramas.py`, puis `FORUM=chemin/Forum.ttf python3 outils/vues.py` pour l'accueil et l'image de partage.

## Mettre en ligne
```bash
docker build -t outrevoix site
docker run -d --restart unless-stopped -p 4790:4790 -e CLE_MODERATION="une-cle-longue" -v outrevoix:/donnees outrevoix
```
Les images et les sons sont dans Git LFS : faire `git lfs pull` avant la construction. Placer ensuite un proxy HTTPS devant le port 4790. L'image suppose ce proxy (`DERRIERE_PROXY=1`) : la limite d'envois par visiteur lit l'adresse qu'il transmet.
