# Narration : vue d'ensemble

Règles et choix communs à toutes les scènes. Chaque scène a son fichier :

| Fichier | Contenu | État |
|---|---|---|
| [scene-1_temple-terre.md](scene-1_temple-terre.md) | Film du crash, réveil, parvis, temple | En production : textes, interactions et sons à valider dans Unity |
| [scene-2_la-cite.md](scene-2_la-cite.md) | Balcon, place | Faite dans Unity le 01/01/2027, à valider dans le casque |
| [scene-3_la-lune.md](scene-3_la-lune.md) | Esplanade, salle de contrôle | Faite dans Unity le 01/01/2027, à valider dans le casque |
| [scene-4_temple-air.md](scene-4_temple-air.md) | Promontoire, temple, choix final | Faite dans Unity le 01/01/2027, à valider dans le casque |
| [scenes-bonus_fins.md](scenes-bonus_fins.md) | Les deux fins : rentrer, rester | Faites dans Unity le 01/01/2027, à valider dans le casque |

L'histoire complète : [../LORE.md](../LORE.md). Décors et passage dans Unity : [../SCENES_3D.md](../SCENES_3D.md). Textes, interactions et sons sont en place dans Unity pour les quatre scènes et les deux fins (section 7).

## 1. Décisions prises (31/12/2026)
- Le joueur vit un film : cinématiques, dialogues à déclencher, pensées du personnage.
- Le crash est une **vidéo vue de l'extérieur** : la capsule se perd dans l'espace-temps et s'écrase. Le joueur se réveille ensuite en première personne.
- Le film du crash dure **50 s** au plus (30 s au départ). C'est une vidéo enregistrée. Ton **dramatique**, pas enfantin.
- **[Demandé, 02/01/2027]** La maquette du film est jugée suffisante : c'est la version définitive, aucun nouveau rendu n'est prévu.
- Les personnages présents dans les scènes **ne voient pas le joueur** et ne réagissent jamais à lui. Lui seul les voit.
- Tous les personnages deviennent de la **2D animée**, comme dans la scène 2, au fur et à mesure.
- Un petit **point d'interaction** en 2D, discret et identique partout, signale ce qui est utilisable.
- Les mains servent vraiment : quelques objets à **saisir et manipuler** dans chaque scène.
- Le panneau au-dessus de la porte de la capsule affiche **« SORTIE »**.
- Sons **créés en code** autant que possible, sans ElevenLabs. Musique et sons **générés**. La musique tourne **en boucle**, adaptée à chaque lieu et cohérente d'une scène à l'autre.
- Pas de voix off pour l'instant.
- L'histoire de l'appel, avec un lore raconté par des figures de la civilisation.
- Dialogues en bas de la vue, écrits lettre par lettre.
- Validé : réveil en trois ouvertures d'yeux, éjection de la porte en étapes, deux secondes de silence avant la musique, table qui montre les quatre lieux.

## 2. L'histoire
Validée le 31/12/2026. Elle est résumée dans [../LORE.md](../LORE.md).

En bref : l'appel de détresse du joueur, « Il y a quelqu'un ? », remonte le temps. Un peuple ancien l'entend et passe toute son histoire à chercher qui a parlé.

## 3. Les voix et leur affichage

### Qui parle

| Voix | Rôle | Affichage |
|---|---|---|
| **Le joueur** | Pensées courtes, humour discret, doutes. N'explique jamais ce que l'on voit déjà | Texte blanc seul, en bas de la vue, sans cadre ni nom **[Demandé]** |
| **Les figures de la civilisation** | Racontent le lore, à la première personne | Panneau en bas de la vue, avec leur portrait à droite **[Demandé]** |
| **L'ordinateur de bord** | Froid, factuel, drôle malgré lui. Dans la capsule seulement | Comme le joueur, mais en orange et en capitales |

### Les figures
Une figure illustre par époque, pour que le joueur s'y attache :

| Scène | Figure |
|---|---|
| 1 | **Naëm, l'Écoutante** |
| 2 | **Ilvane, l'Ingénieure** |
| 3 | **Téour, le Veilleur** |
| 4 | Les trois, à tour de rôle, et quelques âmes anonymes |

- Portrait en buste, en 2D, **dans le style des habitants de la scène 2** **[Demandé]**. Point de départ : `scenes/_commun/scripts/passants.py`.
- Chaque figure a sa couleur de vêtement et un objet reconnaissable : cristal pour Naëm, compas pour Ilvane, lanterne pour Téour.
- Visages **graves [Demandé]** : jamais souriants, sans être en colère. Coins de la bouche à plat ou tombants, paupières lourdes.
- Animation légère : trois images par portrait (repos, bouche ouverte, yeux fermés).
- Âmes anonymes : même panneau, avec une silhouette sans visage.

