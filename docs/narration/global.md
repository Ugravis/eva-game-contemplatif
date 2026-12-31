# Narration : vue d'ensemble

Règles et choix communs à toutes les scènes. Chaque scène a son fichier :

| Fichier | Contenu | État |
|---|---|---|
| [scene-1_temple-terre.md](scene-1_temple-terre.md) | Film du crash, réveil, parvis, temple | Prêt pour la production |
| [scene-2_la-cite.md](scene-2_la-cite.md) | Balcon, place | Première version, à préciser |
| [scene-3_la-lune.md](scene-3_la-lune.md) | Esplanade, salle de contrôle | Première version, à préciser |
| [scene-4_temple-air.md](scene-4_temple-air.md) | Promontoire, temple, choix final | Première version, à préciser |
| [scenes-bonus_fins.md](scenes-bonus_fins.md) | Les deux fins : rentrer, rester | Première version, à préciser |

L'histoire complète : [../LORE.md](../LORE.md). Décors et passage dans Unity : [../SCENES_3D.md](../SCENES_3D.md). **Rien n'est codé à ce stade.**

## 1. Décisions prises (31/12/2026)
- Le joueur vit un film : cinématiques, dialogues à déclencher, pensées du personnage.
- Le crash est une **vidéo vue de l'extérieur** : la capsule se perd dans l'espace-temps et s'écrase. Le joueur se réveille ensuite en première personne.
- Le film du crash dure **30 s**.
- Les personnages présents dans les scènes **ne voient pas le joueur** et ne réagissent jamais à lui. Lui seul les voit.
- Tous les personnages deviennent de la **2D animée**, comme dans la scène 2, au fur et à mesure.
- Un petit **point d'interaction** en 2D, discret et identique partout, signale ce qui est utilisable.
- Les mains servent vraiment : quelques objets à **saisir et manipuler** dans chaque scène.
- Le panneau au-dessus de la porte de la capsule affiche **« SORTIE »**.
- Musique et sons **générés**. La musique tourne **en boucle**, adaptée à chaque lieu et cohérente d'une scène à l'autre.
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
- Animation légère : trois images par portrait (repos, bouche ouverte, yeux fermés).
- Âmes anonymes : même panneau, avec une silhouette sans visage.

### Le panneau des figures
- À gauche, le nom et le titre en petit, puis le texte. À droite, le portrait, qui dépasse un peu du cadre en haut.
- Fond sombre légèrement transparent, fin liseré violet, coins ornés d'anneaux ouverts.
- Il s'ouvre en 0,3 s, reste ouvert entre deux répliques de la même figure, puis se referme.

### Le texte lettre par lettre **[Demandé]**
- Tous les textes apparaissent de la première à la dernière lettre, à environ 25 lettres par seconde. Courte pause sur les virgules et les points.
- Les lignes sont calculées à l'avance : un mot ne saute jamais à la ligne pendant qu'il s'écrit.
- Un son très discret accompagne l'écriture, différent pour chaque voix.
- Une pression sur la gâchette affiche tout le texte d'un coup.
- Une fois complet, le texte reste 1,5 s + 0,03 s par caractère.
- Pour les figures, chaque lettre apparaît d'abord comme un signe de leur écriture, puis devient lisible. Sur le parvis de la scène 1, quelques mots manquent encore. Dès le temple, tout est lisible.

### Place dans la vue
- En bas de la vue, à environ 1,3 m et 15 à 20° sous le regard. Plus bas, le texte devient flou dans le casque.
- Le texte suit la tête avec un léger retard. Collé au regard, il fatigue et gêne la lecture.
- Il s'affiche par-dessus le décor, sans jamais le traverser.

### Règles d'écriture
- Deux lignes de 38 caractères au plus, une réplique à la fois.
- Une réplique importante interrompt une réplique facultative, jamais l'inverse.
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

### Génération
- Base commune à chaque demande : « instrumental, ambient, D minor, 60 BPM, sparse, cinematic, no drums, no vocals with lyrics, seamless loop », puis la couleur du tableau. Retirer « no drums » pour la place.
- Générer deux ou trois versions par boucle, les écouter à la suite, garder celles qui vont ensemble.
- Ne jamais citer d'artiste, de film ni de jeu dans la demande.
- Vérifier que l'offre utilisée autorise l'exploitation publique, et garder la preuve de licence.
- Sons : une liste par scène, générés à l'unité, sans musique ni réverbération. La réverbération est ajoutée dans Unity.

