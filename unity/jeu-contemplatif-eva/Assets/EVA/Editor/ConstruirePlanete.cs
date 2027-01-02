using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEngine;

namespace Eva.Outils
{
    /// <summary>
    /// Scene 3 : la planete d'origine, en volume, pendant qu'elle se brise. Une croute de plaques epaisses, un coeur violet, des eclats qui partent.
    /// Tout le mouvement est dans le shader EVA/Planete (aucun script) : lent, continu, sans changement d'etat. Meme place, meme taille et meme point d'impact que dans ciels.py et scene3.py.
    /// Repere de la planete : x a droite, y en haut, z en s'eloignant de nous ; rayon 1.
    /// </summary>
    public static partial class ConstruireNarration
    {
        static readonly Vector3 PlaneteSens = new Vector3(.30f, .56f, .86f).normalized; static readonly Vector2 Impact = new Vector2(.06f, -.16f);
        const float PlaneteLoin = 3000f, PlaneteAngle = .30f;

        class Ecorce { public readonly List<Vector3> v = new List<Vector3>(), n = new List<Vector3>(); public readonly List<Vector4> a = new List<Vector4>(), b = new List<Vector4>(), c = new List<Vector4>(); public readonly List<int> t = new List<int>(); }

        static void Planete_(Transform p)
        {
            float rayon = PlaneteLoin * Mathf.Sin(PlaneteAngle); var droite = Vector3.Cross(Vector3.up, PlaneteSens).normalized; var haut = Vector3.Cross(PlaneteSens, droite);
            var g = Vide("Planete_Origine", p, new Vector3(0, 2f, 75f) + PlaneteSens * PlaneteLoin, Quaternion.LookRotation(PlaneteSens, haut)); g.transform.localScale = Vector3.one * rayon;
            var m = Actif(R + "Materiaux/Planete.mat", () => new Material(Shader.Find("EVA/Planete"))); m.shader = Shader.Find("EVA/Planete"); m.SetTexture("_Peau", Tex("S3_Planete")); m.SetVector("_Impact", new Vector4(Impact.x, Impact.y, -Mathf.Sqrt(1 - Impact.sqrMagnitude), 0)); m.renderQueue = 2460; EditorUtility.SetDirty(m);
            Rendu(g, PlaneteMaillage(), m);
            var e = Actif(R + "Materiaux/Planete_Energie.mat", () => new Material(Shader.Find("EVA/Planete Energie"))); e.shader = Shader.Find("EVA/Planete Energie"); e.renderQueue = 2980; EditorUtility.SetDirty(e);
            var q = Actif(R + "Maillages/Planete_Energie.asset", () => new Mesh { name = "Planete_Energie" }); q.Clear(); var v = new List<Vector3>(); var u = new List<Vector3>(); var t = new List<int>();
            void Carre(Vector3 c, float l, float genre) { int i = v.Count; foreach (var (x, y) in new[] { (-1, -1), (-1, 1), (1, 1), (1, -1) }) { v.Add(c + new Vector3(x, y, 0) * l); u.Add(new Vector3(x * l + c.x, y * l + c.y, genre)); } t.AddRange(new[] { i, i + 1, i + 2, i, i + 2, i + 3 }); }
            Carre(new Vector3(0, 0, .05f), 2.5f, 0f); Carre(new Vector3(Impact.x, Impact.y, -1.30f), .85f, 1f); q.SetVertices(v); q.SetUVs(0, u); q.SetTriangles(t, 0); q.RecalculateBounds(); EditorUtility.SetDirty(q);
            var h = Vide("Energie", g.transform, g.transform.position, g.transform.rotation); Rendu(h, q, e);
        }

        /// <summary>La grande faille, de bas en haut, en passant par l'impact : son abscisse pour une hauteur donnee.</summary>
        static float Faille(float y)
        {
            float x = y < Impact.y ? Mathf.Lerp(Impact.x, -.05f, (Impact.y - y) / .86f) : Mathf.Lerp(Impact.x, .34f, (y - Impact.y) / 1.19f); float d = Mathf.Min(1f, Mathf.Abs(y - Impact.y) * 3f); return x + d * (.055f * Mathf.Sin(y * 15f) + .035f * Mathf.Sin(y * 31f + 1f));
        }

