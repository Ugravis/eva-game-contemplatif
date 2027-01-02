# Scènes 3D : demandes et décisions

Synthèse des demandes d'Ulysse sur les scènes 3D et leur passage dans Unity, à appliquer aussi aux prochaines scènes.
Histoire, dialogues, sons, musique, interactions et cinématiques : voir [narration/global.md](narration/global.md). À mettre à jour à chaque nouvelle demande.
En cas de contradiction avec `../CLAUDE.md`, la demande la plus récente (ici) l'emporte.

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
- Demandé (31/12/2026) : design commun gardé, mais matière adaptée à chaque scène. Fait avec `teinter` : ivoire et or (cité), pierre sombre et or (lune), marbre rose et or (temple air). Scène 1 : pierre d'origine.
- Demandé (31/12/2026) : une plus belle animation. Au repos, quelques poussières et un cercle discret ; à la charge, un arc fait le tour de la dalle pendant que des filaments montent ; à l'arrivée, l'effet se dissipe autour du joueur. Un seul appel de rendu (`EVA/Teleporteur`).
- Modèles : `scenes/_commun/teleporteurs.blend`.
- Demandé (31/12/2026) : **revoir le design** du majeur et du mineur. Contraintes : cohérent, original, lié au jeu, sans dépasser la taille des modèles actuels (majeur 3,44 × 3,07 × 3,71 m, mineur 1,98 × 2,50 × 1,32 m).
- Proposé, choix à faire par Ulysse : La Faille, Le Métier, Les Passeurs, La Corolle, L'Éclipse. Planches et modèles en couleurs seules dans `scenes/_commun/propositions/`, générés par `propositions_teleporteurs.py`. Rien n'est changé dans les scènes tant que le choix n'est pas fait.

