# Demandes et décisions

Synthèse des demandes d'Ulysse, à appliquer aussi aux prochaines scènes. À mettre à jour à chaque nouvelle demande.
En cas de contradiction avec `CLAUDE.md`, la demande la plus récente (ici) l'emporte.

## Règles pour toutes les scènes

### Direction artistique
- Technologie de la civilisation : **tons violets** (remplace le vert de `CLAUDE.md`). À utiliser avec retenue.
- Garder l'esprit de la scène d'origine : l'améliorer, ne pas en changer le style.
- Comprendre que ce n'est pas notre civilisation par un élément fort (ex. le grand anneau), sans rendre le reste méconnaissable.
- Statues et silhouettes : proportions humaines.
- Un seul point fort par vue. Éviter l'accumulation de lumières et de circuits.
- Viser le grandiose : le décor peut être bien plus grand que la zone de déplacement.
- Aucune référence à une œuvre existante, y compris dans les noms (scènes, dossiers, fichiers, objets, textures). Les scènes 2 et 3 s'appellent « La cité » et « La lune ».

### Joueur et espace
- 1 seul joueur. Zone physique : 15 × 8 m.
- Limites de la zone suggérées par le décor (eau, rebord, ruines), pas par un mur visible.
- Le joueur peut être n'importe où dans la salle réelle : un téléporteur ne s'active que s'il est sur la dalle, et l'arrivée correspond au même point réel.
- Un grand espace ne doit pas paraître vide : le peupler (statues, mobilier, plans successifs) sans réduire sa taille ni ajouter de circuits.
- Zone du joueur assez remplie, passages libres. Détailler en priorité ce qui est important et proche : un objet proche doit se comprendre au premier regard.
- Toujours plus de détails et de choses à voir autour du joueur (demandé le 31/12/2026).
- Les deux espaces d'une même scène doivent être reliés visuellement par un chemin.

### Téléporteurs (design commun à toutes les scènes)
- **Majeur** : passer d'une scène à la suivante. Imposant.
- **Mineur** : passer d'un endroit à l'autre dans une même scène, aller et retour. Discret.
- Jamais au centre : c'est un moyen de passage, pas le sujet.
- Modèles : `scenes/_commun/teleporteurs.blend`.

### Modélisation
- Pas de textures avant validation de la modélisation, seulement des couleurs.
- Ne pas modéliser ce qui relève de la texture (gravures, joints, inscriptions, boutons, contenu d'écran, fresques).
- Ciel et lointain en image 360, pas de coquille 3D. L'ouverture doit être soignée.
- **Performances en priorité** (demandé le 31/12/2026) : 50 000 triangles au maximum par scène. 70 000 est la limite du casque, pas un objectif : viser bien moins, draw calls compris.
- Fusionner les objets fixes d'un même secteur. Garder à part seulement ce qui bouge ou se répète.
- Personnages et décors lointains en version simplifiée.
- Aucune surface sans épaisseur visible : contrôler les ouvertures depuis l'intérieur et l'extérieur.
- Aucun z-glitch (faces superposées) : passer `controle.py` sur chaque scène.
- Rien ne doit sembler flotter ou reposer sur le vide, sauf si c'est voulu.

### Textures
- Nouvelles textures dans un seul dossier : `scenes/_commun/textures/`. Celles d'origine (`archive/_textures/`) ne servent plus, tout est refait.
- Les scènes 2 à 4 réutilisent les textures `S1_` neutres (pierre, métal, bois) et n'ajoutent que l'indispensable.
- Style peint, sobre, teinté par les couleurs de la modélisation validée.
- Écriture de la civilisation : anneaux ouverts, points et traits. À réutiliser dans toutes les scènes.

### Histoire et interactions
- L'histoire passe par du texte à l'écran et du son.
- Petites interactions facultatives, sans effet sur le gameplay, à des endroits très ciblés (ex. livres cliquables, cristal éclairé par les miroirs). Idées reportées à plus tard, rien à modéliser avant validation.

### Méthode
- Proposer avant une refonte complète.
- Montrer des captures à hauteur de joueur, avec critiques et suggestions.
- Seule la dernière version reste à la racine de la scène, les anciennes vont dans son dossier `archive/`.
- Tout ce qui date d'avant la reprise du projet est dans `archive/` à la racine. Ne rien en utiliser dans le jeu final (noms et textures sous droits possibles).

## Scène 1 : Temple terre

- Caverne plutôt que ciel ouvert.
- Deux zones : le parvis (capsule échouée, découverte du temple) et l'intérieur du temple.
- Capsule : machine humaine de notre époque ou jusqu'à 200 ans dans le futur. Design validé.
- Début du jeu dans la capsule : écrans qui clignotent en erreur, le joueur appuie sur un bouton pour éjecter la porte (à faire dans Unity).
- Le joueur n'est jamais sorti avant l'éjection de la porte : autour de la capsule, seulement des débris éparpillés, rien d'installé.
- Temple proche de l'original (colonnes, fronton en ruine), avec le grand anneau au-dessus, apprécié. Pas de porte ronde.
- Intérieur : garder le jeu de lumière, réduire les circuits, rendre le lieu plus grandiose. Taille de la nef validée.
- Temple à moitié immergé, avec un niveau d'eau qui a varié dans le temps (traces d'anciennes crues sur les murs et colonnes).
- Zone jouable de la nef : pas un rectangle parfait, l'eau la reprend par endroits. Grandes dalles au sol en 3D.
- Modélisation validée pour l'instant, textures faites (v7).
- Barque en ruine : échouée dans une anse, au bord des dalles.
- Dans le temple : un téléporteur majeur vers la scène 2, un mineur pour revenir au parvis.