### Le panneau des figures
- **[Demandé, 01/01/2027]** Plaque de nuit à bords nets, sans bordure floue. Portrait dans un disque violet, à droite, entouré d'une orbite dorée.
- À gauche, le nom et le titre en petit, puis le texte. À droite, le portrait, qui dépasse un peu du cadre en haut.
- Il s'ouvre en 0,3 s, reste ouvert entre deux répliques de la même figure, puis se referme.

### Le texte lettre par lettre **[Demandé]**
- Tous les textes apparaissent de la première à la dernière lettre, à environ 25 lettres par seconde. Courte pause sur les virgules et les points.
- Les lignes restent à leur place pendant l'écriture : la première ne remonte pas quand la deuxième commence.
- Les lignes sont calculées à l'avance : un mot ne saute jamais à la ligne pendant qu'il s'écrit.
- Un son très discret accompagne l'écriture, différent pour chaque voix.
- Une pression sur la gâchette affiche tout le texte d'un coup.
- Une fois complet, le texte reste 1,5 s + 0,03 s par caractère.
- Pour les figures, chaque lettre apparaît d'abord comme un signe de leur écriture, puis devient lisible. Sur le parvis de la scène 1, quelques mots manquent encore. Dès le temple, tout est lisible.

### Place dans la vue
- **[Demandé, 01/01/2027]** Plus loin et moins bas : à **1,8 m** et **14,5° sous le regard** (avant : 0,9 m et 22°). À cette distance, les yeux n'ont pas à converger comme sur un objet tenu, et le texte reste dans la partie nette de l'image. Panneaux des figures agrandis de 30 %.
- Il était flou dans le casque : les bords de l'image étaient trop allégés (rendu fovéal au maximum). Réglage baissé et image calculée 1,2 fois plus fine, à confirmer dans le casque.
- **[Demandé]** Fixe dans la vue : aucun retard, aucun mouvement quand on tourne la tête.
- **[Demandé, 01/01/2027]** Sa distance **ne change jamais**, quelle que soit l'action. Avant, il avançait devant un mur ou une main : cela se voyait et gênait la lecture. Il est dessiné par-dessus le décor, mais derrière un livre tenu.

### Règles d'écriture
- **[Demandé, 01/01/2027]** Trois lignes de 28 caractères au plus, une réplique à la fois. Le texte est plus étroit et un peu plus petit, pour se lire sans bouger les yeux.
- **[Demandé, 01/01/2027]** Les pensées du joueur et les lignes de l'ordinateur ont un surlignage noir à demi transparent, ligne par ligne : lisibles sur un ciel clair.
- **[Demandé, 01/01/2027]** Les répliques de l'histoire commencent plus tôt dans chaque zone.
- **[Demandé, 01/01/2027]** Léger relief dans les panneaux des figures : portrait, plaque et texte glissent un peu les uns devant les autres quand la tête bouge. Le panneau, lui, ne change pas de place.
- Une réplique importante interrompt une réplique facultative, jamais l'inverse. Entre facultatives, seule la dernière demandée attend : pas de réponse en retard.
- **[Demandé]** Refaire une interaction redit toujours son texte.
- **[Demandé, 01/01/2027]** Les fresques et reliefs sont numérotés dans le dialogue : « 2/6 » dans la scène 1, « 1/4 » dans la scène 3.
- **[Demandé]** L'histoire se comprend au minimum **sans toucher à rien** : dans chaque scène, quelques répliques importantes viennent seules. Les interactions sont un bonus.
- Pas plus d'une pensée spontanée du joueur toutes les 20 s.
- Aucune réplique ne donne de genre au joueur.
- Chaque réplique a un identifiant, pour pouvoir ajouter une voix plus tard sans rien refaire.

## 4. La musique et les sons

### Cohérence
- Tout le jeu reste dans la **même tonalité (ré mineur)** et sur un tempo proche (60 battements par minute). Les morceaux s'enchaînent alors sans heurt.
- Un **motif de quatre notes** revient partout : ré, la, sol, mi. On n'entend que les trois premières, comme une question en suspens. La quatrième sonne au départ par un téléporteur majeur.
- Le motif complet et développé n'arrive qu'à la fin de la scène 4.
- La génération suit mal une mélodie imposée : le motif est donc fait à part, en sons courts, et posé par-dessus les boucles.

### Les boucles

