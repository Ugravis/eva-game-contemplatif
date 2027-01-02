# Scènes bonus : les deux fins

Règles communes, voix et musique : [global.md](global.md). Histoire : [../LORE.md](../LORE.md). Choix du portail : [scene-4_temple-air.md](scene-4_temple-air.md).

**État au 01/01/2027 : faites dans Unity (décor, lumières, textes, interactions, sons), à valider dans le casque.**

**[Demandé, 01/01/2027]** Deux petits décors recyclés, moins grands que les autres, de 45 à 60 s chacun. Ils remplacent les premières versions (le chantier de l'anneau, la statue sur le socle).

**[Demandé, 01/01/2027]** Les deux fins **attendent vraiment le geste du joueur**, aussi longtemps qu'il le faut. Ensuite : fondu au noir, musique de fin, nom du jeu monumental et sans panneau, crédits et remerciements, puis bouton « Revenir au menu » à viser. Tout est remis à zéro pour le joueur suivant.

## Fin 1 : rentrer

**Ce que le joueur ressent** : le calme de chez soi, puis un léger vertige.
**Idée** : l'appel du début revient, et cette fois c'est au joueur de répondre.

**Décor** : la capsule de la scène 1, réparée, de nuit sous la pluie **[Demandé]**. Lumière chaude. La porte a maintenant un hublot : des gouttes coulent sur la vitre, devant une ville éclairée. Une caisse au milieu porte un livre de la cité et une radio.

| Moment | Ce qui se passe |
|---|---|
| Arrivée | Pluie sur la coque. Écrans verts : **« RETOUR TERRE : CONFIRMÉ. »** **[Demandé]**, coque intacte, dehors nuit et pluie, signal reçu |
| 2 s | **E5-01** Joueur : « Il pleut. Je suis rentré. » |
| Dès 8 s | La radio grésille toutes les 7 s, son voyant clignote |
| Livre **[Demandé]** | Saisir, feuilleter : quatre pages. **E5-02** Joueur : « Alors c'était vrai. » |
| Radio **[Demandé]** | La prendre. **E5-03** La radio : « Il y a quelqu'un ? » **E5-04** Joueur : « Oui. Je suis là. » |
| Fin | Motif complet, fondu au noir de 4 s, écran de fin |

- **[Demandé, 01/01/2027]** Sans geste, rien ne finit : la radio appelle toutes les 7 s jusqu'à ce que le joueur la prenne.
- Le joueur reste dans la capsule : la porte est fermée, le joystick est limité.

## Fin 2 : rester

**Ce que le joueur ressent** : il fait enfin partie de ce monde.
**Idée** : dans tout le jeu, personne ne voit le joueur. Ici, tout le monde le regarde.

**Décor** : la place de la scène 2 à l'aube, moins éclairée **[Demandé]**. Le joueur arrive au centre du grand médaillon. Vingt et une personnes sont tournées vers lui, sur deux rangs, tout autour **[Demandé]**. Naëm, Ilvane et Téour sont au premier rang. Visages graves.

| Moment | Ce qui se passe |
|---|---|
| 3 s | Elles saluent, la main levée, l'une après l'autre **[Demandé]** |
| 4 s | **E6-01** Ilvane : « Bienvenue chez toi. » Puis Naëm (**E6-02**) et Téour (**E6-03**) |
| 21 s | Bulle « Lever la main pour saluer » |
| Salut **[Demandé]** | Le joueur lève une main à hauteur du visage, 0,6 s. Elle doit d'abord avoir été basse : une main déjà en l'air ne compte pas. Tous saluent de nouveau. **E6-04** Joueur : « Bonjour, alors. » |
| Fin | Motif complet, fondu au noir, écran de fin |

- **[Demandé, 01/01/2027]** Sans geste, rien ne finit : la foule salue de nouveau toutes les 13 s, et l'invite revient devant le joueur s'il s'en détourne.
- **[Demandé, 01/01/2027]** Bras levés entiers : la planche du salut (`S5_Salut.png`) a été refaite, avec une marge autour de chaque dessin.
- C'est le seul endroit du jeu où les personnages voient le joueur. Elles gardent le style « Reflet ».

## Dans Unity
- Décors : `Editor/ConstruireFins.cs`. Capsule, hublot, ville, radio et foule : `Editor/ConstruireNarrationFins.cs`. Récits : `RecitRetour.cs` et `RecitAube.cs`.
- Menu `EVA`, « Reconstruire les deux fins » : refait les décors, **relancer ensuite le précalcul des lumières**. Images de contrôle : « Images des deux fins ».
- Images : `scenes/_commun/scripts/scene5.py` (écrans, façades, gouttes, ciel de nuit) et `passants.py S5` (planche du salut).
- Essais : menu `EVA`, « Tester la fin Rentrer » et « Tester la fin Rester » (images dans `Temp/essai_scenes`).

## Premières versions, écartées
- **« Le témoin »** : dehors, un chantier dressait le premier anneau des humains.
- **« Le dernier socle »** : le joueur devenait une statue, puis une nouvelle capsule tombait du ciel.