## Scène 2 : La cité (v5, à valider)

- Demandé : deux espaces joueur. Un balcon d'ingénieur qui surplombe la ville, avec une pièce intérieure et une petite maquette 3D de la ville. L'autre au milieu de la ville, au sol.
- Proposé : ville au couchant, dominée par le grand anneau, entier. La maquette reprend le vrai plan de la scène. La lune visible depuis le balcon (lunette pointée dessus) annonce la scène 3.
- Demandé : la ville est **vivante** (remplace « intacte mais vide »). Des passants au loin, des vaisseaux et voitures volantes dans le ciel. Objets et trajets posés dans Blender, mouvement fait dans Unity.
- Demandé : sur le balcon, une table avec des livres éparpillés, dont un ouvert.
- Demandé : la ville manquait de quelque chose. Ajouté : cascades, aqueduc, château d'eau, observatoire, jardins suspendus, tour des Archives, avenues plantées.
- Demandé : la v2 était trop lourde (68 000 triangles). La v5 en compte 47 400, dont 42 800 affichés au plus.
- Demandé : les immeubles du fond sont des **images plates**. Demandé ensuite : **seulement ceux tout au fond**, la beauté passe avant ce petit gain. Cela concerne 50 immeubles, à plus de 270 m des deux espaces du joueur. Tous les autres restent en 3D.

## Scène 3 : La lune (v3, à valider)

- Proposé : la civilisation est sur la lune. Sa machine, un anneau immense, s'est rompue et a fendu la planète d'origine.
- Proposé : zone 1, esplanade avec silhouettes figées qui regardent la planète. Zone 2, salle de contrôle éventrée, avec la chute racontée en quatre reliefs.
- Demandé : le rai de la machine touche la fissure, qui part de ce point d'impact.
- Demandé : le ciel raconte aussi l'histoire. Proposé : soleil double, géante annelée, monde mort entouré d'une première machine brisée, lune en miettes, arches qui fuient vers une nébuleuse dorée (annonce la scène 4).
- Demandé : ce n'est pas notre système solaire. Grand planétaire à deux soleils et cinq orbites, qui tournera dans Unity.
- Demandé : refuges moins « cheap », véhicule lisible (astromobile), chemin entre les deux espaces, gros cratères à l'écart, piliers posés sur un vrai socle, porte du palais visible des deux côtés.
- Proposé : anneau bien plus cassé (pans tombés dans la plaine, câbles arrachés) et base d'habitation au loin.

## Scène 4 : Temple air (v5, à valider)

- Demandé : le point de vue du premier espace est **au-dessus** du temple, comme dans la version d'origine.
- Demandé : ambiance irréelle, théologique, or et violet (remplace « sans violet »). Hautes montagnes et cascades.
- Demandé : le temple doit se voir depuis **tout** le promontoire, pas seulement depuis le bord. Le grand côté de la zone (15 m) lui fait face, rien de haut devant.
- Demandé : **pas de cascade sur les montagnes**. Seulement des chutes droites dans le vide, depuis les îles suspendues et les canaux de pierre du temple.
- Demandé : on doit comprendre que les silhouettes vont vers l'anneau. Cortège en marche avec lanternes, certaines prosternées, d'autres sur les marches qui montent à l'anneau.
- Demandé : dans le second espace, le joueur avance un peu sur le chemin suspendu au-dessus du vide (un tiers de la surface au maximum). Demandé ensuite : chemin plus long et plus étroit. Il fait 7 m sur 2,8 m, soit 16 % de la zone.
- Demandé : **deux portails finaux** au choix, rentrer chez soi ou rester avec eux. Ils sont **de chaque côté du chemin**, juste avant lui : rentrer à gauche, rester à droite. Le chemin reste libre. Pas d'image dedans : un petit modèle 3D léger y flotte, **sans anneau secondaire autour**. Pour rentrer, la capsule réparée. Pour rester, un quartier de la cité sur son rocher, avec les mêmes immeubles à gradins et les mêmes façades que la scène 2 (pas de flèches : éviter le château de conte). Choix fait par la dalle où se place le joueur, sans bouton.
- Les deux fins sont à écrire et à valider avant toute modélisation. Propositions :
  - **Rentrer, « Le témoin »** : le joueur se réveille dans la capsule, intacte, à son époque. Le hublot donne sur sa ville, de nuit, sous la lune. Un livre de la cité est posé sur le siège voisin. Dehors, un chantier : on dresse un premier anneau de métal. Écran noir au moment où il s'allume.
  - **Rester, « Le dernier socle »** : le joueur traverse la lumière et arrive dans la cité, à l'aube, intacte et habitée. Les silhouettes ont retrouvé leurs couleurs et se tournent vers lui. Au centre de la place, un socle vide. Quand il y monte, la vue recule : il est devenu une statue du cortège, et une nouvelle capsule tombe dans le ciel.