| Boucle | Lieu | Couleur |
|---|---|---|
| Parvis | Scène 1, dehors | Nappe chaude, flûte grave, cordes pincées rares |
| Nef | Scène 1, temple | Voix graves sans paroles, bols, longue réverbération |
| Balcon | Scène 2, pièce et balcon | Piano doux, cordes, lumière de fin de journée |
| Place | Scène 2, au sol | Même harmonie que le balcon, avec percussions légères et instruments joués par des habitants |
| Esplanade | Scène 3, dehors | Nappe froide, basse lointaine, presque immobile |
| Salle | Scène 3, contrôle | Même nappe, avec une note tenue légèrement fausse |
| Promontoire | Scène 4, dehors | Chœur aérien, harpe |
| Temple air | Scène 4, temple | Même chœur, plus proche, avec cordes |
| Rentrer | Fin 1 | Piano seul, intime |
| Rester | Fin 2 | Chœur et tous les instruments du jeu |

- Capsule : pas de musique, seulement une nappe d'alarmes et de sons.
- Durée d'une boucle : 2 à 3 min, sans mélodie trop marquée, pour ne pas lasser.
- Raccord de boucle inaudible, avec un fondu de 4 s si besoin. Fondu de 4 s d'un lieu à l'autre.
- La musique baisse pendant une réplique ou un moment fort, puis remonte.
- **[Demandé, 02/01/2027]** De la musique **dès l'ouverture du jeu**, sur l'écran titre et dans le menu (`Musique_Titre`), en fondu vers le premier lieu.

### Génération
- Base commune à chaque demande : « instrumental, ambient, D minor, 60 BPM, sparse, cinematic, no drums, no vocals with lyrics, seamless loop », puis la couleur du tableau. Retirer « no drums » pour la place.
- Générer deux ou trois versions par boucle, les écouter à la suite, garder celles qui vont ensemble.
- Ne jamais citer d'artiste, de film ni de jeu dans la demande.
- Vérifier que l'offre utilisée autorise l'exploitation publique, et garder la preuve de licence.
- Sons : une liste par scène, générés à l'unité, sans musique ni réverbération. La réverbération est ajoutée dans Unity.

## 5. Règles communes

### Confort et sécurité en VR
- En jeu, la caméra n'est **jamais** déplacée, tournée ni secouée. Ce sont les objets, la lumière et le son qui bougent.
- Une cinématique passe sur un **grand écran fixe dans le noir**, posé devant le joueur, jamais collé à sa tête. La caméra du film peut alors bouger sans rendre malade. **[Demandé, 02/01/2027]** Écran plus grand, courbé (rayon de 6,2 m), bords fondus dans le noir : aucun cadre visible.
- Le joueur est debout et marche vraiment : aucune scène ne le montre assis ou couché.
- Clignotements sous 3 Hz, jamais sur tout le champ de vision. Pas de flash blanc brutal.
- Un objet projeté part toujours à l'opposé du joueur.
- Aucun moment d'action n'est imposé sous un délai. Aucun échec possible.
- Le joueur garde le contrôle de son regard : un son ou une lumière l'attire, sans jamais le forcer.

### Interactions
- Quatre gestes : **toucher** (bout de l'index ou main), **saisir** (prendre, retourner, lâcher, lancer), **tourner** (miroir) et **regarder** (1,5 s).
- **[Demandé]** Le regard sert **seulement pour ce que la main ne peut pas atteindre** (fresques, tête du colosse, grand anneau, planétaire, reliefs). Tout le reste se touche, se saisit ou se tourne.
- **[Demandé, 01/01/2027]** Plus de déclenchement au regard par erreur : seul l'objet dont la bulle est affichée se charge, un objet plus proche ou placé devant passe d'abord, et un regard qui balaie la pièce ne compte pas.
- **[Demandé]** Le décor ne recule jamais quand le joueur le touche : la tête et les mains le traversent. Seul le joystick est limité.
- **[Demandé]** Toute action où il faut appuyer passe par une **pièce qui s'enfonce vraiment** sous le doigt ou la paume, avec un déclic, une vibration et une lumière. Un écran ne se touche pas : il a son bouton dessous, avec son nom.
- Chez le peuple ancien, cette pièce est une **pierre ronde marquée d'une main violette**, sur ses machines et ses livres seulement. **[Demandé]** Jamais sur une statue : là, on pose la main sur la pierre elle-même.
- **[Demandé]** Le geste doit aller avec l'objet : un bouton se presse, un miroir se tient par une poignée, une statue se touche de la main.
- Chaque objet actif porte un **point d'interaction**, le même partout (voir ci-dessous). Une petite bulle dit quoi faire.
- Chaque interaction répond en moins de 0,1 s par un son et une lumière, même si le texte vient après.
- **[Demandé]** Un objet déjà utilisé garde une trace visible et rejoue toute sa réponse, texte compris.
- **[Demandé]** Tout bouton actif déclenche quelque chose de visible et une réplique. Sinon, il n'est pas actif.
- **[Demandé]** Un objet tenu qui a une fonction s'utilise à la gâchette, en plus de la poignée (à mains nues : lever puis plier l'index). La bulle le dit jusqu'au premier essai, en priorité pendant 8 s.
- Tout est faisable en marchant dans la zone de 15 × 8 m. Rien d'obligatoire à transporter, pas d'inventaire.
- Une interaction facultative ne bloque jamais la suite.

