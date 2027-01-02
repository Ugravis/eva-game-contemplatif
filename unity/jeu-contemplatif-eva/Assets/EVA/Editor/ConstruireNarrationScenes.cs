using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEngine;

namespace Eva.Outils
{
    /// <summary>Scenes 2, 3 et 4. Positions dans le monde d'Unity, tirees de cite_v7, lune_v5 et temple-air_v7 (x, z, y de Blender).</summary>
    public static partial class ConstruireNarration
    {
        // ------------------------------------------------------------ Communs
        static (Transform racine, Transform z1, Transform z2, SceneEva eva) Debut(params (string nom, int zone)[] obstacles)
        {
            var ancien = Trouver(Racine); if (ancien) Object.DestroyImmediate(ancien.gameObject);
            var eva = Object.FindFirstObjectByType<SceneEva>(FindObjectsInactive.Include); var racine = new GameObject(Racine).transform; Transform z1 = Vide("Zone_1", racine).transform, z2 = Vide("Zone_2", racine).transform;
            for (int k = 0; k < 2; k++) eva.zones[k].objets = eva.zones[k].objets.Where(o => o).Append(k == 0 ? z1.gameObject : z2.gameObject).ToArray();
            foreach (var (nom, zone) in obstacles) { var o = Trouver(nom); var c = Vide("Obstacle_" + nom, zone == 1 ? z1 : z2, o.position, o.rotation).AddComponent<MeshCollider>(); c.sharedMesh = o.GetComponent<MeshFilter>().sharedMesh; }
            Physics.SyncTransforms();
            foreach (var t in Dalles()) Dalle(t, t.zoneDepart == 0 ? z1 : z2); return (racine, z1, z2, eva);
        }
        static IEnumerable<Teleporteur> Dalles() => Object.FindObjectsByType<Teleporteur>(FindObjectsInactive.Include, FindObjectsSortMode.None).Where(t => !t.arriveeSeule);

        static Interactif PriseNom(string nom, float masse, float choc, string replique)
        {
            var t = Trouver(nom); if (!t) { Debug.LogError("Objet a saisir absent : " + nom); return new GameObject("Absent_" + nom).AddComponent<Interactif>(); } return Prise(t.gameObject, t.GetComponent<MeshFilter>().sharedMesh.bounds, masse, choc, replique);
        }

        /// <summary>Petit objet fabrique ici, pose sur un support et pret a etre pris. Son repere est mis au centre.</summary>
        static Interactif Chose(string nom, Transform p, Vector3 sol, Quaternion rot, Forme f, Color c, float masse, float choc, string replique, Color emission = default)
        {
            Vector3 a = f.v[0], b = a; foreach (var v in f.v) { a = Vector3.Min(a, v); b = Vector3.Max(b, v); } var m = (a + b) / 2f; for (int k = 0; k < f.v.Count; k++) f.v[k] -= m;
            float bas = f.v.Min(v => (rot * v).y); var g = Vide(nom, p, sol + Vector3.up * (.002f - bas), rot); var me = f.Finir(nom); Eclaire(Rendu(g, me, ConstruireScenes.Uni("Chose_" + nom, c, emission)));
            g.GetComponent<MeshRenderer>().sharedMaterial.SetFloat("_Teinte", 1); var i = Prise(g, me.bounds, masse, choc, replique); i.decalagePoint = Quaternion.Inverse(rot) * (Vector3.up * (.045f - bas)); return i;
        }

        /// <summary>Surface gravee : on y pose la main, ses signes s'allument.</summary>
        static Interactif Signes(string nom, Transform p, Vector3 pos, Quaternion rot, float l, float h, string replique, string action)
        {
            var i = Objet(nom, p, pos, rot, Geste.Toucher, new Vector3(l, .07f, h), new Vector3(l * .5f + .05f, .05f, 0)); i.paume = true; i.tenir = .4f; i.action = action; i.replique = replique; i.delaiReplique = .9f; i.son = Son("Fresque"); i.volume = .6f; i.dureeEclat = 6f; i.trace = .12f;
            i.rendu = Rendu(Vide(nom + "_Signes", i.transform, new Vector3(0, .004f, 0), Quaternion.Euler(90f, 0, 0)), Plat(nom, l, h, new Rect(0, 0, 1, 1)), Interface("Signes_Graves", Tex("Interface_Signes"), 3012, false, true)); i.propriete = "_Couleur"; i.eteint = new Color(.5f, .25f, 1.1f, 0f); i.allume = new Color(1.1f, .62f, 2.2f, .95f); return i;
        }

        /// <summary>Plan de l'architecte : comme Signes, mais le trait du dessin lui-meme s'allume. case_ : colonne dans Interface_Plans.</summary>
        static Interactif Plan_(string nom, Transform p, Vector3 pos, Vector3 haut, Vector3 normale, float l, float h, int case_, string replique, string action)
        {
            var i = Signes(nom, p, pos + normale * .006f, Quaternion.LookRotation(haut, normale), l, h, replique, action); i.rendu.GetComponent<MeshFilter>().sharedMesh = Plat(nom, l, h, new Rect(case_ / 4f, 0, .25f, 1f)); i.rendu.sharedMaterial = Interface("Plans_Traits", Tex("Interface_Plans"), 3012, false, false); i.eteint = new Color(.55f, .20f, 1f, .0f); i.allume = new Color(.42f, .10f, .95f, 1f); i.trace = .35f; return i;
        }

        static Interactif Regard(string nom, Transform p, Vector3 pos, float distance, float angle, Vector3 point, string action, string replique, float delai, string son = null)
        {
            var i = Objet(nom, p, pos, Quaternion.identity, Geste.Regarder, Vector3.one * .3f, point); i.distanceRegard = distance; i.angleRegard = angle; i.action = action; i.replique = replique; i.delaiReplique = delai; i.trace = 0f; if (son != null) i.son = Son(son); return i;
        }
        static Interactif Lieu_(string nom, Transform p, Vector3 pos, float haut, string action, string replique, float delai) { var i = Objet(nom, p, pos, Quaternion.identity, Geste.Monter, Vector3.one, Vector3.up * haut); i.action = action; i.replique = replique; i.delaiReplique = delai; return i; }

        const float S2Banc = -58.9f;
        static Color Gris(float g) => new Color(g, g, g, 1f);

        /// <summary>Anneaux de lumiere au sol.</summary>
        static Renderer[] Cercles(string nom, Transform p, Vector3 centre, params float[] rayons)
        {
            var m = LueurDe("Medaillon_Lueur", new Color(.95f, .45f, 2.1f)); return rayons.Select((r, k) => { var f = new Forme(); f.Bande(Vector3.zero, r, .018f, 48, 1f); f.Bande(Vector3.zero, r, .075f, 48, .35f); return (Renderer)Rendu(Vide(nom + "_Cercle_" + (k + 1), p, centre + Vector3.up * .012f), f.Finir(nom + "_Cercle_" + (k + 1)), m); }).ToArray();
        }

        static Mesh Boule(string nom, float r, int n)
        {
            var f = new Forme(); var p = new List<(float, float)>(); for (int k = 0; k <= 6; k++) { float a = -Mathf.PI / 2 + k * Mathf.PI / 6; p.Add((k == 0 || k == 6 ? 0f : Mathf.Cos(a) * r, Mathf.Sin(a) * r)); } f.Tour(n, 1f, p.ToArray()); return f.Finir(nom);
        }

        static Ambiance Ambiance_(Transform racine, out System.Func<string, Vector3, Transform> place) { var l = Vide("Sources", racine).transform; place = (n, p) => Vide(n, l, p).transform; return Vide("Ambiance", racine).AddComponent<Ambiance>(); }

