using System.Collections.Generic;
using System.Linq;
using TMPro;
using UnityEditor;
using UnityEngine;

namespace Eva.Outils
{
    /// <summary>Scene 2 : la table qui tourne et la coulee de lumiere de la maquette, puis la vie de la place autour du joueur.</summary>
    public static partial class ConstruireNarration
    {
        static readonly Vector3 TableCite = new Vector3(1.55f, .917f, -2.7f);
        /// <summary>Un lieu de la ville (x, y, hauteur dans Blender), a sa place sur la maquette, dans le repere de la table.</summary>
        static Vector3 SurMaquette(float x, float y, float h) => new Vector3(x, h + 60f, y - 150f) / 245f;

        /// <summary>Ville seule : tout ce qui tient dans le disque de la table, au-dessus de la pierre.</summary>
        static bool EstVille(Bounds b) => b.min.y > .912f && b.max.y < 1.8f && b.min.x > TableCite.x - 1.13f && b.max.x < TableCite.x + 1.13f && b.min.z > TableCite.z - 1.13f && b.max.z < TableCite.z + 1.13f;

        /// <summary>Ruban lumineux, coeur vif et bords doux. t0, t1 : instants ou la coulee passe aux deux bouts, en secondes.</summary>
        static void Ruban(Forme f, List<Vector2> u, float t0, float t1, float l, Vector3 dessus, params Vector3[] p)
        {
            float total = 0f, fait = 0f; for (int i = 1; i < p.Length; i++) total += Vector3.Distance(p[i - 1], p[i]);
            for (int i = 1; i < p.Length; i++)
            {
                float a = Mathf.Lerp(t0, t1, fait / total); fait += Vector3.Distance(p[i - 1], p[i]); float b = Mathf.Lerp(t0, t1, fait / total); var c = Vector3.Cross(dessus, (p[i] - p[i - 1]).normalized);
                foreach (var (r0, r1, g0, g1) in new[] { (-4f, -1f, 0f, .55f), (-1f, 1f, 1f, 1f), (1f, 4f, .55f, 0f) })
                { int n = f.v.Count; f.Face(Color.white, p[i - 1] + c * (r0 * l), p[i] + c * (r0 * l), p[i] + c * (r1 * l), p[i - 1] + c * (r1 * l)); f.c[n] = f.c[n + 1] = Gris(g0); f.c[n + 2] = f.c[n + 3] = Gris(g1); u.AddRange(new[] { new Vector2(a, 0), new Vector2(b, 0), new Vector2(b, 0), new Vector2(a, 0) }); }
            }
        }
        static Mesh Coulee(Forme f, List<Vector2> u, string nom) { var m = f.Finir(nom); m.SetUVs(0, u); EditorUtility.SetDirty(m); return m; }