### Point d'interaction **[Demandé]**
- Un petit point plat, en 2D, toujours tourné vers le joueur : un point blanc dans un anneau ouvert, comme les signes de la civilisation. Le même dans toutes les scènes, capsule comprise.
- **[Demandé]** Tous les points de la zone sont affichés en permanence, à toute distance. 2 cm de près ; de loin, il garde la même taille apparente (environ 1°).
- À portée de main, l'anneau se referme : l'objet peut être touché ou saisi. Pour un objet à regarder de loin, comme les fresques, l'anneau se referme pendant le regard.
- Il pâlit pendant la réponse, puis reste un peu plus pâle : l'objet a déjà été utilisé.
- Posé à côté de l'objet, jamais devant un détail important. Caché s'il est derrière un décor.
- Une seule image et un seul matériau pour tous, afin de limiter le coût.

### Bulle d'action **[Demandé]**
- Chaque objet utilisable affiche une petite bulle avec le geste à faire, au-dessus de son point : « Prendre en main », « Appuyer sur le bouton », « Tenir la poignée, pousser ou tirer », « Poser la main sur le front ».
- Une seule bulle à la fois : celle de l'objet que la main approche, sinon celle de l'objet regardé, à moins de 2,6 m.
- Elle s'efface pendant l'usage. Elle ne passe jamais à travers un mur.
- Cinq mots au plus, un verbe à l'infinitif en premier. Plaque sombre, texte blanc, même taille apparente à toute distance. **[Demandé, 01/01/2027]** Un peu plus petite quand l'objet est loin, sans descendre sous une taille lisible. Encore réduite de loin le même jour, sur demande.
- L'eau n'a pas de bulle : c'est une surprise, pas un objet.
- **[Demandé, 01/01/2027]** Montrer exactement ce que la bulle désigne, et refaire menus, annonces et panneaux dans le même style. Bulle choisie : 1a, un cartouche relié à l'objet par un fil qui finit par un point, sans cercle, avec une icône par geste. Interface choisie : 22 « Astres », une carte du ciel (voir `scenes/_commun/propositions/tour_5/`).
- **[Demandé, 01/01/2027]** Bords nets, aucun flou, aucun trait d'orbite autour de l'icône. En place : une plaque de nuit, une petite planète violette qui porte l'icône du geste, et un fil doré qui part du milieu de la plaque, pas de l'icône **[Demandé, 01/01/2027]**, et finit par un point sur l'objet. L'icône est choisie d'après le verbe de la bulle (`Bulle.IconeDe`).

### Objets à saisir
- Deux à quatre par scène, choisis parce qu'ils sont agréables à tenir ou racontent quelque chose.
- Posés entre 0,7 et 1,4 m de haut : le joueur ne se baisse pas jusqu'au sol.
- **[Demandé]** Prise placée : chaque objet a une ou plusieurs façons d'être tenu (anse, bord, manche, creux de la paume). L'objet vient se caler dans la main de la façon la plus proche du geste, à droite comme à gauche, et les doigts se ferment jusqu'à son contact. Il passe d'une main à l'autre et se lance. Ceci remplace la prise libre du premier essai.
- Fonctionnent à la manette et à mains nues, avec une légère vibration de la manette à la prise.
- **[Demandé]** Prise naturelle : la main prend l'objet le plus proche, jusqu'à 11 cm de la paume, à la poignée ou à la gâchette, à main fermée ou en pinçant. Une vibration légère annonce l'objet à portée. Fermer la main 0,4 s trop tôt marche aussi.
- **[Demandé]** Un objet lâché ou lancé reste où il tombe. Il revient seulement s'il est devenu impossible à reprendre : hors de la zone de marche, dans l'eau ou dans le vide. **[Demandé, 01/01/2027]** Un objet lancé ne traverse plus le sol. Cause : une partie du sol n'arrêtait pas les objets (un peu plus de la moitié de la place de la cité et de la fin « rester », et le tour de l'esplanade de la lune). Corrigé, et l'essai de chaque scène vérifie maintenant toute l'aire de jeu. En plus, le trajet d'un objet rapide est contrôlé à chaque image (`Interactif.cs`). Exceptions voulues : le petit vaisseau (scène 2), les lanternes (scène 4) et le cristal remplacé par un autre (scène 3).
- Un objet ne passe pas d'une scène à l'autre.

