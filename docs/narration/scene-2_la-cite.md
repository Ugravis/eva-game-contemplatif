# Scène 2 : la cité

Règles communes, voix et musique : [global.md](global.md). Histoire : [../LORE.md](../LORE.md). Décor : [../SCENES_3D.md](../SCENES_3D.md).

**État au 01/01/2027 : faite dans Unity (textes, interactions, sons, musique, bandeau), vérifiée par l'essai automatique. À valider dans le casque.**

**Ce que le joueur ressent** : émerveillement, chaleur, envie de rester.
**Ce qu'il apprend** : ce peuple est curieux, joyeux et sûr de lui. Son grand anneau regarde déjà vers la lune.
**Contraste** : après une ruine vide et silencieuse, une ville pleine de vie.

## Déroulé
Les lignes marquées ● viennent seules, même si le joueur ne touche à rien **[Demandé]**.

1. **Arrivée dans la pièce.** Annonce « Scène 2/4 : La cité, zone 1 : le balcon ». On entend la ville avant de la voir, sans musique.
   - ● **B-01** Joueur, à 2 s : « Des gens. Enfin. »
   - ● **K-01** Ilvane, à 9 s : « Nos aînés ont traversé l'anneau. Nous avons bâti cette ville. »
   - ● **K-02** Joueur : « Le même peuple. Des siècles plus tard. »
2. **Le balcon.** **[Demandé]** Quand le joueur passe la porte et découvre la ville, un thème plus grandiose monte pendant 14 s, puis la boucle du balcon prend la suite. Cinq secondes plus tard, un vaisseau passe au-dessus de lui, puis toutes les 80 s.
3. **Moment fort.** Quand le joueur regarde le grand anneau, sa ligne violette s'allume en huit arcs, une note chacun. Une clameur monte de la ville. Sans regard, l'anneau s'allume seul après 32 s de balcon.
   - ● **B-02** Ilvane : « Ce soir encore, nous cherchons qui a parlé. »
4. **La place.** Au milieu de la foule.
   - ● **K-03** Ilvane, à 5 s : « Un appel nous a menés ici. Nous lui devons une réponse. »
   - ● **K-04** Joueur : « Une réponse… à mon appel. »
   - ● **K-05** Ilvane, à 36 s : « Un autre anneau attend sur la lune. Il parlera pour nous. »
5. **Départ.** Téléporteur majeur, quatrième note du motif. ● **B-03** Joueur : « La lune. Bien sûr. »

## Interactions

