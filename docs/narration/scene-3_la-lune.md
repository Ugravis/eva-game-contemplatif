# Scène 3 : la lune

Règles communes, voix et musique : [global.md](global.md). Histoire : [../LORE.md](../LORE.md). Décor : [../SCENES_3D.md](../SCENES_3D.md).

**État au 01/01/2027 : faite dans Unity (textes, interactions, sons, musique, bandeau), vérifiée par l'essai automatique. À valider dans le casque.**

**Ce que le joueur ressent** : vertige, silence, puis culpabilité.
**Ce qu'il apprend** : ce peuple a voulu aller trop loin. Sa machine a fendu sa propre planète.
**Contraste** : après la foule, plus un bruit. Les habitants sont des silhouettes figées.

## Déroulé
Les lignes marquées ● viennent seules, même si le joueur ne touche à rien **[Demandé]**.

1. **Arrivée sur l'esplanade.** Annonce « Scène 3/4 : La lune, zone 1 : l'esplanade ». Trois secondes et demie de silence, avec seulement des vibrations graves. ● **L-01** Joueur : « Non… La ville. »
2. **Les silhouettes.** Elles regardent toutes la planète. **[Demandé, 01/01/2027]** La planète et l'énergie qui la détruit sont en **3D** et bougent sans arrêt, très lentement : les plaques s'écartent, l'énergie monte dans la fissure, les débris dérivent. Chacune refait sans fin son dernier geste. **[Demandé, 02/01/2027]** Les morceaux de la planète vont et viennent très légèrement : on ne le voit que si l'on fait attention.
   - ● **G-01** Téour, à 13 s : « Je suis Téour. J'ai veillé sur ce qui restait. »
   - ● **G-02** Joueur : « Ces gens n'ont pas bougé depuis ce jour-là. »
3. **La salle des commandes** **[Demandé, 01/01/2027 : nom de la zone]**.
   - ● **G-03** Téour, à 4 s : « Ici, nous avons enfin répondu à l'appel. »
   - ● **G-04** Téour : « Trop fort. L'anneau a cédé, et notre monde avec lui. »
4. **Moment fort : le dernier instant.** **[Demandé, 01/01/2027]** Le joueur pose la main sur la console et revit la fin, sur la vraie planète, juste au-dessus des écrans. Un souffle, pas un flash : le blanc monte en 1,5 s.

   | Temps | Ce qui se passe |
   |---|---|
   | 0 s | La salle s'assombrit. La planète se referme et redevient entière |
   | 3,5 s | Les écrans s'affolent, avec des bips d'alarme |
   | 8 à 11 s | Les écrans meurent un à un, le son s'étouffe |
   | 5 à 13,5 s | La planète se fissure de violet, depuis le point d'impact. Grondement grave |
   | 13,5 s | Silence, une seconde |
   | 14,5 s | Un blanc doux monte |
   | 16 s | Choc sourd, acouphène léger qui baisse en 6 s, cœur et souffle du joueur |
   | 17,5 s | L'image revient : planète brisée, morceaux qui s'éloignent, salle presque noire |

   **[Demandé, 02/01/2027]** Moment plus dramatique et jamais sans son : musique dédiée (`Musique_Instant`), rupture, tremblement de la salle, poussière, onde de choc et vibrations des manettes. À la fin, la planète **garde sa version la plus brisée**. Elle ne se referme que si le joueur relance la console.
   | 23 s | Une seule voix, celle du joueur |
   | 26 à 31 s | La salle revient |

   - ● **L-04** Téour, à 6 s : « Nous sommes là. »
   - ● **L-06** Joueur, à 23 s, dans le noir : « C'est à moi qu'ils parlaient. »
5. **Départ.** ● **L-02** Joueur : « Où vont-ils, tous ? »

## Interactions