### Livres à lire **[Demandé]**
- Au moins un par scène, totalement facultatif : un passage personnel, raconté par quelqu'un du peuple ancien. **[Demandé, 01/01/2027]** Pages deux fois plus longues, de 190 à 250 caractères.
- On le prend : il s'ouvre quand on le porte devant soi.
- **[Demandé, 01/01/2027]** « Page précédente » et « Page suivante » sont écrits en bas, dans les coins. On les touche avec l'autre main. Gâchette (ou index plié) : page suivante. Un livre ouvert peut aussi être refermé.
- **[Demandé, 01/01/2027]** Reposé, il **reste ouvert à sa page**, là où le joueur le laisse : il se pose à plat sur ce qu'il y a dessous. Au-dessus du vide, il tombe puis revient à sa première place.
- **[Demandé, 01/01/2027]** Un livre tenu est toujours au premier plan : points, bulles et dialogues passent derrière.
- **[Demandé, 01/01/2027]** La lumière de la page ne change plus pendant qu'elle tourne.
- **[Demandé, 01/01/2027]** La main tient le livre à plat, sous la reliure : les doigts ne traversent plus les pages.
- **Textes à valider** : `Narration/Livres.json`. Où ils sont :

| Scène | Livre | Place |
|---|---|---|
| 1, zone 2 | Carnet du dernier passeur | Autel de la nef, à droite, près des coupes |
| 2, zone 1 | L'architecte du balcon **[Demandé, 01/01/2027]** | Banc de pierre du balcon |
| 2, zone 2 | Petite histoire de notre cité | Banc de la place |
| 3, zone 1 | Journal du Veilleur | Caisse près des abris |
| 4, zone 1 | Registre des arrivées **[Demandé, 01/01/2027]** | Pupitre de pierre, à côté de la longue-vue |
| 4, zone 2 | Lettres sans adresse | Premier socle du chemin |
| Fin « rentrer » | La cité, pour mémoire | Caisse au milieu de la capsule |

### Longues-vues **[Demandé]**
- **[Demandé, 02/01/2027]** Aucun texte ni panneau dans l'image grossie : la caméra de la longue-vue ignore la couche 28 (`LongueVue.HorsLunette`).
- Elles remplacent les télescopes : on la prend sur son pied, à 1,10 m de haut, et on la porte à l'œil, debout, dans n'importe quelle direction. Plus besoin de se baisser.
- La vue est **la vraie scène**, grossie. Dans les scènes 2 et 3, l'astre du ciel y est redessiné en haute définition, exactement à sa place. Dans la scène 4, rien n'est ajouté.
- **[Demandé, 01/01/2027]** Un vrai grossissement, dans un **cercle entouré de noir**, avec un effet de lentille : image bombée, bords assombris, léger décalage des couleurs (`Shaders/Lunette.shader`).
- Les deux bouts conviennent. Dès qu'on l'abaisse, tout revient à la normale.
- **[Demandé, 01/01/2027]** À l'œil, une phrase dit quoi viser. Quand le joueur a trouvé, une autre explique ce qu'il voit. Le même principe vaut pour les trois longues-vues.
- **[Demandé, 01/01/2027]** Lâchée près de son pied, elle se range dessus, toujours dans le bon sens.

### Personnages
- **[Demandé]** Tous en **2D animée**, dans les scènes 2, 3 et 4, avec cinq angles de vue. Planches de 4096 pixels, pour rester nets près du joueur.
- Le joueur les traverse : à son approche, leur image se défait en lames de plus en plus fines.
- **[Demandé, 01/01/2027]** Ils sont « là sans être là » : vus comme un reflet dans l'eau, nets au visage, brisés vers les pieds.
- Ils vivent leur vie sans jamais regarder le joueur, s'arrêter pour lui ni lui répondre. Seule exception, voulue : la fin « rester ».
- Seules les trois figures s'adressent à lui, dans leur panneau. Ce sont des mémoires, pas des personnes présentes.
- Les statues restent en 3D : ce sont des objets du décor.