        // ------------------------------------------------------------ Scene 2 : la cite
        public static void Scene2()
        {
            // Ce qui bouge quitte le decor avant que les formes a toucher soient relevees.
            var ville = Detacher("S2_Piece_Fixe_Avant", EstVille, "Maquette_Ville"); Detacher("S2_Balcon_Details", b => Dedans(b, new Vector3(-3.3f, -.05f, 5.5f), new Vector3(-2.0f, 2.3f, 7.3f)), null);
            var (racine, z1, z2, eva) = Debut(("S2_Piece_Fixe_Avant", 1), ("S2_Piece_Fixe_Fond_Est", 1), ("S2_Piece_Fixe_Fond_Ouest", 1), ("S2_Balcon_Details", 1), ("S2_Tour_Fixe", 1), ("S2_Place_Fixe", 2), ("S2_Ville_Secteur_Ouest_Sud", 2), ("S2_Place_Details", 2));
            var re = Vide("Recit", racine).AddComponent<RecitCite>(); re.clameur = Son("Clameur"); re.quatrieme = Son("Motif_4"); re.sonPage = Son("Page"); re.decouverte = Son("Musique_Decouverte");
            var mobiles = Object.FindFirstObjectByType<Circulation>(FindObjectsInactive.Include).mobiles;

            // Grand anneau : huit arcs de lumiere sur sa ligne violette.
            re.anneau = Regard("Grand_Anneau", z1, new Vector3(0, 41f, 246f), 400f, 12f, new Vector3(0, 47f, 0), "Regarder le grand anneau", "B-02", 6.2f, "Ligne_Anneau"); re.anneau.volume = 1f; re.arcs = new Renderer[8]; var ma = LueurDe("Anneau_Ligne", new Color(1.5f, .62f, 3.4f)); var an = Vide("Grand_Anneau_Lueur", racine, new Vector3(0, 41f, 242.7f)).transform;
            for (int k = 0; k < 8; k++)
            {
                var f = new Forme(); const float R0 = 37.38f; for (int i = 0; i < 8; i++) foreach (var (r0, r1, g0, g1) in new[] { (-5f, -.7f, 0f, .62f), (-.7f, .7f, 1f, 1f), (.7f, 5f, .62f, 0f) })
                { Vector3 P(int q, float r) { float w = -Mathf.PI / 2 - (k + q / 8f) * Mathf.PI / 4; return new Vector3(Mathf.Cos(w) * (R0 + r), Mathf.Sin(w) * (R0 + r), 0); } int n = f.v.Count; f.Face(Color.white, P(i, r0), P(i, r1), P(i + 1, r1), P(i + 1, r0)); f.c[n] = f.c[n + 3] = Gris(g0); f.c[n + 1] = f.c[n + 2] = Gris(g1); }
                re.arcs[k] = Rendu(Vide("Arc_" + (k + 1), an), f.Finir("Anneau_Arc_" + (k + 1)), ma);
            }

            // Maquette : la main sur la couronne de signes ; la lumiere remonte la ville jusqu'a l'anneau, puis tire vers la petite lune.
            Surface(new Vector3(.39f, 1.5f, -2.7f), new Vector3(.39f, .5f, -2.7f), out var pm, out var nm); re.maquette = Empreinte("Maquette_Main", z1, pm, nm, .068f, new Color(.34f, .29f, .38f)); re.maquette.action = "Poser la main"; re.maquette.son = Son("Maquette_Eveil"); re.maquette.volume = .9f; re.maquette.replique = "B-05"; re.maquette.delaiReplique = 7.2f; re.maquette.dureeEclat = 14f; re.maquette.decalagePoint = new Vector3(-.02f, .03f, -.16f);
            Maquette_(re, z1, ville);

            // Petit vaisseau : copie reduite d'une nacelle de la ville.
            var mn = mobiles.First(m => m.objet.name.EndsWith("_Nacelle")); var sv = mn.objet.GetComponent<MeshFilter>().sharedMesh; const float E = .031f; var pv = Vide("Petit_Vaisseau", z1, new Vector3(.60f, 1.24f, -2.15f), Quaternion.LookRotation(new Vector3(.4f, 0, -1f)) * mn.rotation); pv.transform.localScale = Vector3.one * E;
            var rv = pv.AddComponent<MeshRenderer>(); pv.AddComponent<MeshFilter>().sharedMesh = sv; rv.sharedMaterials = mn.objet.GetComponent<Renderer>().sharedMaterials; rv.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; rv.reflectionProbeUsage = UnityEngine.Rendering.ReflectionProbeUsage.Off; Eclaire(rv);
            var iv = Prise(pv, sv.bounds, .15f, .3f, "B-09"); iv.taille = sv.bounds.size * E; iv.decalagePoint = new Vector3(0, sv.bounds.extents.y + .05f / E, 0); iv.flotte = true; iv.delaiReplique = 1.4f; var va = pv.AddComponent<Vaisseau>(); va.objet = iv; va.ronron = Son("Ronron"); va.centre = TableCite + Vector3.up * .52f; va.rayon = .98f; va.tours = 1.5f; va.nez = Quaternion.Inverse(mn.rotation) * Vector3.forward;

            // Balcon : livre ouvert, livre a prendre, lunette, vaisseau qui passe.
            Surface(new Vector3(-3.606f, 1.4f, 3.41f), new Vector3(-3.606f, .5f, 3.41f), out var pl, out _); Signes("Livre_Ouvert", z1, pl + Vector3.up * .03f, Quaternion.Euler(0, -72f, 0), .42f, .30f, "B-04", "Poser la main");
            var lp = PriseNom("S2_Prise_Livre", .6f, .5f, "B-15"); lp.son = Son("Page"); lp.volume = .5f;
            Surface(new Vector3(-2.7f, 1.2f, 6.2f), new Vector3(-2.7f, -.5f, 6.2f), out var pv0, out _); LongueVue_("Longue_Vue", z1, pv0, new Vector3(1f, 0, .35f), new Color(.52f, .36f, .22f), "B-16", "B-06", new Vector3(.34f, .52f, .84f), 5f, 12f); Lointain("Lune_Lointaine", z1, new Vector3(-2.2f, 1.65f, 5.8f), new Vector3(.34f, .52f, .84f), 14f, "Interface_Lune");
            var mb = mobiles.First(m => m.objet.name.EndsWith("_Barge")); var na = Vide("Navire_Passage", z1); var rn = na.AddComponent<MeshRenderer>(); na.AddComponent<MeshFilter>().sharedMesh = mb.objet.GetComponent<MeshFilter>().sharedMesh; rn.sharedMaterials = mb.objet.GetComponent<Renderer>().sharedMaterials; rn.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; Eclaire(rn); re.navire = na.transform; re.rotationNavire = mb.rotation; re.sonNavire = Son("Vaisseau_Passe");

            // Papiers de l'architecte : deux plans sur la table a dessin, une note sur le bureau, une feuille sur la table du balcon, des rouleaux dans leur pot. Et un livre sur elle, sur le banc.
            {
                float a = Mathf.PI / 2 + .25f, t = 32f * Mathf.Deg2Rad; Vector3 ax = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)), ay = new Vector3(-Mathf.Sin(a), 0, Mathf.Cos(a)), pente = ay * Mathf.Cos(t) + Vector3.up * Mathf.Sin(t), nn = Vector3.up * Mathf.Cos(t) - ay * Mathf.Sin(t), o = new Vector3(-3.35f, .95f, -1.75f) + nn * .066f;
                Plan_("Plan_Ville", z1, o - ax * .40f - pente * .02f, pente, nn, .66f, .84f, 0, "D-01", "Toucher le plan"); Plan_("Plan_Lampes", z1, o + ax * .40f - pente * .025f, pente, nn, .62f, .79f, 1, "D-02", "Toucher le plan");
                Vector3 W(Vector3 c, float yaw, float x, float y) => c + new Vector3(Mathf.Cos(yaw) * x - Mathf.Sin(yaw) * y, 0, Mathf.Sin(yaw) * x + Mathf.Cos(yaw) * y); Vector3 Vers(float yaw) => new Vector3(-Mathf.Sin(yaw), 0, Mathf.Cos(yaw));
                Plan_("Note_Bureau", z1, W(new Vector3(3.1f, .836f, -6.9f), -.12f, -.25f, .22f), Vers(-.02f + Mathf.PI), Vector3.up, .56f, .44f, 2, "D-03", "Lire la note");
                Plan_("Trait_Lune", z1, W(new Vector3(-3.75f, .795f, 3.55f), Mathf.PI / 2 - .12f, -.60f, -.22f), Vers(Mathf.PI / 2 - .42f), Vector3.up, .25f, .31f, 3, "D-04", "Toucher la feuille");
                Rouleau_("Plan_Roule", z1, W(new Vector3(3.1f, .836f, -6.9f), -.12f, .34f, .10f), 75f);
                Surface(new Vector3(3.95f, 1.4f, 3.52f), new Vector3(3.95f, .1f, 3.52f), out var pa_, out _); Livre_("Architecte", z1, pa_, Vector3.right, new Color(.34f, .20f, .46f));
            }

