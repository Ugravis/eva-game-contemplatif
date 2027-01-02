# Scène 4 : temple air

Règles communes, voix et musique : [global.md](global.md). Histoire : [../LORE.md](../LORE.md). Décor : [../SCENES_3D.md](../SCENES_3D.md).
La suite des deux portails : [scenes-bonus_fins.md](scenes-bonus_fins.md).

**État au 01/01/2027 : faite dans Unity (textes, interactions, sons, musique, bandeau), vérifiée par l'essai automatique. À valider dans le casque.**

**Ce que le joueur ressent** : paix, gratitude, puis hésitation devant le choix.
**Ce qu'il apprend** : après la chute, les âmes marchent vers la lumière. Personne ne lui en veut.
**Contraste** : après le froid de la lune, une lumière dorée et des voix.

## Déroulé
Les lignes marquées ● viennent seules, même si le joueur ne touche à rien **[Demandé]**.

1. **Le promontoire.** Annonce « Scène 4/4 : Le temple des airs, zone 1 : le promontoire ». Le chœur est là dès l'arrivée. Aucune réplique pendant 8 s.
   - ● **V-01** Joueur, à 8 s : « Ils sont tous là. »
   - ● **J-01** Naëm, à 20 s : « Après la chute, nos âmes ont pris ce chemin. »
   - ● **J-02** Joueur : « Le temple, la cité, la lune… Ils sont venus jusqu'ici. »
2. **Le temple.** Le cortège monte vers l'anneau, de chaque côté. D'autres âmes se prosternent.
3. **Moment fort : la rencontre.** Quand le joueur atteint le grand médaillon (ou après 45 s), la musique et le murmure se taisent, puis une musique bien plus grandiose monte (**[Demandé, 01/01/2027]**, `Revelation`, 24 s, sommet à 7 s). Le cortège continue sans le voir. Les trois figures apparaissent et le regardent.
   - **[Demandé, 02/01/2027]** Plus aucun trou de musique : après le sommet, `Musique_Rencontre` prend le relais en boucle sous tout le dialogue.
   - ● **V-02** Naëm : « Te voilà. »
   - ● **V-03** Ilvane : « Nous avons mis longtemps à te répondre. »
   - ● **J-03** Téour : « Tu n'y es pour rien. Tu cherchais quelqu'un. »
   - ● **J-04** Joueur : « …Et il y avait quelqu'un. »
   - ● **J-05** Naëm : « Deux portes sont ouvertes. Rentrer, ou rester. »
4. **Le chemin suspendu.** Facultatif. Au bout, face à la lumière, le motif complet est joué pour la première fois. **J-08** Joueur : « La quatrième note. C'était donc une réponse. »
5. **Le choix.** Après la rencontre, les deux dalles respirent plus fort. Rentrer à gauche, rester à droite, en sortant du temple vers l'anneau.

## Le choix

| Portail | Son à l'approche | Texte |
|---|---|---|
| Rentrer (capsule réparée) | Pluie sur un toit, voiture au loin, une porte qui s'ouvre | **V-04** Joueur : « J'ai promis une semaine. » |
| Rester (quartier de la cité) | Place animée, musique, eau | **V-05** Joueur : « Ici, on m'attendait. » |

- V-04 répond à la photo de la capsule, en scène 1.
- Le choix se fait par la dalle. La charge dure 4 s au lieu de 2, pour laisser le temps de renoncer.
- Aucun des deux choix n'est présenté comme le bon.

## Interactions

| Lieu | Objet | Geste | Réponse |
|---|---|---|---|
| Temple | Trois lanternes, sur des socles au bord du passage | Saisir | Elle s'allume et livre un souvenir, à tour de rôle. Lâchée, elle monte vers la lumière ; une autre prend sa place. Panneau « Une âme » : **V-06** « Je construisais des ponts. » **V-07** « J'habitais près de l'eau. » **V-08** « J'étais là, le dernier jour. » |
| Temple | Stèle gravée | Poser la main | Ses signes s'allument. **V-09** Téour : « Rien n'est perdu de ce qui a été dit. » |
| Partout | Quatre vasques | Passer la main au-dessus de la flamme | La flamme devient violette. **[Demandé, 01/01/2027]** La flamme violette entoure la jaune, sans la traverser. **J-06** « Elle ne brûle pas. » |
| Promontoire | Bord du vide | Regarder en bas | Le vent monte, des lueurs s'élèvent des nuages. **J-07** « C'est haut. Et pourtant, je n'ai pas peur. » |
| Promontoire | Longue-vue **[Demandé]** | Prendre, porter à l'œil | Le temple en bas, tel qu'il est, sans image ajoutée. **J-09** « Tout en bas… Un autre temple. » |
| Promontoire | « Registre des arrivées », sur un pupitre de pierre près de la longue-vue **[Demandé, 01/01/2027]** | Saisir, feuilleter | Ce que chacun portait en arrivant. **J-11** « Un registre. Il reste une ligne vide. » **[Demandé, 02/01/2027]** Pupitre déplacé à côté du téléporteur |
| Temple | « Lettres sans adresse », sur le premier socle du chemin **[Demandé]** | Saisir, feuilleter | Six lettres courtes adressées à la voix qui appelait. La dernière page est blanche : « Elle est à toi. » |

## Ambiance sonore
- **Promontoire** : vent doux, chutes d'eau très loin, chœur porté par l'air.
- **Temple** : pas légers, lanternes qui tintent, souffle grave de l'anneau.
- **Musique** : « Promontoire », puis « Temple air ».

## Silhouettes **[Demandé]**
- En 2D animée : marche lente, lanterne, offrande, prosternation. Planches `S4_Cortege` et `S4_Recueil`, haute définition.
- Elles marchent toujours vers l'anneau : elles apparaissent au début du chemin et s'effacent au bout.
- Naëm, Ilvane et Téour sont debout face au joueur pendant la rencontre, et restent ensuite.

## Place du téléporteur du promontoire
- Question posée : il est derrière, dans un coin. **Laissé là** : un téléporteur garde la même place dans la salle réelle d'une zone à l'autre. Le déplacer oblige à déplacer aussi l'arrivée dans le temple, à refaire les lumières, et le mettrait entre le joueur et la vue du temple.

## À tester
- Le chemin est au-dessus du vide : essayer avec des personnes sensibles au vertige, et ne jamais obliger à y aller.