### Son
- **[Demandé]** Aucune fausse voix. Les conversations et rires fabriqués en code sonnaient faux : ils sont retirés partout. La vie d'un lieu passe par la vaisselle, les pas, la musique, les oiseaux. Les chœurs chantés de la musique restent. De vraies voix enregistrées restent possibles, à décider.
- Ambiance non localisée très basse, plus quelques sources précises dans l'espace. Le son guide le regard.
- 16 sources simultanées au plus. Musique lue en flux, sons courts en mémoire.
- Priorité au mixage : réplique ou signal important, puis interaction, puis musique, puis ambiance.
- Tout changement d'ambiance se fait en fondu de 2 à 4 s, sauf coupure voulue.

## 6. Le passage d'une scène à l'autre
- 8 à 10 s de noir habité : poussières violettes, quatrième note du motif, une phrase. Il couvre le chargement.
- La boucle de la scène quittée s'éteint, celle de la scène suivante commence avant l'image.
- Le téléporteur mineur garde son fondu court.

### Annonce d'une scène **[Demandé]**
- Écran noir entier. Une carte du ciel au milieu : « Scène 1/4 », « Le temple ancien », puis « Zone 1 : le parvis ». Dessous, quatre planètes sur une orbite, une par scène ; celle de la scène qui commence est allumée. Trois coups, comme au théâtre. Il reste 3 s, puis le décor s'ouvre en fondu.
- Il vient à chaque nouvelle zone, une seule fois par visite de la scène.
- Zones : le parvis, la nef ; le balcon, la place ; l'esplanade, la salle des commandes **[Demandé, 01/01/2027]** ; le promontoire, le temple. Fins : « Épilogue : rentrer », « Épilogue : rester ».
- Dans la scène 1, il vient après l'impact, juste avant le réveil dans la capsule.

### Menu **[Demandé]**
- Chaque choix est une planète sur une orbite, son nom à côté. La planète visée grossit et s'éclaire. Dans « Choisir une scène », les quatre planètes portent la vue de leur scène, et un anneau entoure celle qui est visée.
- **[Demandé]** **Au tout premier écran**, un message : le jeu est contemplatif, il suffit de passer de scène en scène avec les téléporteurs, tout le reste est facultatif. On pointe « Compris ».
- **Ensuite** : Jouer, Choisir une scène, Comment jouer, L'histoire, Site internet, Crédits, Quitter le jeu.
- **[Demandé, 01/01/2027]** **Comment jouer** rouvre le message du premier écran. **Quitter le jeu** demande une confirmation.
- **À tout moment** : Reprendre, Recommencer (avec confirmation), Choisir une scène, Comment jouer, À propos, Quitter le jeu, et Passer l'introduction tant qu'elle dure. Le jeu, le son et le film s'arrêtent.
- **Ouvrir**, selon l'usage des casques : bouton Menu (☰) de la manette gauche ; à mains nues, paume gauche vers soi, pouce contre index pendant 0,8 s. Le bouton Meta de la manette droite appartient au casque.
- **[Demandé]** **Choisir** : au **pointeur**. Un rayon fin part de la main ; viser une ligne, puis gâchette ou pincement. Toucher le panneau ne fait rien. Le menu est à 1,15 m, agrandi d'autant. Un seul rayon : celui de la dernière main qui a validé.
- **[Demandé, 01/01/2027]** **À propos**, pendant la partie : Crédits, Site internet (outrevoix.ulysse.host, pour donner son avis et en découvrir plus) et L'histoire. Cette dernière commence par un résumé sans surprise, puis « Tout révéler » raconte la suite, avec un avertissement. **[Demandé, 01/01/2027]** L'histoire est bien plus longue (11 pages) ; « Suivant » est à droite. Crédits, validés : Ulysse Pennetier (scénario, narration, interactions, effets sonores, site web), Valentin Babic (conception des scènes, musiques), merci à EVA Games à Troyes, à l'IUT de Troyes (département MMI) et aux testeurs, outils et polices, puis « À ceux qui écoutent encore. »
- **[Demandé, 01/01/2027]** **Écran de fin** : après chaque fin, noir, musique de fin (`Musique_Fin`), le nom du jeu **monumental**, à 8 m, sans panneau, puis les mêmes crédits, en cinq pages de 4,5 s ; la dernière reste. Seul le bouton « Revenir au menu », à viser, vient du style des menus. Il mène droit au menu « Jouer ». Rien ne passe tout seul.
- **[Demandé, 02/01/2027]** **Écran de fin revu** : le nom du jeu se rapproche, à 4,6 m. Les crédits et le bouton « Continuer » sont dans un panneau de menu, sous le titre. Le champ d'étoiles est assez large pour que son bord ne se voie jamais.
- **[Demandé, 02/01/2027]** **Crédits** du menu sur deux pages, avec de vraies marges. La dernière page de L'histoire renvoie à outrevoix.ulysse.host.
- **[Demandé, 02/01/2027]** **Liaison avec un PC** : le jeu envoie en direct la position, le lieu, les gestes et les répliques au panneau (`Direct.cs`, dossier `panel/`). Le panneau affiche seulement. Sans PC, rien ne change pour le joueur.
- **[Demandé, 01/01/2027]** **Relief** : le ciel, les orbites, les planètes et les textes sont à des profondeurs réelles différentes. En bougeant la tête, les plans glissent les uns devant les autres.
- **[Demandé, 01/01/2027]** **Écran de titre**, avant le tout premier menu : « Outrevoix » en grand, seul sur le noir, avec une petite planète qui tourne sur son anneau pendant 2 s (faux chargement). Le nom du jeu est aussi le titre du menu principal. La consigne « Placez-vous sur le repère » n'apparaît qu'ensuite, sous le panneau.
- La scène 1 choisie commence dans la capsule, sans revoir le film. Changer de scène par le menu ne dit aucune réplique de départ.