        /// <summary>La maquette devient une table tournante. ville : morceaux retires du decor, dans le repere du monde.</summary>
        static void Maquette_(RecitCite re, Transform z1, Mesh ville)
        {
            var source = Trouver("S2_Piece_Fixe_Avant").GetComponent<Renderer>(); var g = Vide("Table_Ville", z1, TableCite); var pl = g.AddComponent<Plateau>(); var gv = Vide("Ville", g.transform, -TableCite); var rv = Rendu(gv, ville, null); rv.sharedMaterials = source.sharedMaterials; Eclaire(rv); pl.ville = rv; pl.carte = source.lightmapIndex; pl.cadre = source.lightmapScaleOffset;
            if (pl.carte >= 0) { rv.lightmapIndex = pl.carte; rv.lightmapScaleOffset = pl.cadre; } else Debug.LogError("Maquette : pas de lumieres precalculees a reprendre");

            // Couronne de bronze au bord : elle se prend partout.
            pl.rayon = 1.350f; pl.hauteur = -.040f; var co = new Forme(); const int N = 48; for (int i = 0; i < N; i++) for (int k = 0; k < 6; k++) { Vector3 P(int q, int s) { float a = q * Mathf.PI * 2 / N, b = s * Mathf.PI / 3; float r = pl.rayon + Mathf.Cos(b) * .017f; return new Vector3(Mathf.Cos(a) * r, pl.hauteur + Mathf.Sin(b) * .017f, Mathf.Sin(a) * r); } co.Face(Gris(.95f), P(i, k), P(i, k + 1), P(i + 1, k + 1), P(i + 1, k)); }
            for (int k = 0; k < 12; k++) { float a = k * Mathf.PI / 6; var d = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)); co.Barre(d * 1.315f + Vector3.up * pl.hauteur, d * 1.345f + Vector3.up * pl.hauteur, .012f, 6, .7f); co.Barre(d * 1.350f + Vector3.up * (pl.hauteur + .010f), d * 1.350f + Vector3.up * (pl.hauteur + .034f), .013f, 6, 1f); }
            var mc = ConstruireScenes.Uni("Couronne_Table", new Color(.60f, .38f, .17f)); mc.SetFloat("_Teinte", 1); Eclaire(Rendu(Vide("Couronne", g.transform), co.Finir("Couronne_Table"), mc));
            var bo = Objet("Table_Tourner", z1, TableCite, Quaternion.identity, Geste.Tourner, new Vector3(2.7f, .05f, 2.7f), new Vector3(-1.38f, .01f, .4f)); bo.trace = 0f; bo.action = "Tenir le bord, et tourner"; pl.bord = bo; pl.cran = Son("Cran");

            // Noms des grands lieux, sur une tige fine.
            var vs = ville.vertices; float Toit(Vector3 p) { float h = 0f; foreach (var v in vs) { var q = v - TableCite; if ((q.x - p.x) * (q.x - p.x) + (q.z - p.z) * (q.z - p.z) < .0045f) h = Mathf.Max(h, q.y); } return h; }
            var police = AssetDatabase.LoadAssetAtPath<TMP_FontAsset>(Police); var tige = LueurDe("Maquette_Tige", new Color(.95f, .55f, 1.9f)); var noms = new List<Transform>();
            foreach (var (nom, x, y, plus) in new[] { ("Le grand anneau", 0f, 246f, .10f), ("L'observatoire", 94f, 152f, .16f), ("Les jardins", 54f, 62f, .22f), ("Les archives", -64f, 228f, .26f), ("Les fontaines", -70f, 88f, .13f), ("Vous êtes ici", 0f, -4.6f, .09f) })
            {
                var p = SurMaquette(x, y, -60f); p.y = Toit(p) + .008f; var n = Vide("Nom_" + noms.Count, g.transform, p); var t = new Forme(); t.Boite(Vector3.zero, new Vector3(.0035f, plus, .0035f), .9f); Rendu(Vide("Tige", n.transform), t.Finir("Maquette_Tige_" + noms.Count), tige);
                var e = Texte("Texte", n.transform, new Vector3(0, plus + .026f, 0), new Vector2(.5f, .05f), .040f, TextAlignmentOptions.Center, police); e.text = nom; e.color = new Color(1f, .93f, .80f); noms.Add(n.transform);
            }
            pl.noms = noms.ToArray(); Surface(new Vector3(.49f, 1.5f, -3.25f), new Vector3(.49f, .5f, -3.25f), out var pn, out var nn); var pi = Empreinte("Maquette_Noms", z1, pn, nn, .045f, new Color(.34f, .29f, .38f)); pi.action = "Afficher ou cacher les noms"; pi.decalagePoint = new Vector3(-.02f, .03f, -.13f); pi.son = Son("Panneau"); pl.pierre = pi;