## 5. Règles communes

### Confort et sécurité en VR
- En jeu, la caméra n'est **jamais** déplacée, tournée ni secouée. Ce sont les objets, la lumière et le son qui bougent.
- Une cinématique passe sur un **grand écran fixe dans le noir**, posé devant le joueur, jamais collé à sa tête. La caméra du film peut alors bouger sans rendre malade.
- Le joueur est debout et marche vraiment : aucune scène ne le montre assis ou couché.
- Clignotements sous 3 Hz, jamais sur tout le champ de vision. Pas de flash blanc brutal.
- Un objet projeté part toujours à l'opposé du joueur.
- Aucun moment d'action n'est imposé sous un délai. Aucun échec possible.
- Le joueur garde le contrôle de son regard : un son ou une lumière l'attire, sans jamais le forcer.

### Interactions
- Quatre gestes : **toucher** (bout de l'index ou main), **saisir** (prendre, retourner, lâcher, lancer), **tourner** (miroir) et **regarder** (1,5 s). Préférer les gestes de la main au regard quand c'est possible.
- Chaque objet actif porte un **point d'interaction**, le même partout (voir ci-dessous). Pas de flèche ni de texte d'aide.
- Chaque interaction répond en moins de 0,1 s par un son et une lumière, même si le texte vient après.
- Un objet déjà utilisé garde une trace visible et peut être rejoué, sans relancer toute sa séquence.
- Tout est faisable en marchant dans la zone de 15 × 8 m. Rien d'obligatoire à transporter, pas d'inventaire.
- Une interaction facultative ne bloque jamais la suite.

### Point d'interaction **[Demandé]**
- Un petit point plat, en 2D, toujours tourné vers le joueur : un point blanc dans un anneau ouvert, comme les signes de la civilisation. Le même dans toutes les scènes, capsule comprise.
- Discret : environ 2 cm, invisible au-delà de 3 m, il apparaît en fondu à l'approche.
- À portée de main, l'anneau se referme : l'objet peut être touché ou saisi. Pour un objet à regarder de loin, comme les fresques, le point est visible à toute distance et l'anneau se referme pendant le regard.
- Il disparaît pendant l'interaction. Ensuite, il revient plus pâle : l'objet a déjà été utilisé.
- Posé à côté de l'objet, jamais devant un détail important. Caché s'il est derrière un décor.
- Trois points visibles au plus en même temps, les plus proches d'abord.
- Une seule image et un seul matériau pour tous, afin de limiter le coût.

### Objets à saisir
- Deux à quatre par scène, choisis parce qu'ils sont agréables à tenir ou racontent quelque chose.
- Posés entre 0,7 et 1,4 m de haut : le joueur ne se baisse pas jusqu'au sol.
- Fonctionnent à la manette et à mains nues, avec une légère vibration de la manette à la prise.
- Un objet lâché loin ou hors de la zone revient à sa place après 5 s, dans une petite lueur. Il ne peut pas être perdu.
- Un objet ne passe pas d'une scène à l'autre.

### Personnages
- Ils vivent leur vie sans jamais regarder le joueur, s'arrêter pour lui ni lui répondre.
- Seules les trois figures s'adressent à lui, dans leur panneau. Ce sont des mémoires, pas des personnes présentes.
- Les statues restent en 3D : ce sont des objets du décor.

### Son
- Ambiance non localisée très basse, plus quelques sources précises dans l'espace. Le son guide le regard.
- 16 sources simultanées au plus. Musique lue en flux, sons courts en mémoire.
- Priorité au mixage : réplique ou signal important, puis interaction, puis musique, puis ambiance.
- Tout changement d'ambiance se fait en fondu de 2 à 4 s, sauf coupure voulue.

## 6. Le passage d'une scène à l'autre
- 8 à 10 s de noir habité : poussières violettes, quatrième note du motif, une phrase. Il couvre le chargement.
- La boucle de la scène quittée s'éteint, celle de la scène suivante commence avant l'image.
- Le téléporteur mineur garde son fondu court.

## 7. Idées écartées ou reportées
- **Écartées** : caméra secouée en jeu, inventaire, habitants qui réagissent au joueur, journal à lire, énigme obligatoire, personnage guide permanent.
- **Reportées** : voix off, hublot intérieur, extincteur utilisable, détails qui changent quand on recommence après la fin « rester », retour vidéo pour les spectateurs.