| Lieu | Objet | Geste | Réponse |
|---|---|---|---|
| Esplanade | Livre de Téour | Poser la main | **L-03** Téour : « Demain, nous répondrons. Assez fort pour être entendus. » |
| Esplanade | Marteau et sonde du camp | Saisir, lâcher | Chute lente : gravité de la lune. Ils restent où ils tombent **[Demandé]**. **L-08** « Même la chute est lente, ici. » |
| Esplanade | Table de lumière des abris **[Demandé]** | Appuyer de la main | En dix secondes : la planète cède, chacun court, les pierres tombent. Ceux qui sont sous les dômes vivent, les autres deviennent cendre. Puis les vrais abris s'éclairent au loin. **L-13** Téour : « Sous les dômes, on survivait. Il n'y avait pas assez de place. » |
| Esplanade | « Journal du Veilleur », sur une caisse près des abris **[Demandé]** | Saisir, feuilleter | Six pages, du jour 1 à la dernière |
| Esplanade | Longue-vue **[Demandé]** | Prendre, porter à l'œil | Une phrase dit quoi viser **[Demandé, 01/01/2027]**. Le vrai ciel, grossi, avec la planète en 3D. La fissure de près, villes éteintes. **L-07** « Il y avait des lumières, là-bas. » |
| Esplanade | Pupitre. Sa pierre est maintenant dans la marge, à droite de l'écran **[Demandé]** | Appuyer de la main | L'écran montre la planète brisée. **L-12** « Encore allumé. Après tout ce temps. » |
| Esplanade | Astromobile (hors de portée) | Regarder | **[Demandé, 01/01/2027]** Le moteur tousse et se lance, les phares s'allument, les roues tournent sur place, puis tout meurt en 8 s. Son refait. **L-11** « Presque vide. Comme tout le reste. » |
| Salle | Console du centre | Appuyer de la main | Le dernier instant |
| Salle | Quatre cristaux du casier | Saisir, poser dans l'anneau lumineux de la console | **L-10** « C'est froid. Il y a quelque chose dedans. » Posé, il rejoue un souvenir sonore de la cité. **L-09** « On dirait… la place. Le marché. » Un seul à la fois : le précédent rentre au casier |
| Salle | Planétaire (hors de portée) | Regarder | **[Demandé]** La salle s'assombrit, un cercle violet encadre une planète et la suit jusque devant le joueur. Elle s'arrête et s'éteint, une onde part, les écrans s'affolent, les autres continuent sans elle. **L-05** « Celle-là, c'était chez eux. » |
| Salle | Quatre reliefs (hors de portée) | Regarder | Ils s'éclairent, et restent un peu plus clairs |

### Les quatre reliefs
Numérotés de 1/4 à 4/4 dans le panneau **[Demandé, 01/01/2027]**.

| Id | Relief | Texte de Téour |
|---|---|---|
| R-1 | La foule fête l'anneau | Notre plus grand anneau. Nous étions si fiers. |
| R-2 | Le rayon part vers la planète | Nous avons répondu de toutes nos forces. |
| R-3 | L'anneau éclate, la planète se fend | L'anneau a cédé. Notre monde aussi. |
| R-4 | Une personne seule sous un anneau brisé | Je suis resté. Quelqu'un devait le graver. |

## Ambiance sonore
- **Esplanade** : vibrations graves, craquement très lointain de la planète.
- **[Demandé, 01/01/2027]** Le frottement continu du fond sonore est retiré : c'était la boucle de respiration.
- **Salle** : bourdonnement, pierres qui se frôlent, mécanisme du planétaire.
- **Musique** : « Esplanade », puis « Salle », très basses. Aucune pendant le dernier instant.

## Silhouettes **[Demandé]**
- En 2D, comme les habitants de la cité : huit attitudes. **[Demandé]** Elles bougent plus : un grand geste lent chacune (appeler, se protéger, prier, tendre la main), en six images. Planches `S3_Figes_A` et `S3_Figes_B`, haute définition.
- Elles s'effacent en douceur quand le joueur les traverse.

## Règles gardées
- Dernier instant : tout par la lumière et le son. Pas de flash, clignotements sous 3 Hz, écrans affolés compris.
- Ne pas accuser le joueur trop directement : L-06 suffit, la scène 4 apporte l'apaisement.