        static Mesh PlaneteMaillage()
        {
            const float Creux = .80f; var al = new System.Random(5); float U(float a, float b) => a + (b - a) * (float)al.NextDouble(); var impact = new Vector3(Impact.x, Impact.y, -Mathf.Sqrt(1 - Impact.sqrMagnitude));
            // Boule en triangles egaux, dont on ne garde que le cote visible.
            float o = (1 + Mathf.Sqrt(5)) / 2; var s = new List<Vector3> { new Vector3(-1, o, 0), new Vector3(1, o, 0), new Vector3(-1, -o, 0), new Vector3(1, -o, 0), new Vector3(0, -1, o), new Vector3(0, 1, o), new Vector3(0, -1, -o), new Vector3(0, 1, -o), new Vector3(o, 0, -1), new Vector3(o, 0, 1), new Vector3(-o, 0, -1), new Vector3(-o, 0, 1) }.Select(x => x.normalized).ToList();
            var f = new[] { 0, 11, 5, 0, 5, 1, 0, 1, 7, 0, 7, 10, 0, 10, 11, 1, 5, 9, 5, 11, 4, 11, 10, 2, 10, 7, 6, 7, 1, 8, 3, 9, 4, 3, 4, 2, 3, 2, 6, 3, 6, 8, 3, 8, 9, 4, 9, 5, 2, 4, 11, 6, 2, 10, 8, 6, 7, 9, 8, 1 }.ToList(); List<Vector3> coeurS = null; List<int> coeurF = null;
            for (int k = 0; k < 4; k++)
            {
                if (k == 3) { coeurS = s.ToList(); coeurF = f.ToList(); }
                var mi = new Dictionary<long, int>(); var n = new List<int>(); int M(int a, int b) { long q = (long)Mathf.Min(a, b) << 32 | (uint)Mathf.Max(a, b); if (!mi.TryGetValue(q, out int r)) { r = s.Count; s.Add((s[a] + s[b]).normalized); mi[q] = r; } return r; }
                for (int i = 0; i < f.Count; i += 3) { int a = f[i], b = f[i + 1], c = f[i + 2], x = M(a, b), y = M(b, c), z = M(c, a); n.AddRange(new[] { a, x, z, b, y, x, c, z, y, x, y, z }); } f = n;
            }
            // Un peu de desordre, pour que les cassures ne suivent pas une trame.
            for (int i = 0; i < s.Count; i++) s[i] = (s[i] + new Vector3(U(-1, 1), U(-1, 1), U(-1, 1)) * .016f).normalized;
            // Plaques : petites pres de l'impact, grandes ailleurs, jamais a cheval sur la faille.
            float Cote(Vector3 q) => q.x < Faille(q.y) ? -1f : 1f; var germes = new List<Vector3>(); for (int k = 0; k < 4000 && germes.Count < 58; k++) { var q = new Vector3(U(-1, 1), U(-1, 1), U(-1, .35f)).normalized; float d = Vector3.Distance(q, impact); if (germes.All(g => Vector3.Distance(g, q) > .12f + .30f * Mathf.Min(1f, d))) germes.Add(q); }
            var groupes = new Dictionary<int, List<(int, int, int)>>();
            for (int i = 0; i < f.Count; i += 3)
            {
                var c = (s[f[i]] + s[f[i + 1]] + s[f[i + 2]]) / 3f; if (c.z > .22f || Vector3.Distance(c, impact) < .13f) continue; float cote = Cote(c); int g = -1; float mieux = 99f;
                for (int k = 0; k < germes.Count; k++) { float d = Vector3.Distance(c, germes[k]) + (Cote(germes[k]) != cote ? 9f : 0f); if (d < mieux) { mieux = d; g = k; } }
                if (!groupes.TryGetValue(g, out var l)) groupes[g] = l = new List<(int, int, int)>(); l.Add((f[i], f[i + 1], f[i + 2]));
            }
            var e = new Ecorce(); void Point(Vector3 v, Vector3 n, Vector4 a, Vector4 b, Vector4 c) { e.t.Add(e.v.Count); e.v.Add(v); e.n.Add(n); e.a.Add(a); e.b.Add(b); e.c.Add(c); }
            foreach (var l in groupes.Values)
            {
                var c = Vector3.zero; foreach (var (x, y, z) in l) c += s[x] + s[y] + s[z]; c.Normalize(); float d = Vector3.Distance(c, impact), cote = Cote(c);
                var part = c * (.045f + .15f * Mathf.Exp(-d * d / .16f)) * U(.6f, 1.4f) + new Vector3(cote * (.045f + .05f * Mathf.Max(0f, c.y)), 0, 0) + (c - impact) * .035f; var pivot = new Vector4(c.x, c.y, c.z, U(0, 6.28f)); var va = new Vector4(part.x, part.y, part.z, U(-.20f, .20f) * (.35f + Mathf.Exp(-d * d / .2f)));
                var bords = new HashSet<(int, int)>(); foreach (var (x, y, z) in l) foreach (var b in new[] { (x, y), (y, z), (z, x) }) if (!bords.Remove((b.Item2, b.Item1))) bords.Add(b); var chaud = new HashSet<int>(bords.SelectMany(b => new[] { b.Item1, b.Item2 }));
                foreach (var (x, y, z) in l) { var n = Vector3.Cross(s[y] - s[x], s[z] - s[x]).normalized; if (Vector3.Dot(n, s[x]) < 0) n = -n; foreach (int i in new[] { x, y, z }) Point(s[i], (n + s[i]).normalized, new Vector4(s[i].x * .5f + .5f, s[i].y * .5f + .5f, chaud.Contains(i) ? 1f : 0f, 0f), pivot, va); }
                foreach (var (x, y) in bords) { var n = Vector3.Cross(s[y] - s[x], s[x]).normalized; foreach (var (i, h) in new[] { (x, 1f), (x, 0f), (y, 1f), (y, 1f), (x, 0f), (y, 0f) }) Point(s[i] * Mathf.Lerp(Creux, 1f, h), n, new Vector4(s[i].x * .5f + .5f, s[i].y * .5f + .5f, h, 1f), pivot, va); }
            }
            // Eclats : ils sortent de la faille et de l'impact, s'eloignent, disparaissent, et d'autres les suivent.
            var oct = new[] { Vector3.right, Vector3.up, Vector3.left, Vector3.down, Vector3.forward, Vector3.back };
            for (int k = 0; k < 130; k++)
            {
                float y = k % 3 == 0 ? Impact.y + U(-.1f, .1f) : U(-.9f, 1f); float x = k % 3 == 0 ? Impact.x + U(-.1f, .1f) : Faille(y); var de = new Vector3(x, y, -Mathf.Sqrt(Mathf.Max(.02f, 1 - x * x - y * y))).normalized; var va = de * U(.35f, 1.0f) + new Vector3(U(-.25f, .35f), U(-.1f, .55f), U(-.2f, .2f)); float taille = U(.006f, .021f) * (k % 9 == 0 ? 1.7f : 1f), phase = U(0f, 1f), tour = U(-9f, 9f);
                var pts = oct.Select(w => Vector3.Scale(w, new Vector3(U(.6f, 1.3f), U(.6f, 1.3f), U(.6f, 1.3f))) * taille).ToArray();
                foreach (var (a, b, c) in new[] { (0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5) }) { var n = Vector3.Cross(pts[b] - pts[a], pts[c] - pts[a]).normalized; if (Vector3.Dot(n, pts[a]) < 0) n = -n; foreach (int i in new[] { a, b, c }) Point(de * .88f + pts[i], n, new Vector4(0, 0, phase, 2f), new Vector4(de.x * .88f, de.y * .88f, de.z * .88f, phase), new Vector4(va.x, va.y, va.z, tour)); }
            }
            for (int i = 0; i < coeurF.Count; i += 3) { var c = coeurS[coeurF[i]] + coeurS[coeurF[i + 1]] + coeurS[coeurF[i + 2]]; if (c.z > .9f) continue; for (int q = 0; q < 3; q++) { var w = coeurS[coeurF[i + q]]; Point(w * (Creux + .01f), w, new Vector4(0, 0, 0, 3f), default, default); } }
            // Le sens des faces : vers le dehors, d'apres leur normale.
            for (int i = 0; i < e.t.Count; i += 3) if (Vector3.Dot(Vector3.Cross(e.v[i + 1] - e.v[i], e.v[i + 2] - e.v[i]), e.n[i]) < 0) { int q = e.t[i + 1]; e.t[i + 1] = e.t[i + 2]; e.t[i + 2] = q; }
            var m = Actif(R + "Maillages/Planete.asset", () => new Mesh { name = "Planete" }); m.Clear(); m.SetVertices(e.v); m.SetNormals(e.n); m.SetUVs(0, e.a); m.SetUVs(1, e.b); m.SetUVs(2, e.c); m.SetTriangles(e.t, 0); m.bounds = new Bounds(Vector3.zero, Vector3.one * 5f); EditorUtility.SetDirty(m); Debug.Log($"PLANETE {e.t.Count / 3} triangles, {groupes.Count} plaques"); return m;
        }
    }
}
