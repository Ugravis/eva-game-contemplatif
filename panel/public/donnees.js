// Ce que le panneau sait du jeu : lieux, couleurs, noms des objets, choses cachees.
export const LIEUX = {
  S1_TempleTerre: { rang: 0, nom: 'Le temple ancien', zones: ['Le parvis', 'La nef'], teinte: '#d99a58', fil: ['#6b4327', '#d99a58', '#f3d9a4'] },
  S2_Cite: { rang: 1, nom: 'La cité', zones: ['Le balcon', 'La place'], teinte: '#f0b9a0', fil: ['#7a3f5c', '#e79a86', '#ffe0bd'] },
  S3_Lune: { rang: 2, nom: 'La lune', zones: ["L'esplanade", 'La salle des commandes'], teinte: '#8f9bd8', fil: ['#232a55', '#7f8ccf', '#dfe4ff'] },
  S4_TempleAir: { rang: 3, nom: 'Le temple des airs', zones: ['Le promontoire', 'Le temple'], teinte: '#e8b56a', fil: ['#8a4a86', '#eaa46c', '#ffeec4'] },
  S5_FinRentrer: { rang: 4, nom: 'Rentrer', zones: ['La capsule'], teinte: '#7fb6c9', fil: ['#16303d', '#5f9db3', '#d3f0f7'] },
  S5_FinRester: { rang: 4, nom: 'Rester', zones: ['La place, à l\'aube'], teinte: '#f2a7b5', fil: ['#5a2d57', '#e08aa0', '#ffe3d2'] },
};
export const ETAPES = { Attente: 'Le joueur se prépare', Film: 'Le film du crash', Impact: 'Le choc', Reveil: 'Le réveil', Capsule: 'Dans la capsule', Ejection: 'La porte cède' };
export const VOIX = { joueur: 'La pensée du joueur', radio: 'La radio', ordinateur: "L'ordinateur de bord", naem: "Naëm, l'Écoutante", ilvane: "Ilvane, l'Ingénieure", teour: 'Téour, le Veilleur', ame: 'Une âme' };
/** Ce que l'on ne trouve qu'en cherchant. Nom de l'objet dans le jeu, puis ce qu'en dit le panneau : jamais assez pour gacher la surprise. */
export const CACHES = {
  Livre_Passeur: 'Le carnet du passeur', Barque: 'La dernière barque', Plan_Roule: 'Un plan sur une nappe', Note_Bureau: 'Un mot sur le bureau', Harpe: 'La harpe de la place', Livre_Architecte: "Le cahier de l'apprenti", Livre_Cite: "Le récit de l'allumeuse",
  Livre_Veilleur: 'Le journal du Veilleur', Abris: 'La leçon des abris', Astromobile: 'Un dernier démarrage', Livre_Registre: 'Le registre et sa ligne vide', Livre_Lettres: 'Les lettres sans adresse', Chemin: 'Le bout du chemin', Bord_Du_Vide: 'Regarder en bas', Livre_Retour: 'Un livre qui ne devrait pas être là',
};