## 7. Dans Unity
Tout est dans `unity/jeu-contemplatif-eva/Assets/EVA/`.

| Élément | Où | À savoir |
|---|---|---|
| Répliques | `Narration/Repliques.json` | Identifiant, voix, texte, `importante`, `spontanee`. Seul endroit où changer un texte. « … » entre deux espaces : mot manquant, montré par des signes. Une lettre nouvelle est ajoutée à la police par le menu de reconstruction |
| Affichage | `Textes.cs`, sur le prefab `Joueur` | `Textes.Instance.Dire("C-01")`. File d'attente et priorités comprises |
| Objet interactif | `Interactif.cs` | Un composant par objet : geste, volume, place du point, son, lumière, réplique |
| Mains, regard, points | `Interactions.cs`, sur le prefab `Joueur` | Un seul pour tous les objets. Tous les points de la zone, 48 au plus, en un appel de rendu |
| Sons | `Sons.cs` (joueur) et `Ambiance.cs` (un par scène) | Un « lieu » contient musique, fond, sources et réverbération. 16 sources au plus |
| Annonce d'une scène | `Bandeau.cs`, sur le prefab `Joueur` | Un titre par scène et un nom par zone, dans `ConstruireNarration.cs` |
| Menu | `Menu.cs`, sur le prefab `Joueur` | Arrête le temps et le son. Pages construites dans `Page_` |
| Introduction | `Introduction.cs` | Une étape à la fois, chacune pose l'état dont elle a besoin |
| Commandes de l'opérateur | `Operateur.cs`, sur le prefab `Joueur` | Voir ci-dessous |
| Récit de la scène 1 | `RecitScene1.cs`, `RecitParvis.cs`, `RecitTemple.cs` | Relient interactions, textes et sons |
| Récits des scènes 2 à 4 | `RecitCite.cs`, `RecitLune.cs`, `RecitAir.cs`, sur la base `Recit.cs` | Répliques automatiques réglées par le temps passé dans chaque zone |
| Récits des fins | `RecitRetour.cs`, `RecitAube.cs` | Voir [scenes-bonus_fins.md](scenes-bonus_fins.md) |
| Construction des scènes 2 à 4 | `Editor/ConstruireNarrationScenes.cs` | Placements, volumes et lieux sonores |
| Longue-vue | `LongueVue.cs` | Seconde caméra, allumée seulement quand elle est à l'œil. Couche 30 : ce qu'elle seule voit (astres redessinés par `ciels_details.py`). Couche 29 : son image et son cache |
| Livre à lire | `Livre.cs`, `Narration/Livres.json` | Seul endroit où changer un texte de livre, puis reconstruire |
| Feu de la capsule | `Foyer.cs` | Éteint par la poudre de `Extincteur.cs` |
| Plans et notes de la cité | `Plan_` dans `Editor/ConstruireNarrationScenes.cs` | Image `Interface_Plans.png`, faite par `interface_astres.py` |
| Planète de la scène 3 | `Editor/ConstruirePlanete.cs` | Mouvement dans les shaders `Planete` et `PlaneteEnergie` |
| Écran de fin | `Generique()` dans `Menu.cs` | Lancé par les deux récits de fin |
| Table de la maquette | `Plateau.cs` | Tourne à la main. Elle copie la lumière précalculée du décor : **après un nouveau précalcul, reconstruire textes et interactions de la scène 2** |
| Maquette des abris | `Abris.cs` | Dix secondes de lumière, puis les vrais abris s'éclairent |
| Oiseaux | `Oiseaux.cs` | S'envolent quand on approche |
| Construction des objets communs | `Editor/ConstruireObjets.cs`, `Editor/ConstruireCite.cs` | Livres et longues-vues ; maquette et vie de la place |
| Petit vaisseau, lanternes | `Vaisseau.cs`, `Lanterne.cs` | Reviennent seuls à leur place. Le vaisseau fait d'abord un tour et demi de la maquette |
| Habitants, silhouettes, cortège | `Habitants.cs` | Un appel de rendu par planche. Planches : `passants.py` |
| Miroirs | `Miroirs.cs` | Pris par une poignée ou par le bord, sur deux axes : la lumière suit la main. Vraie réflexion, de miroir en miroir. Calcul fait seulement quand un miroir bouge. Réglages : `aimant` (6°), `montee`, `largeur` de prise |
| Façons de tenir un objet | `Poignee`, dans `Interactif.cs` | Point, direction et pouce, réglés par objet dans `ConstruireNarration.cs`. Contrôle en images : menu « Planche des prises » |
| Pièces à presser | `capuchon`, `course` et `paume`, dans `Interactif.cs` | Se déclenchent à 70 % de la course |
| Bulle d'action | `Bulle.cs`, champ `action` de `Interactif.cs` | Un objet sans `action` fait échouer l'essai automatique |
| Fonction d'un objet tenu | `actionTenue` et `Actionne`, dans `Interactif.cs` | Extincteur (`Extincteur.cs`) et lampe |
| Cadrans de la capsule | `Pupitre.cs` | Réponses des boutons AIR, CAP, TEMPS et SOL |
| Tête du colosse | `RegardStatue.cs` | Vitesse et angles limités |
| Lampe | `Lampe.cs` | Lumière calculée par le shader du décor, sans lumière temps réel |
| Barque, eau | `Barque.cs`, `Eau.cs` | Roulis, ronds dans l'eau et lueurs quand on la pousse ; ronds et clapotis sous la main |
| Table de sable | `TableSable.cs` | Le sable s'efface sous les mains |