### Modélisation
- Pas de textures avant validation de la modélisation, seulement des couleurs.
- Ne pas modéliser ce qui relève de la texture (gravures, joints, inscriptions, boutons, contenu d'écran, fresques).
- Ciel et lointain en image 360, pas de coquille 3D. L'ouverture doit être soignée.
- **Performances en priorité** (demandé le 31/12/2026) : 50 000 triangles au maximum par scène. 70 000 est la limite du casque, pas un objectif : viser bien moins, draw calls compris.
- Fusionner les objets fixes d'un même secteur. Garder à part seulement ce qui bouge ou se répète.
- Personnages et décors lointains en version simplifiée.
- Demandé (31/12/2026) : tous les personnages en 3D seront remplacés par de la **2D animée**, comme dans la scène 2, au fur et à mesure. Fait le 01/01/2027 dans les scènes 3 et 4. Les statues restent en 3D.
- Demandé (01/01/2027) : les personnages proches du joueur sont **moins pixélisés**. Fait : planches en 4096 (`passants.py`), et un habitant à moins d'un mètre s'efface au lieu de se couper net.
- Les personnages ne réagissent jamais au joueur.
- Aucune surface sans épaisseur visible : contrôler les ouvertures depuis l'intérieur et l'extérieur.
- Aucun z-glitch (faces superposées) : passer `controle.py` sur chaque scène.
- Rien ne doit sembler flotter ou reposer sur le vide, sauf si c'est voulu.

- Les objets censés toucher le sol le touchent vraiment (demandé le 31/12/2026) : ni flottants, ni enfoncés. Passer `appuis.py` sur chaque scène, et lire la hauteur sur le maillage du sol (`sol`, `pose` dans `lib.py`), jamais sur la formule qui l'a généré.
- Utiliser la géométrie présente pour varier (demandé le 31/12/2026) : dalles 3D aux points décalés selon la corrosion voulue (`Part.dalle`, paramètre `wear` de 0 à 1), pierres ébréchées (`ebrecher`). Pas de motif trop parfait.
- Ce qui est proche du joueur ne doit pas faire « assemblage de blocs » : arêtes chanfreinées, coussins, détails d'usage.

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
- **Demandé (01/01/2027) : conserver toutes les propositions**, retenues ou non, pour documenter la création du jeu. Elles vont dans `scenes/_commun/propositions/`, un dossier par tour, jamais écrasé. Index et choix : `scenes/_commun/propositions/LISEZMOI.md`.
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
- Modélisation validée pour l'instant, textures faites.
- Demandé le 31/12/2026, fait en v8 : chemin devant la capsule en dalles irrégulières et usées (au lieu d'hexagones parfaits), intérieur de la capsule détaillé (vrai siège, consoles, rangements, objets personnels), rai du premier miroir jusqu'au sol.
- Barque en ruine : échouée dans une anse, au bord des dalles.
- Dans le temple : un téléporteur majeur vers la scène 2, un mineur pour revenir au parvis.
- Demandé le 01/01/2027, fait dans Unity : miniatures des quatre scènes refaites sur la table de sable, scène actuelle mise en évidence ; miroirs libres sur deux axes, qui commandent la lumière de la nef ; alarmes coupées quand la porte saute ; un livre à lire sur l'autel.

## Scène 2 : La cité (v7, à valider)

- Demandé : deux espaces joueur. Un balcon d'ingénieur qui surplombe la ville, avec une pièce intérieure et une petite maquette 3D de la ville. L'autre au milieu de la ville, au sol.
- Proposé : ville au couchant, dominée par le grand anneau, entier. La maquette reprend le vrai plan de la scène. La lune visible depuis le balcon (lunette pointée dessus) annonce la scène 3.
- Demandé : la ville est **vivante** (remplace « intacte mais vide »). Des passants au loin, des vaisseaux et voitures volantes dans le ciel. Objets et trajets posés dans Blender, mouvement fait dans Unity.
- Demandé : sur le balcon, une table avec des livres éparpillés, dont un ouvert.
- Demandé : la ville manquait de quelque chose. Ajouté : cascades, aqueduc, château d'eau, observatoire, jardins suspendus, tour des Archives, avenues plantées.
- Demandé : la v2 était trop lourde (68 000 triangles). La v5 en comptait 47 400. La v6 en compte 70 400 sur deux espaces, dont 50 000 affichés au plus (arrivée dans la pièce) et 43 000 sur la place.
- Demandé : les immeubles du fond sont des **images plates**. Demandé ensuite : **seulement ceux tout au fond**, la beauté passe avant ce petit gain. Cela concerne 50 immeubles, à plus de 270 m des deux espaces du joueur. Tous les autres restent en 3D.

- Demandé le 31/12/2026, fait en v6 : livres en 3D dans les bibliothèques, maquette refaite à partir du vrai plan (`MODELE`), vaisseaux refaits et texturés (`vaisseaux.py`).
- Demandé le 31/12/2026 : les **habitants restent en 2D, mais animés**. Pas d'habitants en 3D. Marche en 10 images et 5 angles de vue, plus 8 activités sur place (`passants.py`).
- Demandé le 31/12/2026 : la place montre **la vie de la cité au sol**, contrairement au balcon, un peu en dehors. Fait : six échoppes, cinq étals, café sous pergola, guirlandes, 43 marcheurs et 24 habitants installés.
- Fait en v7 (01/01/2027) : une petite échoppe à portée de main sur la place (pot, pain, fruit à prendre), un livre détaché pour être saisi (les objets de l'échoppe et le petit vaisseau sont faits dans Unity). Interactions et textes : [scene-2_la-cite.md](narration/scene-2_la-cite.md).
- Demandé le 01/01/2027, fait dans Unity : table de la maquette qui tourne, noms des bâtiments, violet qui monte jusqu'au portail, lune texturée, longue-vue à la place de la lunette, zone de la place plus remplie (`Editor/ConstruireCite.cs`, 5 600 triangles).

## Scène 3 : La lune (v6, à valider)

- Proposé : la civilisation est sur la lune. Sa machine, un anneau immense, s'est rompue et a fendu la planète d'origine.
- Proposé : zone 1, esplanade avec silhouettes figées qui regardent la planète. Zone 2, salle de contrôle éventrée, avec la chute racontée en quatre reliefs.
- Demandé : le rai de la machine touche la fissure, qui part de ce point d'impact.
- Demandé : le ciel raconte aussi l'histoire. Proposé : soleil double, géante annelée, monde mort entouré d'une première machine brisée, lune en miettes, arches qui fuient vers une nébuleuse dorée (annonce la scène 4).
- Demandé : ce n'est pas notre système solaire. Grand planétaire à deux soleils et cinq orbites, qui tournera dans Unity.
- Demandé : refuges moins « cheap », véhicule lisible (astromobile), chemin entre les deux espaces, gros cratères à l'écart, piliers posés sur un vrai socle, porte du palais visible des deux côtés.
- Proposé : anneau bien plus cassé (pans tombés dans la plaine, câbles arrachés) et base d'habitation au loin.

- Demandé le 31/12/2026, fait en v4 : les roues de l'astromobile ne sont plus dans le sol. Chaque roue suit le terrain, l'avant s'affaisse du côté de la roue perdue.
- Fait en v5 (01/01/2027) : silhouettes figées en 2D, cristaux détachés pour être saisis (les outils sont faits dans Unity). Interactions et textes : [scene-3_la-lune.md](narration/scene-3_la-lune.md).
- Demandé le 01/01/2027, fait dans Unity : table de lumière qui explique les abris, silhouettes aux gestes plus amples, planète mourante encadrée, écrans qui s'affolent, pierre du pupitre sortie de l'écran, longue-vue, journal à lire.
- Demandé le 01/01/2027, fait en v6 : les rochers touchent tous le sol (celui de droite, à l'arrivée, flottait) ; chacun est posé sur le point le plus bas du terrain sous lui (`scene3.py`). La planète et son énergie ne sont plus peintes dans le ciel (`S3_ciel_360_v3.jpg`) : elles sont en 3D (`Editor/ConstruirePlanete.cs`, 48 plaques, 7 400 triangles), et leur mouvement lent est fait par les shaders `Planete` et `PlaneteEnergie`, sans coût pour le processeur. Environ 55 500 triangles sur l'esplanade.

## Scène 4 : Temple air (v7, à valider)

- Demandé : le point de vue du premier espace est **au-dessus** du temple, comme dans la version d'origine.
- Demandé : ambiance irréelle, théologique, or et violet (remplace « sans violet »). Hautes montagnes et cascades.
- Demandé : le temple doit se voir depuis **tout** le promontoire, pas seulement depuis le bord. Le grand côté de la zone (15 m) lui fait face, rien de haut devant.
- Demandé : **pas de cascade sur les montagnes**. Seulement des chutes droites dans le vide, depuis les îles suspendues et les canaux de pierre du temple.
- Demandé : on doit comprendre que les silhouettes vont vers l'anneau. Cortège en marche avec lanternes, certaines prosternées, d'autres sur les marches qui montent à l'anneau.
- Demandé : dans le second espace, le joueur avance un peu sur le chemin suspendu au-dessus du vide (un tiers de la surface au maximum). Demandé ensuite : chemin plus long et plus étroit. Il fait 7 m sur 2,8 m, soit 16 % de la zone.
- Demandé : **deux portails finaux** au choix, rentrer chez soi ou rester avec eux. Ils sont **de chaque côté du chemin**, juste avant lui : rentrer à gauche, rester à droite. Le chemin reste libre. Pas d'image dedans : un petit modèle 3D léger y flotte, **sans anneau secondaire autour**. Pour rentrer, la capsule réparée. Pour rester, un quartier de la cité sur son rocher, avec les mêmes immeubles à gradins et les mêmes façades que la scène 2 (pas de flèches : éviter le château de conte). Choix fait par la dalle où se place le joueur, sans bouton.
- Fait en v7 (01/01/2027) : cortège en 2D animée (152 âmes en marche), trois figures qui attendent au médaillon, trois socles de lanternes au bord du passage (à plus de 1,5 m des dalles, sinon le joueur part par erreur). Interactions et textes : [scene-4_temple-air.md](narration/scene-4_temple-air.md).
- Demandé le 01/01/2027, fait dans Unity : longue-vue vers le temple (aucune image ajoutée), livre à lire. Téléporteur du promontoire laissé à sa place, raisons dans [scene-4_temple-air.md](narration/scene-4_temple-air.md).

## Les deux fins

- **Demandé le 01/01/2027** : deux petits décors recyclés, moins grands que les autres, 45 à 60 s chacun. Ceci remplace « Le témoin » et « Le dernier socle ».
  - **Rentrer** : la capsule de la scène 1, réparée, de nuit sous la pluie. La porte est percée d'un hublot dans Unity (`Percer`), le modèle de Blender ne change pas.
  - **Rester** : la place de la scène 2 à l'aube, moins éclairée, avec la foule tournée vers le joueur.
- Détail et construction : [scenes-bonus_fins.md](narration/scenes-bonus_fins.md).

## Repères techniques

- Sortie de la scène 1, donc arrivée de la scène 2 : point réel x = -2,4 m, y = -4,9 m depuis le centre de la salle.
- Sortie de la scène 2, donc arrivée de la scène 3 : x = 2,3 m, y = -4,9 m.
- Sortie de la scène 3, donc arrivée de la scène 4 : x = 2,4 m, y = -4,9 m.
- Fin du jeu (scène 4) : rentrer x = 2,9 m, y = 1,2 m ; rester x = -2,9 m, y = 1,2 m.
- Scènes 2 à 4 générées par `scenes/_commun/scripts/` (relancer un script écrase le `.blend` de la scène).
- Contrôles, à lancer avec `blender -b scene.blend -P script.py` : `controle.py` (z-glitch), `appuis.py` (objets sans appui), `budget.py` (triangles affichés par caméra), `captures.py -- dossier` (captures).
- À animer dans Unity :
  - Scène 2 : `S2_Passant_NN_Hh` (personnage h) et `S2_Vaisseau_*` suivent les points `S2_Trajet_*`. `S2_Geste_NN_Gr` reste sur place (activité r) et regarde `S2_Regard_NN`. Le composant `Habitants` les dessine tous en trois appels de rendu.
  - Scène 3 : chaque `S3_Planetaire_Orbite_*` tourne autour de son axe Z local.
  - Scène 4 : le cortège suit les points `S4_Trajet_*`, les personnes immobiles sont aux points `S4_Figure_NN_c` (c : posture). S'ajoutent `S4_Anneau_Passage_*`, `S4_Ames_*`, et `S4_Flottant_Rentrer` / `S4_Flottant_Rester` (rotation lente, pivot au centre).
  - Scènes 2 et 4 : la texture `Commun_Cascade` défile en V.
- Scène 3 : plan éloigné de la caméra à 3 500 m au moins, sinon le rai est coupé avant la planète.
- Objets fusionnés : `*_Fixe`, `*_Details`, `*_Secteur_*`. Ne pas les modifier à la main, changer le script.
- Scènes 2 et 3 : la propriété `zone` (1 ou 2) d'un objet indique l'espace où l'afficher. Dans Unity, le désactiver quand le joueur est dans l'autre espace. Les chiffres ci-dessous en dépendent.
- Scène 2, `S2_Immeubles_Plats` : silhouettes découpées, opaques, un seul draw call. La texture `S2_Immeubles` contient déjà l'éclairage : utiliser un shader Unlit, sans ombre portée. Elle est refaite par `plats.py` à chaque lancement de `scene2.py` ; la reconstruire si le soleil ou le ciel change.
- Scène 1 : `scene1.py` part de `archive/temple-terre_v7.blend` et écrit la v8.
- Maximum affiché : voir les mesures dans Unity, plus bas. À confirmer sur le casque.

## Passage dans Unity

Projet : `unity/jeu-contemplatif-eva` (Unity 6000.3.23f1, URP). Tout ce qui est à nous est dans `Assets/EVA/`.

### Demandes (31/12/2026)
- Les 4 scènes, avec déplacement et téléporteurs, pour une boucle de jeu complète. Depuis le 31/12/2026, la scène 1 a aussi ses interactions, ses textes et un bandeau d'annonce ; les scènes 2, 3 et 4 les ont depuis le 01/01/2027. Le menu vaut pour tout le jeu (voir [global.md](narration/global.md)).
- **[Demandé, 01/01/2027]** Les deux fins ne sont plus provisoires : voir [scenes-bonus_fins.md](narration/scenes-bonus_fins.md). Elles finissent seules, par un fondu au noir puis le menu, sans téléporteur.
- Déplacement : marche réelle dans la salle, plus un joystick de test. **Décocher `joystickActif` sur le prefab `Joueur` avant EVA.**
- Téléporteur : rester 2 s sur la dalle, sans bouton. La quitter annule. Après une arrivée, il faut en sortir avant de la réutiliser.
- Capsule : écrans en erreur qui clignotent, bouton à toucher, porte éjectée.
- Test sur PC au clavier et à la souris, sans casque.

### Fonctionnement
- **[Demandé, 02/01/2027]** Menu « EVA », « Panoramas pour le site » : photographie onze lieux à 360° pour le site (`site/outils/panoramas.py` les assemble).
- **[Demandé, 02/01/2027]** Le site (`site/`) et le panneau du joueur (`panel/`) ont chacun leur README.
- Export : `blender -b scene.blend -P scenes/_commun/scripts/export_unity.py -- S1 dossier` écrit un FBX et un JSON (repères, lumières, matériaux) dans `Assets/EVA/Modeles/S1`. Le `.blend` n'est jamais modifié.
- Menu `EVA` dans Unity : reconstruire les scènes, précalculer les lumières, appliquer les réglages Quest, construire l'APK.
- Mesures dans Unity le 01/01/2027, après les modifications, tout ce qui est actif dans une zone (espace 1, puis espace 2), en triangles : scène 1, 36 000 puis 29 700 ; scène 2, 58 700 puis 54 000 ; scène 3, 42 700 puis 28 200 ; scène 4, 25 300 puis 26 400. Ajouter 5 400 triangles pour les deux mains. Toujours sous la limite de 70 000. Fins : 13 800 et 49 100 triangles, sans les personnages. Le balcon de la scène 2 reste le point à surveiller en premier sur le casque. Lots de rendu à mesurer de nouveau.
- Longue-vue : pendant qu'elle est à l'œil, la caméra principale ne dessine plus qu'à 3 m, pour ne pas payer le décor deux fois.
- Essais automatiques du 01/01/2027, menu `EVA` : scène 1 (162 contrôles), introduction (67), scène 2 (99), scène 3 (104), scène 4 (75), fin « rentrer » (27), fin « rester » (18) et boucle de jeu complète, avec les deux fins (54 et 55 s sans rien toucher). Aucun échec. **Compiler avant de lancer un essai** : une recompilation pendant le mode Jeu le fausse.
- Dernier APK : 01/01/2027 à 18 h 26 (198 Mo), pour Quest 2, 3 et 3S, au nom et à l'icône d'Outrevoix. Il contient toutes les modifications du 01/01/2027, les deux fins comprises. Le précédent est gardé à côté (`Builds/eva_2027-01-01_14h41.apk`). Pas encore essayé dans le casque. Manque le film définitif.
- Reconstruire ne remplace que la racine `_Genere` de chaque scène. **Placer tout ajout manuel à côté, jamais dedans.** Relancer ensuite le précalcul des lumières.
- Une zone garde toujours la même place dans la salle réelle : un téléporteur change le décor, pas la position du joueur.
- Calibrage : se placer au repère x = 0, y = -6,1 m, face à la longueur, et maintenir les deux joysticks enfoncés 2 s. C'est aussi là que le jeu commence.
- Shader `EVA/Decor` : texture × couleur de sommet, lumières précalculées, une seule lumière temps réel (le soleil), sans ombre temps réel.
- Mains : modèles standard de Unity (paquet XR Hands), environ 2 700 triangles chacune. Manette tenue, les doigts suivent la gâchette, la poignée et le pouce ; manettes posées, la main suit les vrais doigts vus par le casque. Le composant `Main` donne `Index`, `Poing` (0 à 1) et `Bout` (bout de l'index) pour les prochaines interactions.
- Mains **blanches et un peu transparentes** (demandé le 31/12/2026) : shader `EVA/Main`, une passe de profondeur puis une passe de couleur, pour ne pas voir les doigts cachés à travers la main.
- Téléporteur : shader `EVA/Teleporteur`, un effet pour la veille, la charge et l'arrivée. La pierre de la dalle change selon la scène, le violet reste commun.
- Habitants : images plates animées, tournées vers le joueur. Planches refaites par `scenes/_commun/scripts/passants.py`, à copier ensuite dans `Assets/EVA/Textures`. `Foulee` dans `Habitants.cs` doit suivre la longueur du pas des planches.
- Précalcul des lumières : si Unity est en arrière-plan, la file peut s'arrêter entre deux scènes. Revenir sur la fenêtre de Unity pour la relancer, ou lancer le précalcul scène par scène.
- Export de la scène 1 : les objets à saisir (`S1_Prise_*`), les fourches des miroirs, le cristal, la barque, la tête du grand colosse (elle suit le joueur) et les lueurs d'anneau sont détachés par `export_unity.py`. Les offrandes de l'autel sont retirées à l'export : il n'y reste que les coupes. Les rayons des miroirs ne viennent plus de Blender : Unity les calcule (`Miroirs.cs`). Total : 57 100 triangles pour les deux espaces.
- Netteté (31/12/2026) : rendu fovéal ramené de 0,7 à 0,34 (`ReglagesCasque.cs`), image calculée à 1,2 (`ReglagesProjet.cs`). Avant ce changement, le casque tenait 72 images par seconde avec 47 % du processeur graphique. **À mesurer de nouveau dans le casque.**
- Introduction de la scène 1 (étape 3, 31/12/2026) : attente, film, impact, réveil, capsule sombre, éjection, dévoilement. Détails dans `narration/scene-1_temple-terre.md`. Le calibrage se fait maintenant au lancement de la partie.
- Capsule (demandé le 31/12/2026) : la fiche « Avant départ » et la photo du film remplacent les anciennes. La photo est un objet séparé, à saisir ; l'atlas `S1_Capsule` ne garde que son support.
- Textes, interactions et sons des quatre scènes : racine `_Narration`, voir [narration/global.md](narration/global.md), section 7. Reconstruire une scène refait aussi cette racine.
- **Nom et icône du jeu** (choisis le 01/01/2027) : **Outrevoix**, avec l'icône F, la foule sous le cristal (`propositions/noms_icones_1/Icone_F.png`, 1024 × 1024, refaite par `propositions_icones.py F`). Demandé : un nom qui évoque sans être littéral. Logo dans la documentation et dans les réglages Unity depuis le 01/01/2027 (`docs/images/logo.png`, `Textures/Icone_Jeu.png`, posés par `ReglagesProjet.cs`). Marque non vérifiée.
- **Interface : « Astres »** (proposition 22, choisie et faite le 01/01/2027) : une carte du ciel, où chaque choix est une planète. Demandé : bords nets pour les dialogues et la bulle, et pas de trait d'orbite autour de l'icône de la bulle. Images : `scenes/_commun/scripts/interface_astres.py`, qui écrit aussi dans `Textures/` d'Unity. Police : Forum (licence OFL) pour l'interface ; les livres et le décor gardent la leur. Le shader `EVA/Bulle` dessine la plaque, la planète et le fil en un seul appel. Détail : [global.md](narration/global.md).
- **Personnages : style « Reflet »** (choisi et fait le 01/01/2027). Shader `EVA/Habitant` : l'image est nette au visage et se brise en lames vers les pieds, comme dans une eau qui bouge. Quand le joueur approche à moins de 1,15 m, tout se défait en lames de plus en plus fines. Aucune transparence mélangée. Les lames grandissent avec la distance pour ne pas scintiller. Planches inchangées. `ConstruireScenes.Preparer` mesure le sommet du crâne dans chaque case ; menu `EVA/Habitants : appliquer les reflets` après un changement de planche. Essais automatiques après la pose du style : scène 2, 95 contrôles ; scène 3, 100 ; scène 4, 73 ; aucun échec. Reste à voir au casque et à mesurer les performances.
  - Tour 1 (`propositions/personnages_bulles/`, `propositions_styles.py`) : six styles, cinq bulles. Retour : C (fresque) et E (facettes) plaisent, bulle 1 aussi, mais elle ne montre pas ce qu'elle désigne.
  - Demandé (01/01/2027) : des personnages « là sans être là », sans tomber dans l'hologramme pur ; d'autres bulles ; refaire les menus et l'interface en accord avec la bulle.
  - Tour 2 (`propositions/tour_2/`, `propositions_presence.py` et `propositions_interface.py`) : huit styles (G à N), huit bulles (1a à 1d, 6 à 9), quatre interfaces complètes. Retour : bulle **1a choisie, sans le cercle**, avec une vraie icône de main ; J et N plaisent ; pas de triangles avec contours ; interface 1 bien mais trop kitsch.
  - Tour 3 (`propositions/tour_3/`, `propositions_presence_3.py` et `propositions_interface_3.py`) : huit nouveaux styles (O à V), la bulle 1a sur neuf gestes, six nouvelles interfaces (5 à 10). Retour : **T « Reflet » choisi** pour les personnages ; interface 9 (Clair) bien mais trop sage ; 6, 7, 8 et 10 écartées.
  - Tour 4 (`propositions/tour_4/`, `propositions_interface_4.py`) : six interfaces parties de la 9 (11 à 16). Retour : trop modernes pour un jeu fantastique et SF.
  - Tour 5 (`propositions/tour_5/`, `propositions_interface_5.py`) : six interfaces faites des matières du jeu, avec ses propres textures (17 dalle, 18 cristal, 19 faille, 20 fresque, 21 bronze, 22 astres). Retour : **22 « Astres » choisie**, avec des bords nets pour les dialogues et la bulle.
  - Décidé (01/01/2027) : textes des livres gardés, à tester en jeu ; pas de voix.
