# Panneau du joueur

Montre sur un PC l'écran du joueur et ses données en direct. Affichage seul : rien n'est envoyé au casque.

1. Brancher le casque en USB (débogage autorisé), ou mettre le PC et le casque sur le même Wi-Fi.
2. Double-cliquer sur `lancer.command`. Le serveur, l'image du casque (`scrcpy`) et la page s'ouvrent.
3. Dans la page, touche **C** : choisir la fenêtre du casque.

À la main : `node serveur.mjs`, puis http://localhost:4780. Prérequis : Node 20, et `brew install scrcpy android-platform-tools` pour l'image.

| Touche | Effet |
|---|---|
| 1, 2, 3 | Observatoire, Projection, Tapisserie |
| C | Choisir la fenêtre à montrer |
| F | Plein écran |

Sans joueur, la page passe en veille. Chaque partie est gardée dans `voyages/` (hors de git) et peut être rejouée : `?rejouer=fichier.jsonl&vitesse=30`. Ports : 4780 (page), 47800 TCP et UDP (jeu).