            // Bibliotheque : hors de portee, donc au regard.
            re.objetGlobe = Trouver("S2_Tournant_Globe"); re.globe = Regard("Globe", z1, re.objetGlobe.position, 7f, 7f, new Vector3(0, .48f, 0), "Regarder le globe", "B-14", 1.2f, "Globe_Tourne");
            Surface(new Vector3(4.5f, 1.52f, -2.9f), new Vector3(7.2f, 1.52f, -2.9f), out var pb, out _); var fl = new Forme(); fl.Boite(new Vector3(0, -.15f, 0), new Vector3(.24f, .30f, .055f)); var vl = Vide("Livre_Sorti", z1, pb + new Vector3(.105f, 0, 0)); Eclaire(Rendu(vl, fl.Finir("Livre_Sorti"), ConstruireScenes.Uni("Livre_Sorti", new Color(.50f, .20f, .17f)))); re.objetLivre = vl.transform;
            re.livres = Regard("Bibliotheque", z1, pb, 6.5f, 7f, new Vector3(-.10f, .26f, 0), "Regarder les livres", "B-13", 1.4f, "Page");

            // Place : medaillon, cafe, etal.
            re.medaillon = Lieu_("Medaillon", z2, new Vector3(0, -60f, 150f), .5f, "Se placer au centre", "B-07", 2.5f); Surface(new Vector3(0, -58.5f, 150f), new Vector3(0, -61f, 150f), out var pc, out _); re.cercles = Cercles("Place", z2, pc, .95f, 2.1f, 3.4f); re.sonMedaillon = Son("Medaillon");
            re.cafe = Regard("Cafe", z2, new Vector3(8.3f, -58.9f, 150.6f), 13f, 8f, new Vector3(0, .95f, 0), "Regarder le café", "B-08", 2.5f); re.vaisselle = Son("Vaisselle_1");
            Vector3 Etal(float z) { Surface(new Vector3(-3.50f, -58.3f, z), new Vector3(-3.50f, -60f, z), out var q, out _); return q; }
            var po = new Forme(); po.Tour(14, .92f, (0, 0), (.052f, 0), (.082f, .055f), (.080f, .115f), (.044f, .160f), (.056f, .190f), (.048f, .190f), (.036f, .160f), (.070f, .110f), (.072f, .055f), (0, .015f)); po.Bande(Vector3.up * .09f, .0835f, .002f, 14, .4f); var ip = Chose("Pot", z2, Etal(151.85f), Quaternion.identity, po, new Color(.62f, .33f, .20f), .6f, .5f, "B-11"); ip.poignees = new[] { Cote(.084f, -.010f) };
            var pa = new Forme(); pa.Tour(10, 1f, (0, -.135f), (.030f, -.125f), (.050f, -.08f), (.056f, 0), (.050f, .08f), (.030f, .125f), (0, .135f)); for (int k = 0; k < pa.v.Count; k++) { var v = pa.v[k]; pa.v[k] = new Vector3(v.x * 1.15f, v.y, v.z * .85f); if (Mathf.Abs(v.y) < .09f && v.z > .02f) pa.c[k] = Gris(1.0f); else pa.c[k] = Gris(.82f); } Chose("Pain", z2, Etal(152.32f), Quaternion.Euler(-90f, 25f, 0), pa, new Color(.74f, .47f, .22f), .4f, .25f, "B-10");
            var fr = new Forme(); fr.Tour(10, 1f, (0, -.045f), (.030f, -.040f), (.049f, -.012f), (.046f, .020f), (.026f, .040f), (.006f, .036f), (.004f, .060f), (0, .061f)); for (int k = 0; k < fr.v.Count; k++) if (fr.v[k].y > .037f) fr.c[k] = new Color(.35f, .42f, .20f); var ifr = Chose("Fruit", z2, Etal(152.74f), Quaternion.identity, fr, new Color(.80f, .24f, .14f), .5f, .3f, "B-12"); ifr.poignees = new[] { Cote(.047f, -.005f) };
            foreach (var x in new[] { "Pot", "Pain", "Fruit" }) { var t = z2.Find(x).GetComponent<Interactif>(); t.sonChoc = Son(x == "Pot" ? "Vaisselle_2" : "Choc"); }

            // Le marchand se tient au bout de son etal, du cote du joueur ; derriere l'etal, il n'y a que le bac a fleurs.
            foreach (var h in Object.FindObjectsByType<Habitants>(FindObjectsInactive.Include, FindObjectsSortMode.None)) for (int k = 0; k < h.installes.Length; k++) if (Mathf.Abs(h.installes[k].position.z - 152.3f) < .05f && Mathf.Abs(h.installes[k].position.x + 4.75f) < .05f) { h.installes[k].position = new Vector3(-3.45f, -60f, 153.62f); h.installes[k].regard = new Vector3(-.6f, -60f, 150.6f); EditorUtility.SetDirty(h); }
            VieDeLaPlace(z2); Surface(new Vector3(4.5f, S2Banc, 147.5f), new Vector3(4.5f, -60f, 147.5f), out var pb2, out _); Livre_("Cite", z2, pb2, Vector3.right, new Color(.16f, .36f, .36f));

