# Propositions : journal de création

Toutes les propositions sont conservées, retenues ou non. Un nouveau tour va dans un nouveau dossier ; un ancien n'est jamais écrasé.

| Date | Sujet | Dossier | Script | Propositions | Choix |
|---|---|---|---|---|---|
| 31/12/2026 | Téléporteurs | racine (`0_Comparatif.jpg` à `5_Eclipse.jpg`) | `propositions_teleporteurs.py` | Faille, Métier, Passeurs, Corolle, Éclipse | en attente |
| 01/01/2027 | Personnages, tour 1 | `personnages_bulles/` | `propositions_styles.py` | A papier découpé, B estampe, C fresque vivante, D théâtre d'ombres, E facettes, F peinture | C et E plaisent, à pousser vers « là sans être là » |
| 01/01/2027 | Bulles, tour 1 | `personnages_bulles/` | `propositions_styles.py` | 0 actuelle, 1 cartouche, 2 médaillon, 3 fil, 4 étiquette, 5 arc | 1 plaît, mais ne montre pas ce qu'elle désigne |
| 01/01/2027 | Personnages, tour 2 | `tour_2/Presence_*.jpg` | `propositions_presence.py` | G fresque effacée, H fresque en éclats, I vitrail, J inachevé, K pigments, L rémanence, M fenêtre, N tissage | **J et N gardés**. Écartés : H (triangles avec contours), M, G (moins beau que C) |
| 01/01/2027 | Bulles, tour 2 | `tour_2/Bulles.jpg` | `propositions_interface.py` | 1a fil, 1b pointe, 1c équerres, 1d faisceau, 6 anneau gravé, 7 fanion, 8 fil tendu, 9 contour | **1a, sans le cercle**, avec une vraie icône de main |
| 01/01/2027 | Interface, tour 2 | `tour_2/Interface_*.jpg` | `propositions_interface.py` | 1 cartouche, 2 anneau, 3 tenture, 4 fil | 1 plaît, mais trop kitsch ; autres pistes demandées |
| 01/01/2027 | Personnages, tour 3 | `tour_3/Presence_*.jpg` | `propositions_presence_3.py` | J et N, plus O peint puis tissé, P broderie, Q aquarelle, R pastel, S voile, T reflet, U lattes, V facettes manquantes | **T Reflet retenu**, fait dans le jeu (`EVA/Habitant`) |
| 01/01/2027 | Bulle 1a, neuf gestes | `tour_3/Bulle_1a_gestes.jpg` | `propositions_interface_3.py` | icône par geste : poser, appuyer, pincer, prendre, tourner, lire, regarder, se placer | icônes gardées, dans le style de l'interface 22 |
| 01/01/2027 | Interface, tour 3 | `tour_3/Interface_*.jpg` | `propositions_interface_3.py` | 5 épuré, 6 suspendu, 7 carnet, 8 strates, 9 clair, 10 signes | 9 plaît, mais trop simple et trop sage. Écartés : 6, 7, 8, 10 |
| 01/01/2027 | Interface, tour 4 | `tour_4/Interface_*.jpg` | `propositions_interface_4.py` | 11 reflet, 12 nacre, 13 crépuscule, 14 arche, 15 disque, 16 bicolore | écartées : trop modernes pour un jeu fantastique et SF |
| 01/01/2027 | Interface, tour 5 | `tour_5/Interface_*.jpg` | `propositions_interface_5.py` | 17 dalle, 18 cristal, 19 faille, 20 fresque, 21 bronze, 22 astres | **22 Astres retenue**, avec des bords nets pour les dialogues et la bulle, sans orbite autour de l'icône. Faite dans le jeu (`interface_astres.py`) |
| 01/01/2027 | Nom et icône du jeu, tour 1 | `noms_icones_1/` | `propositions_icones.py` | A Avant l'écho, B La Quatrième Note, C Naëm, D Il y a quelqu'un ?, E Le Cercle ouvert, F Ceux qui écoutent | **icône F retenue** ; noms écartés, trop littéraux |
| 01/01/2027 | Nom du jeu, tours 2 et 3 | sans image | aucun | Tour 2 : On t'attendait, La Longue Écoute, L'Étoile qui parlait, Le Peuple de l'appel, Mille ans d'écoute, Une seule voix. Tour 3 : Ressac, Orée, Outrevoix, Anacrouse, Amarante, Unisson | tour 2 écarté, trop littéral ; **Outrevoix retenu** |

- `fonds/` : vues du jeu utilisées comme décor des planches.
- `polices/` : Marcellus, Jost, Caveat, Philosopher, Almendra, Forum et Alegreya (licence OFL), icônes Phosphor (licence MIT). Licences fournies à côté.
- Les scripts sont dans `scenes/_commun/scripts/`. Le tour 1 se refait avec `python3 propositions_styles.py ../propositions/fonds/place.jpg ../propositions/fonds/pupitre.jpg`.