            // Coulee : de la pierre, deux bras font le tour de la table, puis les quatre avenues, la place, et l'anneau.
            var mo = LueurDe("Maquette_Coulee", new Color(1.1f, .48f, 2.7f)); var f = new Forme(); var u = new List<Vector2>(); Vector3 C(float r, float a, float y) => new Vector3(Mathf.Cos(a) * r, y, Mathf.Sin(a) * r);
            Ruban(f, u, 0f, .15f, .008f, Vector3.up, C(1.175f, Mathf.PI, .024f), C(1.10f, Mathf.PI, .024f)); foreach (int s in new[] { -1, 1 }) Ruban(f, u, .15f, 1.6f, .008f, Vector3.up, Enumerable.Range(0, 25).Select(k => C(1.10f, Mathf.PI + s * k * Mathf.PI / 24f, .024f)).ToArray());
            re.tour = Rendu(Vide("Maquette_Coulee_Tour", z1, TableCite), Coulee(f, u, "Maquette_Coulee_Tour"), mo);
            f = new Forme(); u = new List<Vector2>(); const float Y = .021f; foreach (var (x, z) in new[] { (-.9940f, -.449f), (1.0055f, .4205f), (-1.0055f, .4205f), (.9605f, -.522f) }) { var de = new Vector3(x, Y, z); Ruban(f, u, 1.6f, 2.9f, .008f, Vector3.up, de, de.normalized * .125f + Vector3.up * Y * .8f); }
            foreach (int s in new[] { -1, 1 }) Ruban(f, u, 2.9f, 3.2f, .006f, Vector3.up, Enumerable.Range(0, 9).Select(k => C(.125f, -Mathf.PI / 2 + s * k * Mathf.PI / 8f, Y)).ToArray());
            var an = SurMaquette(0, 246f, 41f); const float R = .168f; foreach (float z in new[] { -.019f, .019f })
            {
                if (z < 0) Ruban(f, u, 3.2f, 3.9f, .007f, Vector3.up, new Vector3(0, Y, .125f), new Vector3(0, Y, an.z + z)); Ruban(f, u, 3.9f, 4.5f, .007f, Vector3.forward, new Vector3(0, Y, an.z + z * 3.9f), new Vector3(0, an.y - R, an.z + z));
                foreach (int s in new[] { -1, 1 }) Ruban(f, u, 4.5f, 5.7f, .007f, Vector3.forward, Enumerable.Range(0, 17).Select(k => { float a = -Mathf.PI / 2 + s * k * Mathf.PI / 16f; return new Vector3(Mathf.Cos(a) * R, an.y + Mathf.Sin(a) * R, an.z + z); }).ToArray());
            }
            for (int k = 0; k < 24; k++) { Vector3 P(int q) { float a = q * Mathf.PI / 12; return new Vector3(Mathf.Cos(a) * .15f, an.y + Mathf.Sin(a) * .15f, an.z); } int n = f.v.Count; f.Face(Color.white, P(k), new Vector3(0, an.y, an.z), P(k + 1)); f.c[n] = f.c[n + 2] = Gris(.72f); f.c[n + 1] = Gris(.50f); u.AddRange(new[] { new Vector2(5.5f, 0), new Vector2(6.3f, 0), new Vector2(5.5f, 0) }); }      // le voile se ferme du bord vers le centre
            re.rues = Rendu(Vide("Maquette_Coulee_Rues", g.transform), Coulee(f, u, "Maquette_Coulee_Rues"), mo);