## Repères techniques

- Sortie de la scène 1, donc arrivée de la scène 2 : point réel x = -2,4 m, y = -4,9 m depuis le centre de la salle.
- Sortie de la scène 2, donc arrivée de la scène 3 : x = 2,3 m, y = -4,9 m.
- Sortie de la scène 3, donc arrivée de la scène 4 : x = 2,4 m, y = -4,9 m.
- Fin du jeu (scène 4) : rentrer x = 2,9 m, y = 1,2 m ; rester x = -2,9 m, y = 1,2 m.
- Scènes 2 à 4 générées par `scenes/_commun/scripts/` (relancer un script écrase le `.blend` de la scène).
- Contrôles, à lancer avec `blender -b scene.blend -P script.py` : `controle.py` (z-glitch), `budget.py` (triangles affichés par caméra), `captures.py -- dossier` (captures).
- À animer dans Unity :
  - Scène 2 : `S2_Passant_*` et `S2_Vaisseau_*` suivent les points `S2_Trajet_*`. Les passants sont des plans à tourner vers la caméra.
  - Scène 3 : chaque `S3_Planetaire_Orbite_*` tourne autour de son axe Z local.
  - Scène 4 : `S4_Anneau_Passage_*`, `S4_Ames_*`, et `S4_Flottant_Rentrer` / `S4_Flottant_Rester` (rotation lente, pivot au centre).
  - Scènes 2 et 4 : la texture `Commun_Cascade` défile en V.
- Scène 3 : plan éloigné de la caméra à 3 500 m au moins, sinon le rai est coupé avant la planète.
- Objets fusionnés : `*_Fixe`, `*_Details`, `*_Secteur_*`. Ne pas les modifier à la main, changer le script.
- Scènes 2 et 3 : la propriété `zone` (1 ou 2) d'un objet indique l'espace où l'afficher. Dans Unity, le désactiver quand le joueur est dans l'autre espace. Les chiffres ci-dessous en dépendent.
- Scène 2, `S2_Immeubles_Plats` : silhouettes découpées, opaques, un seul draw call. La texture `S2_Immeubles` contient déjà l'éclairage : utiliser un shader Unlit, sans ombre portée. Elle est refaite par `plats.py` à chaque lancement de `scene2.py` ; la reconstruire si le soleil ou le ciel change.
- Maximum affiché : scène 2 (v5), 42 800 triangles et 70 draw calls ; scène 3 (v3), 30 400 et 35 ; scène 4 (v5), 33 800 et 38. Mesures faites dans Blender, à confirmer sur le casque.

## Passage dans Unity

État au 31/12/2026 : modélisation et textures des 4 scènes faites, rien encore dans Unity. Fichiers à intégrer :
`temple-terre_v7.blend`, `cite_v5.blend`, `lune_v3.blend`, `temple-air_v5.blend`. Les scènes 2 à 4 restent à valider par Ulysse.

- Couleurs : les matériaux multiplient la texture par la couleur de sommet (`Col`). Le shader URP Lit standard ignore cette couleur : il faut un shader qui la prend en compte, sinon tout paraîtra gris.
- Lumières : les noms finissant par `_Precalcule` sont à précalculer, `_TempsReel` reste en temps réel. Les objets n'ont qu'un jeu d'UV : faire générer les UV de lightmap par Unity à l'import.
- Repères de jeu, à lire dans les `.blend` : `*_Origine_Salle_Reelle_*`, `*_Zone_Jeu_*`, `*_Arrivee_*`, `*_Declencheur_*`. Les objets `*_Collision_*` sont invisibles.
- Commencer par une seule scène, de l'export au test sur casque, avant d'intégrer les autres.
- Scène 1 : ses objets ne sont pas fusionnés comme dans les scènes 2 à 4. Contrôler ses draw calls.
- Scène 1 : la collection `S1_Z2_Interieur` est exclue de la vue dans le fichier. La réactiver avant l'export, sinon l'intérieur du temple manquera.
- Restent à décider : les deux fins, les textes et les sons.