            // Sons des lieux
            var am = Ambiance_(racine, out var P2); re.ambiance = am; var mus = Son("Musique_Balcon"); var cloches = P2("Cloches", new Vector3(-30f, -15f, 110f));
            am.lieux = new[]
            {
                new Ambiance.Lieu { nom = "Piece", zone = 0, musique = mus, volumeMusique = .55f, musiqueDesLArrivee = false, fond = Son("Ambiance_Atelier"), volumeFond = .7f, salle = AudioReverbPreset.Livingroom, sources = new[] { Boucle("Horloge", P2("Horloge", new Vector3(-5.5f, 1.8f, -7f)), "Horloge", .30f, 9f), Rare("Bois", P2("Bois", new Vector3(0, 3f, -5f)), .22f, 14f, 9f, 22f, 3f, "Bois_1", "Bois_2"), Rare("Cloches", cloches, .25f, 220f, 20f, 45f, 20f, "Cloche_1", "Cloche_2") } },
                new Ambiance.Lieu { nom = "Balcon", musique = mus, volumeMusique = .95f, fond = Son("Ambiance_Balcon"), volumeFond = .75f, sources = new[] { Boucle("Teleporteur", P2("Teleporteur_Mineur", new Vector3(2.5f, .4f, 5.6f)), "Teleporteur", .15f, 7f), Rare("Cloches", cloches, .55f, 220f, 10f, 26f, 20f, "Cloche_1", "Cloche_2") } },
                new Ambiance.Lieu { nom = "Place", zone = 1, musique = Son("Musique_Place"), volumeMusique = .65f, fond = Son("Ambiance_Place"), volumeFond = .75f, salle = AudioReverbPreset.Plain, sources = new[] { Boucle("Cafe", P2("Cafe", re.cafe.transform.position), "Table_Amis", .55f, 12f), Boucle("Teleporteur", P2("Teleporteur_Majeur", new Vector3(-2.3f, -59.5f, 154.9f)), "Teleporteur", .16f, 8f), Rare("Vaisselle", P2("Vaisselle", new Vector3(8.3f, -59f, 150.6f)), .35f, 14f, 6f, 15f, 1f, "Vaisselle_1", "Vaisselle_2"), Rare("Luth", P2("Luth", new Vector3(-9f, -58.5f, 145f)), .30f, 22f, 16f, 34f, 5f, "Cordes"), Rare("Cloches", P2("Cloches_Place", new Vector3(20f, -30f, 200f)), .35f, 120f, 18f, 40f, 10f, "Cloche_1", "Cloche_2") } },
            };
        }

        // ------------------------------------------------------------ Scene 3 : la lune
        static readonly Vector3[] MoyeuxLune = { new Vector3(-5.29f, .32f, .91f), new Vector3(-6.85f, .08f, 2.22f), new Vector3(-7.04f, .09f, -1.21f) };
        static bool Roule(Bounds b) => MoyeuxLune.Any(m => Vector3.Distance(m, b.center) < .66f);
        public static void Scene3()
        {
            Detacher("S3_Esplanade_Fixe", b => Dedans(b, new Vector3(3.2f, -.15f, 5.3f), new Vector3(4.4f, 2.2f, 6.8f)) || Pneu(b) || Crampon(b) && Roule(b), null);
            var (racine, z1, z2, eva) = Debut(("S3_Esplanade_Fixe", 1), ("S3_Lune_Secteur_Sud", 1), ("S3_Palais_Fixe", 2), ("S3_Salle_Fixe", 2)); var re = Vide("Recit", racine).AddComponent<RecitLune>(); re.quatrieme = Son("Motif_4");
            var details = Tex("S3_Details");
            foreach (var h in Object.FindObjectsByType<Habitants>(FindObjectsInactive.Include, FindObjectsSortMode.None)) if (h.planches.Length == 1) { h.installes = h.installes.Select(i => ConstruireScenes.Silhouette(i, i.debut / 16)).ToArray(); h.planches = ConstruireScenes.PlanchesSilhouettes(); EditorUtility.SetDirty(h); }      // scenes construites avant les deux planches

            // Camp du dernier jour : livre de Teour, deux outils, lunette, pupitre encore allume, astromobile.
            Surface(new Vector3(-3.596f, 1.3f, 2.026f), new Vector3(-3.596f, .4f, 2.026f), out var pl, out _); Signes("Livre_Teour", z1, pl + Vector3.up * .03f, Quaternion.Euler(0, -40f, 0), .42f, .30f, "L-03", "Poser la main");
            Vector3 Table(float x, float y) { float a = .55f; var v = new Vector3(-3.35f + x * Mathf.Cos(a) - y * Mathf.Sin(a), 1.3f, 2.2f + x * Mathf.Sin(a) + y * Mathf.Cos(a)); Surface(v, v + Vector3.down, out var q, out _); return q; }
            var ma = new Forme(); ma.Barre(new Vector3(0, -.13f, 0), new Vector3(0, .10f, 0), .0125f, 8, .55f); ma.Barre(new Vector3(0, -.13f, 0), new Vector3(0, -.03f, 0), .0165f, 8, .35f); ma.Boite(new Vector3(0, .09f, 0), new Vector3(.105f, .042f, .042f)); ma.Boite(new Vector3(.066f, .096f, 0), new Vector3(.03f, .03f, .03f), .9f, .6f); var marteau = Chose("Marteau", z1, Table(.06f, -.27f), Quaternion.Euler(-90f, 40f, 0), ma, new Color(.66f, .54f, .38f), .8f, .6f, ""); marteau.poignees = new[] { new Poignee { barre = true, autourY = true, serre = .80f, point = new Vector3(0, -.06f, 0), normale = Vector3.forward } };
            var so = new Forme(); so.Tour(10, .5f, (0, -.10f), (.014f, -.10f), (.017f, -.02f), (.011f, 0)); so.Tour(10, 1f, (.011f, 0), (.024f, .02f), (.024f, .055f), (.010f, .075f), (.004f, .13f), (0, .135f)); var sonde = Chose("Sonde", z1, Table(.56f, -.20f), Quaternion.Euler(-90f, -25f, 0), so, new Color(.60f, .58f, .66f), .4f, .5f, ""); sonde.poignees = new[] { new Poignee { barre = true, autourY = true, serre = .80f, point = new Vector3(0, -.06f, 0), normale = Vector3.forward } };
            re.outils = new[] { marteau, sonde }; foreach (var o in re.outils) { o.action = "Prendre, puis lâcher"; o.sonChoc = Son("Metal_Froid_1"); }
            Surface(new Vector3(3.55f, 1.2f, 5.9f), new Vector3(3.55f, -.8f, 5.9f), out var pv0, out _); LongueVue_("Longue_Vue", z1, pv0, new Vector3(-1f, 0, .35f), new Color(.34f, .31f, .40f), "L-14", "L-07", new Vector3(.30f, .56f, .86f), 12f, 21f); Planete_(racine);
            var pe = new Vector3(3.3089f, 1.0556f, 1.5895f); var ne = new Vector3(-.5557f, .8192f, -.1419f).normalized; var qe = Quaternion.LookRotation(-ne, new Vector3(.4286f, .3098f, .1094f)); var me = pe + qe * new Vector3(.378f, -.02f, 0);      // dans la marge de pierre, a droite de l'ecran
            Surface(me + ne * .4f, me - ne * .2f, out var pp, out var np); re.pupitre = Empreinte("Pupitre_Lune", z1, pp, np, .055f, new Color(.30f, .27f, .36f)); re.pupitre.action = "Poser la main"; re.pupitre.son = Son("Ecran_Eveil"); re.pupitre.replique = "L-12"; re.pupitre.delaiReplique = 1.6f; re.pupitre.dureeEclat = 7f;
            var ecran = Interface("Ecran_Lune", details, 3006, false, false); re.ecranPupitre = Rendu(Vide("Pupitre_Ecran", z1, pe + ne * .004f, qe), Plat("Pupitre_Ecran", .56f, .54f, new Rect(.5f, .5f, .25f, .25f)), ecran);
            re.astromobile = Regard("Astromobile", z1, new Vector3(-6.5f, .7f, 1.1f), 11f, 9f, new Vector3(0, 1.1f, 0), "Regarder le véhicule", "L-11", 6.4f); re.sonMoteur = Son("Moteur_Meurt"); var av = new Vector3(.69f, -.06f, .72f).normalized; var ro = Roues("S3_Esplanade_Fixe", z1, av); re.roues = ro.Select(x => x.roue).ToArray(); re.axes = ro.Select(x => x.axe).ToArray(); var cote = Vector3.Cross(Vector3.up, av).normalized; var mp = LueurDe("Phare", new Color(.55f, .42f, .26f)); re.phares = new Renderer[2];
            var co = new Forme(); for (int i = 0; i < 14; i++) { Vector3 P(int q, float r, float z) { float w = q * Mathf.PI / 7; return new Vector3(Mathf.Cos(w) * r, Mathf.Sin(w) * r, z); } foreach (var (r, d, l, g) in new[] { (.09f, .75f, 3.4f, .46f), (.05f, .42f, 2.8f, .42f) }) { int n = co.v.Count; co.Face(Color.white, P(i, r, 0), P(i, d, l), P(i + 1, d, l), P(i + 1, r, 0)); co.c[n] = co.c[n + 3] = Gris(g); co.c[n + 1] = co.c[n + 2] = Gris(0f); } co.Face(Color.white, P(i, 0, .01f), P(i, .09f, .01f), P(i + 1, .09f, .01f)); }
            for (int k = 0; k < 2; k++) re.phares[k] = Rendu(Vide("Phare_" + (k + 1), z1, new Vector3(-5.72f, .52f, 1.99f) + cote * (k == 0 ? -.42f : .42f), Quaternion.LookRotation(av)), co.Finir("Phare"), mp);

            Abris_(z1); Surface(new Vector3(-3.4f, 1.7f, -5.4f), new Vector3(-3.4f, .6f, -5.4f), out var pvj, out _); Livre_("Veilleur", z1, pvj, Vector3.left, new Color(.30f, .26f, .40f));

            // Salle : console du centre, ses trois ecrans, et le logement du cristal.
            Surface(new Vector3(1.9f, 4.5f, 155.10f), new Vector3(1.9f, 3.80f, 155.66f), out var pc, out var nc); re.console = Empreinte("Console", z2, pc, nc, .080f, new Color(.34f, .30f, .42f)); re.console.action = "Poser la main"; re.console.dureeEclat = 12f; re.acouphene = Son("Acouphene"); re.instant = Son("Dernier_Instant"); re.bips = Son("Bips_Instant"); re.musiqueInstant = Son("Musique_Instant"); re.rupture = Son("Rupture"); re.tremblement = Son("Salle_Tremble");
            re.poussiere = Particules("Poussiere_Plafond", z2, new Vector3(1.9f, 7.6f, 153.2f), 90, 5f, .016f, new Color(.62f, .55f, .70f), true, new Vector3(7f, .4f, 5f)); { var mp0 = re.poussiere.main; mp0.gravityModifier = .10f; var ep0 = re.poussiere.emission; ep0.rateOverTime = 20f; }
            var haut = Quaternion.Euler(8f, 0, 0); re.ecrans = new Renderer[3];
            foreach (var (k, p, lacet, uv) in new[] { (0, new Vector3(.885f, 4.396f, 155.772f), -35.5f, new Rect(.5f, .75f, .25f, .25f)), (1, new Vector3(1.9f, 4.396f, 156.097f), 0f, new Rect(.75f, .75f, .25f, .25f)), (2, new Vector3(2.915f, 4.396f, 155.772f), 35.5f, new Rect(.5f, .5f, .25f, .25f)) }) { var q = Quaternion.Euler(0, lacet, 0) * haut; re.ecrans[k] = Rendu(Vide("Ecran_Instant_" + k, z2, p + q * Vector3.back * .014f, q), Plat("Ecran_Instant_" + k, .78f, .76f, uv), ecran); }
            Surface(new Vector3(2.27f, 4.5f, 155.10f), new Vector3(2.27f, 3.80f, 155.66f), out var ps, out var ns); re.socle = Vide("Logement", z2, ps + Vector3.up * .165f + Vector3.forward * .01f).transform; var an = new Forme(); an.Tour(16, 1f, (.082f, 0), (.080f, .016f), (.062f, .018f), (.060f, .002f)); re.lueurSocle = Rendu(Vide("Logement_Anneau", z2, ps, Base(ns)), an.Finir("Logement_Anneau"), LueurDe("Logement", new Color(.85f, .40f, 2.0f)));
            re.logement = Lieu_("Logement_Bulle", z2, ps, .06f, "Poser un cristal ici", "", 0f); re.logement.decalagePoint = new Vector3(.13f, .04f, -.04f); re.sonPose = Son("Pose_Cristal"); re.souvenirs = SonsDe("Souvenir_1", "Souvenir_2", "Souvenir_3", "Souvenir_4");
            re.cristaux = Enumerable.Range(1, 4).Select(k =>
            {
                var i = PriseNom("S3_Prise_Cristal_" + k, .5f, .4f, "L-10"); i.poignees = new[] { Cote(.048f, -.02f) }; i.action = "Prendre le cristal"; i.decalagePoint = new Vector3(-.10f, .02f, 0); i.rendu = i.GetComponent<Renderer>(); i.rendu.sharedMaterials = i.rendu.sharedMaterials.Select(Chaude).ToArray(); i.eteint = new Color(.10f, .05f, .22f); i.allume = new Color(.75f, .36f, 1.7f); i.sonChoc = Son("Tintement_1"); return i;
            }).ToArray();

            // Reliefs de Teour, tres haut sur les murs : au regard, dans l'ordre de l'histoire.
            var mr = Interface("Relief_Lueur", details, 3010, false, true); int[] rangs = { 3, 2, 11, 10 };
            for (int k = 0; k < 4; k++)
            {
                float a = -Mathf.PI / 2 + Mathf.PI * 2 * rangs[k] / 14f; var d = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)); var f = Objet("Relief_" + (k + 1), z2, new Vector3(0, 7.79f, 150f) + d * 14.86f, Quaternion.LookRotation(d), Geste.Regarder, new Vector3(4.55f, 5.68f, .1f), k == 0 ? new Vector3(2.5f, -1.4f, -.4f) : new Vector3(0, -3.25f, -.4f)); f.action = $"Regarder la fresque {k + 1}/4"; f.replique = "R-" + (k + 1); f.delaiReplique = .5f; f.son = Son("Fresque"); f.volume = .8f; f.distanceRegard = 24f; f.angleRegard = 10f;
                f.rendu = Rendu(f.gameObject, Plat("Relief_Lune_" + (k + 1), 4.55f, 5.68f, new Rect(k * .25f, .1875f, .25f, .3125f)), mr); f.propriete = "_Couleur"; f.eteint = new Color(1, 1, 1, 0); f.allume = new Color(1f, .97f, 1f, .75f); f.trace = .3f; f.dureeEclat = 5f;
            }
            re.planetaire = Regard("Planetaire", z2, new Vector3(-8f, 6.55f, 143.9f), 17f, 11f, new Vector3(1.2f, -1.3f, 0), "Regarder les planètes", "L-05", 7.5f, "Globe_Tourne"); re.animations = Object.FindFirstObjectByType<Animations>(FindObjectsInactive.Include); re.monde = Trouver("S3_Planetaire_Orbite_3"); re.sonEteinte = Son("Planete_Eteinte"); re.alerte = Son("Alerte");
            {      // Le monde qui meurt : cercle, onde et trait, places sur lui.
                var centre = new Vector3(-5.759f, 5.587f, 144.130f); re.mondeCentre = Vide("Monde_Centre", re.monde).transform; re.mondeCentre.position = centre; var mc = LueurDe("Monde_Cadre", new Color(1.9f, .62f, 1.1f)); Vector3 C(float a, float d) => new Vector3(Mathf.Cos(a) * d, Mathf.Sin(a) * d, 0);
                var f = new Forme(); for (int k = 0; k < 4; k++) for (int q = 0; q < 10; q++) { float a = k * Mathf.PI / 2 + .14f + q * .129f, b = a + .129f; f.Face(Color.white, C(a, .80f), C(a, .835f), C(b, .835f), C(b, .80f)); f.Face(Gris(.35f), C(a, .74f), C(a, .90f), C(b, .90f), C(b, .74f)); } for (int k = 0; k < 4; k++) { float a = k * Mathf.PI / 2; f.Face(Color.white, C(a - .05f, .96f), C(a, .86f), C(a + .05f, .96f)); } re.cadre = Rendu(Vide("Monde_Cadre", z2, centre), f.Finir("Monde_Cadre"), mc);
                f = new Forme(); for (int k = 0; k < 36; k++) { float a = k * Mathf.PI / 18, b = a + Mathf.PI / 18; int n = f.v.Count; f.Face(Color.white, C(a, .44f), C(a, .60f), C(b, .60f), C(b, .44f)); f.c[n] = f.c[n + 3] = Gris(0f); } re.ondeMonde = Rendu(Vide("Monde_Onde", z2, centre), f.Finir("Monde_Onde"), mc);
                f = new Forme(); f.Barre(Vector3.down * 2.0f, Vector3.down * .50f, .012f, 6, .9f); f.Barre(Vector3.down * 2.0f, Vector3.down * .50f, .035f, 6, .35f); f.Bande(Vector3.down * 2.0f, .30f, .02f, 28, .9f); re.trait = Rendu(Vide("Monde_Trait", z2, centre), f.Finir("Monde_Trait"), mc);
            }

            var am = Ambiance_(racine, out var P2); re.ambiance = am;
            am.lieux = new[]
            {
                new Ambiance.Lieu { nom = "Silence" },
                new Ambiance.Lieu { nom = "Esplanade", zone = 0, musique = Son("Musique_Esplanade"), volumeMusique = .6f, fond = Son("Ambiance_Lune"), volumeFond = .7f, sources = new[] { Boucle("Murmure", P2("Murmure_1", new Vector3(-5.6f, 1.4f, 5f)), "Murmure", .28f, 2.8f), Boucle("Murmure", P2("Murmure_2", new Vector3(5.7f, 1.4f, 7.2f)), "Murmure", .28f, 2.8f), Boucle("Teleporteur", P2("Teleporteur_Mineur", new Vector3(-2.5f, .4f, 5.6f)), "Teleporteur", .13f, 7f), Rare("Grondement", P2("Sol", new Vector3(0, -2f, 10f)), .5f, 40f, 9f, 22f, 8f, "Grondement_1"), Rare("Craquement", P2("Planete", new Vector3(30f, 45f, 80f)), .5f, 200f, 14f, 34f, 10f, "Craquement") } },
                new Ambiance.Lieu { nom = "Salle", zone = 1, musique = Son("Musique_Salle"), volumeMusique = .85f, fond = Son("Ambiance_Salle"), volumeFond = .85f, salle = AudioReverbPreset.Hangar, sources = new[] { Boucle("Murmure", P2("Murmure_3", new Vector3(1.15f, 4.4f, 154.75f)), "Murmure", .4f, 1.8f), Boucle("Mecanisme", P2("Planetaire", new Vector3(-8f, 6.5f, 143.9f)), "Mecanisme", .30f, 14f), Boucle("Teleporteur", P2("Teleporteur_Majeur", new Vector3(-2.4f, 3.5f, 154.9f)), "Teleporteur", .16f, 8f), Rare("Pierres", P2("Pierres", new Vector3(0, 12f, 150f)), .35f, 30f, 7f, 16f, 6f, "Frole_1", "Pierre_1", "Pierre_2") } },
                new Ambiance.Lieu { nom = "Instant", salle = AudioReverbPreset.Hangar },
            };
        }

        /// <summary>Colonne de pierre, pierre a presser et maquette de lumiere : a quoi servaient les abris que l'on voit derriere.</summary>
        static void Abris_(Transform z1)
        {
            const float X = -1.55f, Z = -4.7f, H = .86f; var v = new Vector3(X, 1.2f, Z); Surface(v, v + Vector3.down * 2f, out var sol, out _); var pierre = new Color(.34f, .31f, .42f); var f = new Forme();
            f.Tour(8, .8f, (.34f, -.04f), (.34f, .07f), (.24f, .11f), (.19f, H - .20f), (.44f, H - .05f), (.46f, H - .03f), (.46f, H), (.40f, H + .012f), (0, H + .012f)); int n0 = f.v.Count; f.Bande(Vector3.up * (H + .014f), .415f, .012f, 32, 1f); for (int k = n0; k < f.v.Count; k++) f.c[k] = new Color(1.6f, 1.15f, .55f); var mp = ConstruireScenes.Uni("Abris_Colonne", pierre); mp.SetFloat("_Teinte", 1); var co = Vide("Abris_Colonne", z1, sol); Eclaire(Rendu(co, f.Finir("Abris_Colonne"), mp)); var cc = co.AddComponent<MeshCollider>(); cc.sharedMesh = f.Finir("Abris_Colonne"); Physics.SyncTransforms();
            // La pierre est dans la levre de la colonne, cote joueur.
            var bo = Vide("Abris_Pupitre", z1, sol + new Vector3(0, H - .10f, .50f)); var pu = new Forme(); pu.Boite(Vector3.zero, new Vector3(.24f, .10f, .22f)); Eclaire(Rendu(bo, pu.Finir("Abris_Pupitre"), mp)); bo.AddComponent<BoxCollider>(); Physics.SyncTransforms();
            var q = sol + new Vector3(0, H, .52f); var pi = Empreinte("Abris", z1, q, Vector3.up, .062f, new Color(.30f, .27f, .36f)); pi.action = "Que sont ces dômes ?"; pi.replique = "L-13"; pi.delaiReplique = 7.4f; pi.dureeEclat = 11f; pi.decalagePoint = new Vector3(.12f, .03f, 0);
            var s = Vide("Abris_Maquette", z1, sol + Vector3.up * (H + .03f)); var a = s.AddComponent<Abris>(); a.pierre = pi; a.son = Son("Abri"); var m = LueurDe("Abris_Lumiere", Color.white); Renderer R_(string nom, Forme g, Vector3 p, float e = 1f) { var x = Vide(nom, s.transform, p); x.transform.localScale = Vector3.one * e; return Rendu(x, g.Finir("Abris_" + nom.Split(' ')[0]), m); }
            var g = new Forme(); g.Bande(Vector3.zero, .36f, .004f, 40, 1f); g.Bande(Vector3.zero, .24f, .002f, 32, .6f); g.Bande(Vector3.zero, .12f, .002f, 24, .6f); for (int k = 0; k < 12; k++) { float w = k * Mathf.PI / 6; var d = new Vector3(Mathf.Cos(w), 0, Mathf.Sin(w)); g.Barre(d * .12f, d * .36f, .0012f, 3, .6f); } foreach (var (x, z, r) in new[] { (.05f, .08f, .035f), (-.20f, .10f, .025f), (.24f, -.02f, .03f) }) g.Bande(new Vector3(x, .002f, z), r, .004f, 14, .7f); a.sol = R_("Sol", g, Vector3.zero);
            // Demi-sphere : voile leger, nervures vives, porte.
            g = new Forme(); for (int y = 0; y < 4; y++) for (int k = 0; k < 16; k++) { Vector3 P(int i, int j, float r = 1f) { float w = i * Mathf.PI / 8, b = j * Mathf.PI / 8; return new Vector3(Mathf.Cos(w) * Mathf.Cos(b), Mathf.Sin(b) * .8f, Mathf.Sin(w) * Mathf.Cos(b)) * r; } if (y < 3) g.Face(Gris(.42f), P(k, y), P(k, y + 1), P(k + 1, y + 1), P(k + 1, y)); else g.Face(Gris(.42f), P(k, y), P(k, y + 1), P(k + 1, y)); g.Barre(P(k, y), P(k + 1, y), .018f, 3, .95f); if (k % 2 == 0) g.Barre(P(k, y), P(k, y + 1), .018f, 3, .95f); } g.Boite(new Vector3(0, 0, .98f), new Vector3(.42f, .48f, .24f), .95f);
            var ou = new[] { (new Vector3(-.19f, 0, -.10f), .085f), (new Vector3(.15f, 0, -.17f), .100f), (new Vector3(.17f, 0, .14f), .072f) }; a.domes = ou.Select((d, k) => R_("Dome " + k, g, d.Item1, d.Item2)).ToArray();
            g = new Forme(); g.Tour(6, 1f, (.0085f, 0), (.0055f, .024f), (0, .027f)); g.Tour(6, 1f, (0, .027f), (.0058f, .032f), (.0058f, .037f), (0, .042f)); a.sauves = new[] { true, true, false, true, true, false, true, true, false, true }; var de = new[] { (-.06f, .05f), (-.10f, -.02f), (.02f, .19f), (.03f, -.06f), (.06f, -.03f), (-.15f, .17f), (.07f, .08f), (.24f, .04f), (.28f, -.05f), (.01f, .02f) }; a.gens = de.Select((d, k) => R_("Passant " + k, g, new Vector3(d.Item1, 0, d.Item2))).ToArray();
            var vers = new[] { 0, 0, 1, 1, 1, 0, 2, 2, 1, 0 }; a.buts = de.Select((d, k) => { var x = new Vector3(d.Item1, 0, d.Item2); var b = ou[vers[k]].Item1 + new Vector3((k % 3 - 1) * .025f, 0, (k % 2) * .03f - .01f); return a.sauves[k] ? b : Vector3.Lerp(x, b, .42f); }).ToArray();
            foreach (int c in new[] { 0, 1 }) { g = new Forme(); Vector3 P(int i, int j) { float w = (c == 0 ? Mathf.PI / 2 : -Mathf.PI / 2) + i * Mathf.PI / 6, b = -Mathf.PI / 2 + j * Mathf.PI / 6; float x = Mathf.Cos(w) * Mathf.Cos(b); if (i == 0 || i == 6) x = ((j & 1) * 2 - 1) * .14f * Mathf.Cos(b); return new Vector3(x, Mathf.Sin(b), Mathf.Sin(w) * Mathf.Cos(b)) * .085f; } for (int i = 0; i < 6; i++) for (int j = 0; j < 6; j++) { g.Face(Gris(.50f), P(i, j), P(i, j + 1), P(i + 1, j + 1), P(i + 1, j)); if (j > 0) g.Barre(P(i, j), P(i + 1, j), .0014f, 3, .9f); g.Barre(P(i, j), P(i, j + 1), .0014f, 3, .9f); } var x0 = R_(c == 0 ? "Planete_A" : "Planete_B", g, new Vector3(0, .56f, 0)); if (c == 0) a.planeteA = x0; else a.planeteB = x0; }
            g = new Forme(); g.Bande(Vector3.zero, .34f, .012f, 36, .9f); g.Bande(Vector3.zero, .31f, .035f, 36, .4f); a.onde = R_("Onde", g, Vector3.up * .05f); g = new Forme(); g.Cristal(.011f, .014f, .017f, 4, Vector3.up); a.debris = Enumerable.Range(0, 16).Select(k => R_("Eclat " + k, g, Vector3.up * .5f, .7f + k % 4 * .22f)).ToArray();
            // Les vrais abris : hublots et porte qui s'allument derriere la maquette.
            var nu = Interface("Abris_Lueur_Vraie", Tex("Interface_Nuage"), 3021, false, true); var ml = LueurDe("Abris_Vrais", Color.white); a.vrais = new[] { (new Vector3(-14.5f, 1.5f, -16f), 4.0f), (new Vector3(13f, 1.6f, -20f), 4.6f), (new Vector3(-17.5f, 1.5f, 11.5f), 4.2f), (new Vector3(1.5f, 1.8f, -30f), 5.2f) }.Select((d, k) => { var vers0 = -d.Item1; vers0.y = 0f; vers0.Normalize(); var g2 = new Forme(); for (int i = 0; i < 24; i++) { Vector3 P(int j, float r) { float w = j * Mathf.PI / 12; return new Vector3(Mathf.Cos(w) * r * 1.5f, Mathf.Sin(w) * r, 0); } int n = g2.v.Count; g2.Face(Color.white, P(i, 0f), P(i, 1f), P(i + 1, 1f)); g2.c[n] = Gris(.85f); g2.c[n + 1] = g2.c[n + 2] = Gris(0f); } var x = Vide("Abri_Lueur_" + k, z1, d.Item1 + vers0 * (d.Item2 + 1.4f)); x.transform.rotation = Quaternion.LookRotation(-vers0); x.transform.localScale = Vector3.one * d.Item2 * .62f; return (Renderer)Rendu(x, g2.Finir("Abris_Lueur"), ml); }).ToArray();
        }

        // ------------------------------------------------------------ Scene 4 : le temple des airs
        /// <summary>Base exacte de la flamme jaune du decor la plus proche : la violette doit l'envelopper, pas la traverser.</summary>
        static Vector3 FlammeJaune(Vector3 pres)
        {
            var b = new Bounds(); int n = 0; foreach (var nom in new[] { "S4_Promontoire_Fixe", "S4_Temple_Fixe" })
            {
                var t = Trouver(nom); var m = Origine(t.GetComponent<MeshFilter>()); var v = m.vertices; var mats = t.GetComponent<Renderer>().sharedMaterials;
                for (int k = 0; k < m.subMeshCount && k < mats.Length; k++) if (mats[k].name.Contains("Lampe")) foreach (int i in m.GetTriangles(k)) { var p = t.TransformPoint(v[i]); if (new Vector2(p.x - pres.x, p.z - pres.z).magnitude > .45f || Mathf.Abs(p.y - pres.y) > 1.2f) continue; if (n++ == 0) b = new Bounds(p, Vector3.zero); else b.Encapsulate(p); }
            }
            if (n == 0) { Debug.LogError("Flamme jaune absente pres de " + pres); return pres; } return new Vector3(b.center.x, b.min.y, b.center.z);
        }

        /// <summary>Un lutrin de pierre, et le registre de ceux qui sont arrives.</summary>
        static void Lutrin_(Transform z1, Vector3 ou)
        {
            Surface(ou + Vector3.up * 1.5f, ou + Vector3.down * 1.5f, out var p, out _); var vers = new Vector3(ou.x, 0, ou.z).normalized; var g = Vide("Lutrin", z1, p, Quaternion.LookRotation(vers)); var f = new Forme(); const float H = .98f; var or = new Color(.80f, .58f, .34f);
            f.Boite(new Vector3(0, -.04f, 0), new Vector3(.46f, .13f, .40f), .8f); f.Boite(new Vector3(0, .09f, 0), new Vector3(.34f, .05f, .30f), .95f, .8f); f.Boite(new Vector3(0, .14f, 0), new Vector3(.20f, H - .24f, .17f), .9f, .78f); f.Boite(new Vector3(0, H - .10f, 0), new Vector3(.30f, .05f, .24f), .85f, 1.25f); f.Boite(new Vector3(0, H - .05f, 0), new Vector3(.50f, .05f, .40f), 1f);
            int n = f.v.Count; f.Boite(new Vector3(0, H, -.192f), new Vector3(.46f, .016f, .016f)); f.Boite(new Vector3(0, .50f, -.082f), new Vector3(.05f, .05f, .012f)); for (int k = n; k < f.v.Count; k++) f.c[k] = or * f.c[k].r;
            Eclaire(Rendu(g, f.Finir("Lutrin"), ConstruireScenes.Uni("Lutrin", new Color(.62f, .56f, .50f)))); g.GetComponent<MeshRenderer>().sharedMaterial.SetFloat("_Teinte", 1); g.AddComponent<MeshCollider>().sharedMesh = g.GetComponent<MeshFilter>().sharedMesh;
            Livre_("Registre", z1, p + Vector3.up * H + vers * .005f, vers, new Color(.34f, .24f, .44f)).objet.replique = "J-11";
        }

        public static void Scene4()
        {
            var (racine, z1, z2, eva) = Debut(("S4_Promontoire_Fixe", 1), ("S4_Temple_Fixe", 2)); var re = Vide("Recit", racine).AddComponent<RecitAir>(); const float S = -23f;
            re.recueillis = Trouver("Decor_Zone_2").Find("Recueillis").GetComponent<Habitants>(); re.presence = Son("Presence");
            re.medaillon = Lieu_("Medaillon", z2, new Vector3(0, S, 138.8f), .5f, "Se placer au centre", "", 0f); Surface(new Vector3(0, S + 1.5f, 138.8f), new Vector3(0, S - 1f, 138.8f), out var pm, out _); re.cercles = Cercles("Temple", z2, pm, .55f, 1.15f, 1.72f);
            foreach (var t in Dalles()) if (t.scene == ConstruireScenes.FinRentrer) re.rentrer = t; else if (t.scene == ConstruireScenes.FinRester) re.rester = t;
            foreach (var (t, mot) in new[] { (re.rentrer, "Rentrer : se placer ici"), (re.rester, "Rester : se placer ici") }) { t.duree = 4f; z2.Find("Bulle_" + t.name).GetComponent<Interactif>().action = mot; }
            re.promesseRentrer = Son("Promesse_Rentrer"); re.promesseRester = Son("Promesse_Rester"); re.motifComplet = Son("Motif_Complet"); re.chemin = Lieu_("Chemin", z2, new Vector3(0, S, 149.4f), .6f, "Marcher jusqu'au bout", "J-08", 9f);

            // Vasques : la main au-dessus, la flamme devient violette.
            var o1 = eva.zones[0].origine; Vector3 L(float x, float h, float y) => o1.TransformPoint(new Vector3(x, h, y)); var places = new[] { (L(-4.4f, 1.35f, 3.4f), z1), (L(1.6f, 1.35f, -7.6f), z1), (new Vector3(-4.5f, S + 1.35f, 135.4f), z2), (new Vector3(4.6f, S + 1.35f, 137.4f), z2) };
            var ff = new Forme(); for (int i = 0; i < 10; i++) { Vector3 P(int q, int k) { float w = q * Mathf.PI / 5; float r = new[] { .15f, .30f, .20f, 0f }[k]; return new Vector3(Mathf.Cos(w) * r, new[] { 0f, .20f, .50f, .95f }[k], Mathf.Sin(w) * r); } float[] g = { .95f, .95f, .75f, .05f }; for (int k = 0; k < 3; k++) { int n = ff.v.Count; ff.Face(Color.white, P(i, k), P(i, k + 1), P(i + 1, k + 1), P(i + 1, k)); ff.c[n] = ff.c[n + 3] = Gris(g[k]); ff.c[n + 1] = ff.c[n + 2] = Gris(g[k + 1]); } }
            var mf = LueurDe("Flamme_Violette", new Color(.95f, .42f, 2.1f, .95f)); mf.SetFloat("_Melange", 10); var flamme = ff.Finir("Flamme_Violette"); re.vasques = new Interactif[4]; re.flammes = new Renderer[4]; re.sonFlamme = Son("Flamme_Violette"); re.revelation = Son("Revelation");
            for (int k = 0; k < 4; k++) { var (p, z) = places[k]; var v = Objet("Vasque_" + (k + 1), z, p + Vector3.up * .30f, Quaternion.identity, Geste.Toucher, new Vector3(.75f, .55f, .75f), Vector3.ProjectOnPlane(eva.zones[z == z1 ? 0 : 1].origine.position - p, Vector3.up).normalized * .30f + Vector3.up * .02f); v.action = "Passer la main au-dessus"; v.replique = "J-06"; v.delaiReplique = 1.6f; v.trace = 0f; re.vasques[k] = v; re.flammes[k] = Rendu(Vide("Flamme_" + (k + 1), z, FlammeJaune(p) + Vector3.down * .03f), flamme, mf); }

            // Le vide, au bord du promontoire.
            re.vide = Regard("Bord_Du_Vide", z1, new Vector3(0, -15f, 24f), 29f, 13f, new Vector3(0, 2f, 0), "Regarder en bas", "J-07", 2.5f); re.sonVent = Son("Vent_Monte");
            var pl = Particules("Lueurs_Nuages", z1, new Vector3(0, -9f, 15f), 60, 9f, .16f, Color.white, false, Vector3.one); re.lueurs = pl; var m0 = pl.main; m0.gravityModifier = 0f; m0.startSpeed = .05f; m0.startLifetime = new ParticleSystem.MinMaxCurve(7f, 9f); m0.duration = 6f; var em = pl.emission; em.enabled = true; em.rateOverTime = 9f; var sh = pl.shape; sh.shapeType = ParticleSystemShapeType.Box; sh.scale = new Vector3(22f, 2f, 10f);
            var ve = pl.velocityOverLifetime; ve.enabled = true; ve.space = ParticleSystemSimulationSpace.World; ve.x = .1f; ve.y = 1.5f; ve.z = .1f; var no = pl.noise; no.enabled = true; no.strength = .3f; no.frequency = .3f; no.quality = ParticleSystemNoiseQuality.Low; var rp = pl.GetComponent<ParticleSystemRenderer>(); rp.renderMode = ParticleSystemRenderMode.Billboard; rp.sharedMaterial = Interface("Lueur_Nuages", Tex("Interface_Nuage"), 3041, false, true); rp.sharedMaterial.SetColor("_Couleur", new Color(2.0f, 1.2f, .5f, 1f));
            var gr = new Gradient(); gr.SetKeys(new[] { new GradientColorKey(Color.white, 0) }, new[] { new GradientAlphaKey(0, 0), new GradientAlphaKey(1, .15f), new GradientAlphaKey(1, .7f), new GradientAlphaKey(0, 1) }); var cl = pl.colorOverLifetime; cl.color = gr;

            // Une longue-vue au bord : le temple, tout en bas, tel qu'il est vraiment. Un livre, sur le premier socle du chemin.
            Surface(new Vector3(1.7f, 1.2f, 3.1f), new Vector3(1.7f, -1.5f, 3.1f), out var pv0, out _); LongueVue_("Longue_Vue", z1, pv0, new Vector3(1f, 0, .2f), new Color(.72f, .62f, .52f), "J-10", "J-09", new Vector3(0, -21f, 132f) - pv0, 5f, 11f);
            Lutrin_(z1, new Vector3(-5.75f, 0, -.70f));      // pres du teleporteur : on le lit juste avant de descendre au temple
            Surface(new Vector3(-1.60f, S + 1.4f, 143.48f), new Vector3(-1.60f, S + .3f, 143.48f), out var pb, out _); Livre_("Lettres", z2, pb, Vector3.left, new Color(.60f, .34f, .30f));

            // Stele de Teour.
            Surface(new Vector3(3.2f, S + .98f, 139f), new Vector3(5f, S + .98f, 139f), out var ps, out var ns); Signes("Stele", z2, ps + ns * .006f, Base(ns), .40f, .34f, "V-09", "Poser la main");

            // Lanternes laissees au bord du passage.
            var corps = new Forme(); corps.Tour(8, 1f, (0, -.115f), (.062f, -.115f), (.062f, -.098f), (.050f, -.092f), (.050f, -.090f)); corps.Tour(8, 1f, (.050f, .050f), (.064f, .054f), (.030f, .092f), (.012f, .098f), (0, .098f)); for (int k = 0; k < 4; k++) { float w = k * Mathf.PI / 2 + .39f; var d = new Vector3(Mathf.Cos(w), 0, Mathf.Sin(w)) * .050f; corps.Barre(d + Vector3.down * .092f, d + Vector3.up * .052f, .005f, 4, .8f); }
            Vector3 An(int q) { float w = Mathf.PI * q / 8f; return new Vector3(Mathf.Cos(w) * .042f, .095f + Mathf.Sin(w) * .065f, 0); } for (int q = 0; q < 8; q++) corps.Barre(An(q), An(q + 1), .0055f, 5, .9f); var ve0 = new Forme(); ve0.Tour(8, 1f, (.040f, -.088f), (.044f, -.02f), (.040f, .048f)); var mv = ve0.Finir("Lanterne_Verre"); var mc = corps.Finir("Lanterne_Corps");
            var halo = Interface("Lueur_Lanterne_Main", Tex("Interface_Nuage"), 3022, false, true); int nl = 0;
            foreach (var (x, z) in new[] { (-3.45f, 139.6f), (-3.55f, 137.2f), (2.35f, 139.3f) })
            {
                Surface(new Vector3(x, S + 1.6f, z), new Vector3(x, S, z), out var q, out _); var g = Vide("Lanterne_" + ++nl, z2, q + Vector3.up * .117f, Quaternion.Euler(0, nl * 37f, 0)); var pe = Vide("Pendule", g.transform, new Vector3(0, .158f, 0)).transform; Eclaire(Rendu(Vide("Corps", pe, new Vector3(0, -.158f, 0)), mc, ConstruireScenes.Uni("Lanterne_Metal", new Color(.56f, .40f, .20f)))); g.AddComponent<MeshFilter>().sharedMesh = mc; var i = Prise(g, mc.bounds, .5f, .3f, ""); i.flotte = true; i.sonChoc = Son("Tintement_1"); i.action = "Prendre la lanterne"; i.decalagePoint = new Vector3(0, .23f, 0);
                i.poignees = new[] { new Poignee { barre = true, serre = .84f, point = new Vector3(0, .158f, 0), normale = Vector3.forward, pouce = Vector3.right }, new Poignee { barre = true, serre = .84f, point = new Vector3(0, .158f, 0), normale = Vector3.back, pouce = Vector3.left } }; i.positionTenue = new Vector3(.12f, -.05f, .1f);
                var l = g.AddComponent<Lanterne>(); l.objet = i; l.pendule = pe; l.verre = Eclaire(Rendu(Vide("Verre", pe, new Vector3(0, -.158f, 0)), mv, ConstruireScenes.Uni("Lanterne_Verre", new Color(.5f, .4f, .25f), Color.white))); l.halo = Rendu(Vide("Halo", pe, new Vector3(0, -.178f, 0)), Plat("Lanterne_Halo", .62f, .62f, new Rect(0, 0, 1, 1)), halo); l.eveil = Son("Lanterne_Eveil"); l.monte = Son("Lanterne_Monte"); l.but = new Vector3(0, 8f, 215f); l.souvenirs = new[] { "V-06", "V-07", "V-08" };
                var la = g.AddComponent<Lampe>(); la.objet = i; la.couleur = new Color(1f, .68f, .34f); la.force = 1.3f; la.attenuation = .9f;
            }

            var am = Ambiance_(racine, out var P2); re.ambiance = am;
            am.lieux = new[]
            {
                new Ambiance.Lieu { nom = "Promontoire", zone = 0, musique = Son("Musique_Promontoire"), volumeMusique = .7f, fond = Son("Ambiance_Promontoire"), volumeFond = .65f, sources = new[] { Boucle("Cortege", P2("Cortege_Loin", new Vector3(8.5f, -2f, 8f)), "Cortege", .35f, 16f), Boucle("Feu", P2("Feu_1", places[0].Item1), "Feu", .25f, 6f), Boucle("Feu", P2("Feu_2", places[1].Item1), "Feu", .25f, 6f), Boucle("Teleporteur", P2("Teleporteur_Mineur", new Vector3(-5.6f, .4f, -2.5f)), "Teleporteur", .13f, 7f) } },
                new Ambiance.Lieu { nom = "Temple", zone = 1, musique = Son("Musique_Temple_Air"), volumeMusique = .7f, fond = Son("Ambiance_Temple_Air"), volumeFond = .65f, salle = AudioReverbPreset.Auditorium, sources = new[] { Boucle("Cortege", P2("Cortege_Gauche", new Vector3(-9.5f, -22f, 142f)), "Cortege", .40f, 14f), Boucle("Cortege", P2("Cortege_Droite", new Vector3(9.5f, -22f, 142f)), "Cortege", .40f, 14f), Boucle("Feu", P2("Feu_3", places[2].Item1), "Feu", .25f, 6f), Boucle("Feu", P2("Feu_4", places[3].Item1), "Feu", .25f, 6f), Rare("Tintement", P2("Lanternes", new Vector3(0, -21.5f, 138f)), .30f, 16f, 4f, 11f, 6f, "Tintement_1", "Tintement_2") } },
                new Ambiance.Lieu { nom = "Rencontre", musique = Son("Musique_Rencontre"), volumeMusique = .9f, musiqueDesLArrivee = false, fond = Son("Ambiance_Temple_Air"), volumeFond = .22f, salle = AudioReverbPreset.Auditorium },
            };
        }
    }
}