- Ces éléments sont dans la racine `_Narration` de la scène, à côté de `_Genere`. Menu `EVA`, « Reconstruire textes, sons et interactions » : ne touche pas aux lumières précalculées. Placements et volumes se règlent dans `ConstruireNarration.cs`, car la racine est refaite à chaque fois.
- Essai automatique : menu `EVA`, « Tester les textes et les interactions » (environ 3 min, images dans `Temp/essai_narration`).
- Essais des autres scènes : « Tester la scène 2 », « 3 » et « 4 » (images dans `Temp/essai_scenes`).
- Essai de l'introduction : « Tester l'introduction » (environ 2 min 30, images dans `Temp/essai_introduction`). « Jouer l'introduction depuis » lance une seule étape.
- **Opérateur** : F5 lance la partie, F6 passe à l'étape suivante, F7 va directement à la capsule, F8 recommence la partie depuis n'importe quelle scène. Avec les manettes, les deux poignées serrées 3 s : avec A, étape suivante ; avec B, nouvelle partie.
- À la fin du jeu, une nouvelle partie commence, avec l'écran d'attente.
- Sur PC sans manette : regarder un objet et appuyer sur Entrée. Pour un objet à saisir : une fois pour le prendre, une fois pour voir le dos, une fois pour le lâcher. Un miroir pris suit le regard jusqu'à la pression suivante. Sans objet visé, Entrée affiche tout le texte. Espace actionne l'objet tenu. Échap ouvre le menu, flèches et Entrée pour choisir.
- Images (signes, portraits, photo, signes des livres) : `scenes/_commun/scripts/interface.py`. Menus, annonces, plaque des dialogues et icônes : `interface_astres.py`. Sons provisoires, tous créés en code : `scenes/_commun/scripts/jeu_sons.py`. Copier ensuite les images dans `Textures/` ; les sons s'écrivent directement dans `Sons/`.

## 8. Idées écartées ou reportées
- **Écartées** : caméra secouée en jeu, inventaire, habitants qui réagissent au joueur, énigme obligatoire, personnage guide permanent.
- **Les livres à lire**, d'abord écartés, sont revenus à la demande du 01/01/2027.
- **Reportées** : voix off, hublot intérieur, détails qui changent quand on recommence après la fin « rester », retour vidéo pour les spectateurs.