| Lieu | Objet | Geste | Réponse |
|---|---|---|---|
| Pièce | Maquette de la ville | Appuyer de la main sur la pierre à la main violette | **[Demandé]** Le violet part du pied de la ville, **suit les rues et monte** jusqu'au portail de la maquette, qui s'allume et envoie son rayon vers une petite lune texturée. **B-05** Ilvane : « De la lune, notre voix portera plus loin. » |
| Pièce | Table de la maquette **[Demandé]** | Tenir le bord, tourner | Elle suit la main et garde un peu d'élan |
| Pièce | Seconde pierre de la table **[Demandé]** | Appuyer | Les noms des bâtiments importants s'affichent au-dessus d'eux. Une seconde pression les cache |
| Pièce | Petit vaisseau, au-dessus de la maquette | Saisir | Il ronronne. **[Demandé]** Lâché, il fait un tour et demi de la ville, puis reprend sa place. **B-09** « Il ronronne. Comme un petit animal. » |
| Pièce | Globe (hors de portée) | Regarder | Il tourne plus vite. **B-14** « Ce n'est pas la Terre. Vraiment pas. » |
| Pièce | Bibliothèque (hors de portée) | Regarder | Un livre sort du rayon, puis reprend sa place. **B-13** « Des cartes du ciel. Il y en a des centaines. » |
| Pièce | Grand plan de la ville **[Demandé, 01/01/2027]** | Toucher | Un dessin violet s'y allume. **D-01** Ilvane : « Ma ville, vue d'en haut. Cent trente dessins avant celui-ci. » |
| Pièce | Plan des lampes **[Demandé, 01/01/2027]** | Toucher | Un dessin violet s'y allume. **D-02** Ilvane : « Une lampe par fenêtre. C'est moi qui les ai demandées. » |
| Pièce | Note du bureau **[Demandé, 01/01/2027]** | Toucher | Un dessin violet s'y allume. **D-03** « Une note : « Ne pas déranger. Même pour manger. » » |
| Balcon | Trait vers la lune **[Demandé, 01/01/2027]** | Toucher | Un dessin violet s'y allume. **D-04** « Un trait, de la ville à la lune. Et un seul mot : « Demain. » » |
| Pièce | Plan roulé, sur le bureau **[Demandé, 02/01/2027]** | Saisir, puis tirer pour dérouler (`Rouleau.cs`) | Le dessin du premier Grand Anneau apparaît, tache de vin comprise. **D-05** Ilvane : « Mon premier anneau, dessiné sur une nappe de noce. Même la tache est recopiée. » Remplace les rouleaux que l'on regardait de loin, jugés sans aucun sens |
| Balcon | « L'architecte du balcon », sur le banc de pierre **[Demandé, 01/01/2027]** | Saisir, feuilleter | Ilvane au travail, racontée par Edrin, qui apprend le métier à ses côtés |
| Balcon | Livre ouvert | Poser la main | Ses signes s'allument. **B-04** Ilvane : « Depuis mille ans, une phrase. Et personne pour la signer. » |
| Balcon | Livre de la table | Saisir | **B-15** « Des calculs. Et dans la marge, un dessin d'enfant. » |
| Balcon | Longue-vue **[Demandé]** | Prendre, porter à l'œil | **[Demandé, 01/01/2027]** Une phrase invite à viser la lune ; une fois trouvée, une autre explique ce qu'on y voit. Cercle entouré de noir, effet de lentille. La lune montre un anneau en chantier. **B-06** « Ils y sont déjà. » |
| Place | Grand médaillon | Se placer au centre | Trois cercles s'allument sous ses pieds. **B-07** « Personne ne me voit. » |
| Place | Petit étal : pot, pain, fruit | Saisir | **B-11** « Fait à la main. On sent les doigts. » **B-10** « Encore tiède. Ça sent bon. » **B-12** « Je ne connais pas ce fruit. Il est lourd. » Le marchand ne remarque rien. **[Demandé, 01/01/2027]** Il est à côté de son étal, hors du buisson |
| Place | Café | S'approcher ou regarder | La vaisselle et la musique se rapprochent. **B-08** « Une table entre amis. Ça fait du bien à voir. » |
| Place | Harpe posée sur le tapis **[Demandé]** | Toucher les cordes | Une note par corde |
| Place | « Petite histoire de notre cité », sur le banc **[Demandé]** | Saisir, feuilleter | Six pages courtes, par une allumeuse de lampes |

Sans nom de voix, c'est le joueur qui parle.

## Ambiance sonore
- **Pièce** : horloge, bois qui craque, ville étouffée. **Balcon** : vent, cascades, cloches lointaines. **Place** : pas, vaisselle, étals, cloches, oiseaux, un luth. **[Demandé]** Plus aucune fausse voix.
- **Musique** : « Balcon », puis « Place », sur la même harmonie.

## Habitants
- Images plates animées, planches de 4096 pixels : deux fois plus fines qu'avant **[Demandé]**.
- Le joueur les traverse : ils s'effacent en douceur à moins d'un mètre.
- Un petit étal et son marchand ont été ajoutés dans la zone du joueur (`cite_v7.blend`), car les autres étals étaient hors de portée.

## Vie dans la zone du joueur **[Demandé]**
- Sur la place : tapis et coussins avec la harpe, caisses, paniers, pots de fleurs, marelle dessinée au sol, guirlandes de lampes sur quatre mâts, feuilles qui tombent. **[Demandé, 01/01/2027]** Oiseaux fins, violets et ocre, à longue queue : sept tournent dans le ciel, un seul est au sol et un sur un mât. 5 600 triangles, loin des deux dalles de passage.

## À décider plus tard
- La maquette s'allume par une onde, pas fenêtre par fenêtre : effet plus lisible, et moins coûteux.