            // Rayon et petite lune : ils partent de l'anneau, donc tournent avec la table.
            Vector3 lu = new Vector3(1.50f, 2.02f, -1.50f) - TableCite; var fa = new Forme(); fa.Barre(Vector3.zero, lu - an, .006f, 6, 1f); fa.Barre(Vector3.zero, lu - an, .020f, 8, .5f); fa.Barre(Vector3.zero, lu - an, .040f, 8, .32f); re.faisceau = Rendu(Vide("Maquette_Faisceau", g.transform, an), fa.Finir("Maquette_Faisceau"), LueurDe("Maquette_Onde", new Color(1.0f, .50f, 2.4f)));
            var li = Vide("Maquette_Lune", g.transform, lu); var ml = ConstruireScenes.Uni("Maquette_Lune", Color.white, Color.white * .55f); ml.SetTexture("_BaseMap", Tex("Maquette_Lune")); ml.SetTexture("_EmissionMap", Tex("Maquette_Lune")); Rendu(li, Globe("Maquette_Lune", .105f, 20, 12), ml); re.lune = li.transform;
        }

        /// <summary>Boule lisse, carte du monde sur toute sa surface.</summary>
        static Mesh Globe(string nom, float r, int n, int h)
        {
            var m = Actif(R + "Maillages/" + nom + ".asset", () => new Mesh { name = nom }); m.Clear(); var v = new List<Vector3>(); var u = new List<Vector2>(); var t = new List<int>();
            for (int y = 0; y <= h; y++) for (int x = 0; x <= n; x++) { float a = x * Mathf.PI * 2 / n, b = (y / (float)h - .5f) * Mathf.PI; v.Add(new Vector3(Mathf.Cos(b) * Mathf.Cos(a), Mathf.Sin(b), Mathf.Cos(b) * Mathf.Sin(a)) * r); u.Add(new Vector2(x / (float)n, y / (float)h)); }
            for (int y = 0; y < h; y++) for (int x = 0; x < n; x++) { int a = y * (n + 1) + x, b = a + n + 1; if (y > 0) t.AddRange(new[] { a, b, a + 1 }); if (y < h - 1) t.AddRange(new[] { a + 1, b, b + 1 }); }
            m.SetVertices(v); m.SetUVs(0, u); m.SetNormals(v.Select(q => q.normalized).ToList()); m.SetColors(v.Select(_ => Color.white).ToList()); m.SetTriangles(t, 0); m.RecalculateTangents(); m.RecalculateBounds(); EditorUtility.SetDirty(m); return m;
        }

        // ------------------------------------------------------------ La place
        /// <summary>Petites choses de tous les jours, a portee du joueur, sans gener la marche : un seul maillage, une seule matiere.</summary>
        static void VieDeLaPlace(Transform z2)
        {
            const float S = -60f; var f = new Forme(); void Peint(Color c, System.Action a) { int n = f.v.Count; a(); for (int k = n; k < f.v.Count; k++) { float g = f.c[k].r; f.c[k] = new Color(c.r * g, c.g * g, c.b * g, 1f); } }
            Vector3 Sol(float x, float z) => new Vector3(x, Physics.Raycast(new Vector3(x, S + 1.2f, z), Vector3.down, out var h, 1.25f) ? h.point.y : S, z);
            void Deplace(int n, Vector3 p, float lacet, Vector3? e = null) { var q = Quaternion.Euler(0, lacet, 0); for (int k = n; k < f.v.Count; k++) f.v[k] = p + q * Vector3.Scale(f.v[k], e ?? Vector3.one); }
            Color bois = new Color(.50f, .31f, .18f), osier = new Color(.72f, .52f, .30f), terre = new Color(.70f, .38f, .24f), vert = new Color(.33f, .42f, .20f), prune = new Color(.42f, .20f, .44f), ocre = new Color(.84f, .58f, .24f), rouge = new Color(.68f, .24f, .18f), creme = new Color(.90f, .82f, .66f), laiton = new Color(.88f, .62f, .28f);

            void Caisse(Vector3 p, float lacet, float t, Color fruits) { int n = f.v.Count; Peint(bois, () => { f.Boite(Vector3.zero, new Vector3(t, .03f, t * .72f)); foreach (int s in new[] { -1, 1 }) { f.Boite(new Vector3(0, .02f, s * t * .35f), new Vector3(t, .20f, .02f)); f.Boite(new Vector3(s * t * .49f, .02f, 0), new Vector3(.02f, .20f, t * .70f), .9f); } }); for (int k = 0; k < 8; k++) Peint(fruits * (.85f + k % 3 * .12f), () => Fruit(f, new Vector3((k % 4 - 1.5f) * t * .22f, .15f + k % 2 * .035f, (k / 4 - .5f) * t * .30f), .062f)); Deplace(n, p, lacet); }
            void Panier(Vector3 p, float r, Color dedans) { int n = f.v.Count; Peint(osier, () => { f.Tour(10, 1f, (r * .72f, 0), (r, .18f), (r * 1.06f, .20f), (r * .92f, .20f), (r * .84f, .12f)); }); for (int k = 0; k < 5; k++) { float a = k * 1.257f; Peint(dedans * (.85f + k % 3 * .12f), () => Fruit(f, new Vector3(Mathf.Cos(a) * r * .48f, .16f, Mathf.Sin(a) * r * .48f), r * .40f)); } Deplace(n, p, 20f); }
            void Pot(Vector3 p, float r, float h, Color fleurs) { int n = f.v.Count; Peint(terre, () => f.Tour(10, 1f, (r * .66f, 0), (r, h), (r * 1.12f, h), (r * 1.12f, h + .03f), (r * .9f, h + .03f), (0, h - .01f))); for (int k = 0; k < 6; k++) { float a = k * 1.05f + r * 9f, l = r * (.55f + k % 2 * .35f); var c = new Vector3(Mathf.Cos(a) * l, h + .10f + k % 3 * .05f, Mathf.Sin(a) * l); Peint(vert, () => Fruit(f, c, r * .55f)); Peint(fleurs, () => Fruit(f, c + Vector3.up * (r * .42f) + new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)) * .03f, r * .22f)); } Deplace(n, p, 0f); }

            // Pres de l'etal : caisses et paniers.
            Caisse(Sol(-3.55f, 150.72f), 12f, .52f, rouge); Caisse(Sol(-3.55f, 150.72f) + Vector3.up * .22f, -6f, .46f, ocre); Panier(Sol(-3.05f, 150.45f), .17f, vert); Panier(Sol(-3.02f, 154.05f), .20f, prune);
            // Fleurs de part et d'autre des bancs.
            Pot(Sol(3.62f, 153.05f), .17f, .26f, new Color(.80f, .42f, .78f)); Pot(Sol(3.32f, 153.42f), .12f, .18f, ocre); Pot(Sol(3.75f, 149.30f), .15f, .24f, rouge); Pot(Sol(-3.75f, 147.10f), .17f, .28f, ocre); Pot(Sol(-3.42f, 146.78f), .12f, .17f, new Color(.80f, .42f, .78f));

            // Un coin pour jouer : tapis, coussins, et une table-harpe a pincer.
            var tp = Sol(3.05f, 145.1f); { int n = f.v.Count; Peint(rouge, () => f.Boite(Vector3.zero, new Vector3(1.7f, .012f, 2.1f))); Peint(ocre, () => f.Boite(Vector3.up * .010f, new Vector3(1.46f, .006f, 1.86f))); Peint(prune, () => f.Boite(Vector3.up * .014f, new Vector3(1.34f, .006f, 1.74f))); Peint(creme, () => { for (int k = 0; k < 3; k++) f.Boite(new Vector3(0, .018f, (k - 1) * .52f), new Vector3(.30f, .005f, .30f)); }); Deplace(n, tp, 6f); }
            foreach (var (x, z, c) in new[] { (2.58f, 145.85f, ocre), (3.55f, 144.35f, rouge), (2.55f, 144.5f, creme) }) { int n = f.v.Count; Peint(c, () => f.Tour(8, 1f, (.13f, 0), (.20f, .045f), (.19f, .085f), (.10f, .125f), (0, .115f))); Deplace(n, new Vector3(x, tp.y + .018f, z), x * 90f, new Vector3(1f, 1f, 1f)); }
            const float Hh = .80f; { int n = f.v.Count; Peint(bois, () => { foreach (int a in new[] { -1, 1 }) foreach (int b in new[] { -1, 1 }) f.Boite(new Vector3(a * .24f, 0, b * .11f), new Vector3(.045f, Hh, .045f)); f.Boite(new Vector3(0, .30f, 0), new Vector3(.46f, .03f, .20f)); }); Peint(new Color(.62f, .34f, .18f), () => { f.Boite(new Vector3(0, Hh, 0), new Vector3(.66f, .07f, .34f)); f.Boite(new Vector3(-.24f, Hh + .07f, 0), new Vector3(.03f, .03f, .30f)); f.Boite(new Vector3(.24f, Hh + .07f, 0), new Vector3(.03f, .03f, .30f)); }); Peint(new Color(.16f, .09f, .09f), () => f.Tour(12, 1f, (.062f, Hh + .0712f), (0, Hh + .0712f))); Peint(laiton, () => { for (int k = 0; k < 8; k++) f.Boite(new Vector3(0, Hh + .098f, -.122f + k * .035f), new Vector3(.50f, .003f, .003f)); }); Deplace(n, new Vector3(3.15f, tp.y + .018f, 145.15f), -84f); }
            var ha = Objet("Harpe", z2, new Vector3(3.15f, tp.y + Hh + .118f, 145.15f), Quaternion.Euler(0, -84f, 0), Geste.Toucher, new Vector3(.50f, .05f, .30f), new Vector3(0, .09f, .22f)); ha.action = "Pincer les cordes"; ha.son = Son("Cordes"); ha.volume = .9f; ha.trace = 0f; ha.dureeEclat = 1.2f; var mh = LueurDe("Harpe_Cordes", new Color(1.3f, .62f, 2.6f)); var fh = new Forme(); for (int k = 0; k < 8; k++) fh.Boite(new Vector3(0, -.019f, -.122f + k * .035f), new Vector3(.47f, .006f, .007f), .9f); ha.rendu = Rendu(Vide("Cordes", ha.transform), fh.Finir("Harpe_Cordes"), mh); ha.propriete = "_Intensite"; ha.propriete = "_Couleur"; ha.eteint = new Color(1.3f, .62f, 2.6f, 0f); ha.allume = new Color(1.3f, .62f, 2.6f, 1f);

            // Marelle tracee a la craie par des enfants.
            void Trait(Vector3 a, Vector3 b) { var c = Vector3.Cross(Vector3.up, (b - a).normalized) * .012f; f.Face(new Color(.93f, .88f, .80f), a - c, b - c, b + c, a + c); } void Case(float x, float z, float l) { var o = Sol(x, z) + Vector3.up * .006f; Vector3 K(float i, float j) => o + new Vector3(i * l, 0, j * l); Trait(K(-.5f, -.5f), K(.5f, -.5f)); Trait(K(.5f, -.5f), K(.5f, .5f)); Trait(K(.5f, .5f), K(-.5f, .5f)); Trait(K(-.5f, .5f), K(-.5f, -.5f)); }
            foreach (var (x, z) in new[] { (0f, 0f), (0f, .44f), (-.22f, .88f), (.22f, .88f), (0f, 1.32f), (-.22f, 1.76f), (.22f, 1.76f) }) Case(1.0f + x, 143.4f + z, .42f); { var o = Sol(1.0f, 145.72f) + Vector3.up * .006f; for (int k = 0; k < 12; k++) { Vector3 P(int q) { float a = q * Mathf.PI / 12; return o + new Vector3(Mathf.Cos(a) * .42f, 0, Mathf.Sin(a) * .42f - .12f); } Trait(P(k), P(k + 1)); } }

            // Guirlandes au-dessus de la tete, tenues par quatre mats plantes dans les bacs a fleurs.
            var mats = new[] { new Vector3(-5.1f, S, 153f), new Vector3(5.1f, S, 155f), new Vector3(5.1f, S, 145.2f), new Vector3(-5.1f, S, 146.3f) }; const float Hm = 3.9f; foreach (var m in mats) Peint(bois, () => { f.Barre(m, m + Vector3.up * Hm, .035f, 6, 1f); f.Boite(m + Vector3.up * Hm, new Vector3(.11f, .07f, .11f)); });
            var lampes = new Forme(); void Fil(Vector3 a, Vector3 b, int n) { a.y = b.y = S + Hm - .05f; Vector3 P(float t) => Vector3.Lerp(a, b, t) + Vector3.down * (.62f * 4f * t * (1f - t)); for (int k = 0; k < n * 2; k++) Peint(new Color(.20f, .14f, .12f), () => f.Barre(P(k / (n * 2f)), P((k + 1) / (n * 2f)), .006f, 3, 1f)); for (int k = 1; k < n; k++) { var p = P(k / (float)n); var c = k % 3 == 0 ? new Color(1f, .62f, .30f) : k % 3 == 1 ? new Color(1f, .84f, .48f) : new Color(.80f, .52f, 1f); int z = lampes.v.Count; lampes.Tour(6, 1f, (0, -.17f), (.050f, -.145f), (.060f, -.085f), (.034f, -.03f), (0, -.03f)); for (int q = z; q < lampes.v.Count; q++) { lampes.v[q] += p; lampes.c[q] = c; } Peint(laiton, () => f.Barre(p + Vector3.down * .035f, p, .008f, 4, 1f)); } }
            Fil(mats[0], mats[2], 9); Fil(mats[1], mats[3], 9); Fil(mats[0], mats[1], 7); Fil(mats[2], mats[3], 7); var ml = ConstruireScenes.Uni("Place_Lampions", new Color(.4f, .35f, .3f), Color.white * 1.25f); ml.SetFloat("_Teinte", 1); ml.SetFloat("_TeinteEmission", 1); Eclaire(Rendu(Vide("Lampions", z2), lampes.Finir("Place_Lampions"), ml));

            var mv = ConstruireScenes.Uni("Place_Vie", Color.white); mv.SetFloat("_Teinte", 1); var rv = Eclaire(Rendu(Vide("Vie_De_La_Place", z2), f.Finir("Place_Vie"), mv)); rv.probeAnchor = Vide("Sonde_Vie", z2, new Vector3(0, S + 1.3f, 150f)).transform; Debug.Log($"Place : {f.t.Count / 3 + lampes.t.Count / 3} triangles ajoutes");

            // Oiseaux : fins, a longues ailes et longue queue fourchue. Presque tous tournent au-dessus de la place ; un seul au sol, un autre sur un mat.
            Color nuit = new Color(.25f, .17f, .43f), sable = new Color(.92f, .74f, .50f), feu = new Color(.90f, .47f, .17f); var co = new Forme(); co.Tour(6, 1f, (0, -.150f), (.020f, -.110f), (.036f, -.030f), (.034f, .035f), (.017f, .100f), (.019f, .135f), (.015f, .158f), (0, .172f));
            for (int k = 0; k < co.v.Count; k++) { var v = co.v[k]; float cou = Mathf.Clamp01((v.y - .03f) / .12f); co.v[k] = new Vector3(v.x, .115f - v.z + cou * cou * .045f, v.y); co.c[k] = v.z > .012f ? sable : nuit; } int t0 = co.v.Count; co.Barre(new Vector3(0, .158f, .160f), new Vector3(0, .148f, .222f), .0045f, 4, 1f); foreach (int s in new[] { -1, 1 }) co.Barre(new Vector3(s * .012f, 0, .004f), new Vector3(s * .012f, .09f, 0), .003f, 3, 1f); for (int k = t0; k < co.v.Count; k++) co.c[k] = feu;
            foreach (int s in new[] { -1, 1 }) { co.Face(nuit, new Vector3(0, .116f, -.120f), new Vector3(s * .020f, .116f, -.120f), new Vector3(s * .045f, .108f, -.290f), new Vector3(s * .024f, .108f, -.270f)); co.Face(feu, new Vector3(s * .024f, .108f, -.270f), new Vector3(s * .045f, .108f, -.290f), new Vector3(s * .070f, .098f, -.430f)); }
            var mo = ConstruireScenes.Uni("Oiseau", Color.white); mo.SetFloat("_Teinte", 1); mo.SetFloat("_Cull", 0); var corps = co.Finir("Oiseau_Corps");
            Mesh Aile(int s) { var a = new Forme(); a.Face(nuit, new Vector3(0, 0, .050f), new Vector3(s * .17f, .012f, .075f), new Vector3(s * .17f, .012f, .005f), new Vector3(0, 0, -.060f)); a.Face(nuit * 1.5f, new Vector3(s * .17f, .012f, .075f), new Vector3(s * .33f, .004f, .020f), new Vector3(s * .30f, .004f, -.015f), new Vector3(s * .17f, .012f, .005f)); a.Face(feu, new Vector3(s * .33f, .004f, .020f), new Vector3(s * .47f, -.010f, -.090f), new Vector3(s * .30f, .004f, -.015f)); return a.Finir("Oiseau_Aile_" + (s > 0 ? "D" : "G")); }
            var gauche = Aile(-1); var droite = Aile(1); var oi = Vide("Oiseaux", z2).AddComponent<Oiseaux>(); oi.envol = Son("Envol");
            Oiseaux.Oiseau Oiseau_(int k, Vector3 p, float e) { var g = Vide("Oiseau_" + (k + 1), oi.transform, p, Quaternion.Euler(0, k * 77f, 0)); g.transform.localScale = Vector3.one * e; Eclaire(Rendu(g, corps, mo)); Transform A(Mesh m, int s) { var w = Vide(s < 0 ? "Aile_G" : "Aile_D", g.transform, new Vector3(s * .024f, .130f, .010f)); w.transform.localPosition = new Vector3(s * .024f, .130f, .010f); Eclaire(Rendu(w, m, mo)); return w.transform; } return new Oiseaux.Oiseau { corps = g.transform, aileG = A(gauche, -1), aileD = A(droite, 1) }; }
            var haut = new Vector3(0, S, 150f); oi.tous = new[] { Oiseau_(0, Sol(2.3f, 147.3f), 1f), Oiseau_(1, mats[2] + Vector3.up * (Hm + .07f), 1f) }.Concat(new[] { (11.5f, 8.6f, 5.2f, 0f), (12.2f, 9.3f, 5.2f, 16f), (11.0f, 9.9f, 5.2f, 30f), (14.5f, 13.5f, -6f, 200f), (15.2f, 14.4f, -6f, 214f), (6.5f, 11.5f, 4.2f, 120f), (9f, 17f, -5f, 300f) }.Select((c, k) => { var o = Oiseau_(k + 2, haut + Vector3.up * c.Item2, 1.5f); o.vole = true; o.centre = haut + Vector3.up * c.Item2; o.rayon = c.Item1; o.vitesse = c.Item3; o.depart = c.Item4; return o; })).ToArray();

            // Feuilles des deux grands arbres, portees par le vent.
            var pf = Particules("Feuilles", z2, new Vector3(0, S + 4.6f, 150f), 34, 9f, .07f, new Color(.86f, .40f, .12f), true, new Vector3(13f, .6f, 16f)); var pm = pf.main; pm.playOnAwake = true; pm.startLifetime = new ParticleSystem.MinMaxCurve(8f, 9.5f); pm.startSize = new ParticleSystem.MinMaxCurve(.045f, .085f); pm.gravityModifier = 0f; pm.startRotation = new ParticleSystem.MinMaxCurve(0f, 6.28f); pm.startColor = new ParticleSystem.MinMaxGradient(new Color(.80f, .32f, .10f), new Color(.92f, .58f, .16f)); pm.prewarm = true;
            var vf = pf.velocityOverLifetime; vf.enabled = true; vf.space = ParticleSystemSimulationSpace.World; vf.x = .22f; vf.y = -.50f; vf.z = -.10f; var nf = pf.noise; nf.strength = .35f; nf.frequency = .35f; var rf = pf.rotationOverLifetime; rf.enabled = true; rf.z = new ParticleSystem.MinMaxCurve(-1.6f, 1.6f); var cf = pf.colorOverLifetime; var gf = new Gradient(); gf.SetKeys(new[] { new GradientColorKey(Color.white, 0) }, new[] { new GradientAlphaKey(0, 0), new GradientAlphaKey(1, .08f), new GradientAlphaKey(1, .9f), new GradientAlphaKey(0, 1) }); cf.color = gf; var xf = pf.GetComponent<ParticleSystemRenderer>(); xf.sharedMaterial = Interface("Feuille", null, 2990, false, false); xf.renderMode = ParticleSystemRenderMode.Billboard;
        }
        static void Fruit(Forme f, Vector3 c, float r) { int n = f.v.Count; f.Tour(6, 1f, (0, -r), (r * .87f, -r * .4f), (r * .87f, r * .45f), (0, r)); for (int k = n; k < f.v.Count; k++) { f.c[k] = Gris(f.v[k].y > 0 ? 1f : .8f); f.v[k] += c; } }
    }
}
