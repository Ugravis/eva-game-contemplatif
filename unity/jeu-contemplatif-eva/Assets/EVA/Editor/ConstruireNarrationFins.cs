using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;

namespace Eva.Outils
{
    /// <summary>Les deux fins : capsule reparee sous la pluie, place a l'aube.</summary>
    public static partial class ConstruireNarration
    {
        // ------------------------------------------------------------ Rentrer : decor
        static readonly Vector3 Capsule_ = new Vector3(0, 0, -6.1f);      // place de la capsule dans la scene 1, gardee ici

        /// <summary>La capsule seule, sans epave ni sable. La porte est percee d'un vrai hublot : dehors, une ville, sa copie dans l'eau, et la pluie.</summary>
        internal static void DecorRetour()
        {
            var s = ConstruireScenes.Ouvrir(ConstruireScenes.FinRentrer, out var racine); var decor = Vide("Decor", racine).transform; var eva = ConstruireScenes.Zone_(racine, new Vector2(2.9f, 1.2f), new Vector3(-1.2f, 0, -3.4f), 90f, decor.gameObject);      // fond de la capsule vers le mur reel, porte vers le milieu de la salle
            var source = AssetDatabase.LoadAssetAtPath<GameObject>(R + "Modeles/S1/S1.fbx").GetComponentsInChildren<MeshFilter>().ToDictionary(m => m.name); var eclairage = Vide("Eclairage", racine).transform; var sonde = ConstruireScenes.Reflets(eclairage, Capsule_ + Vector3.up * 1.6f, 12, 64).transform;
            (Transform t, Mesh m, Material[] mats) Modele(string nom) { var f = source[nom]; return (Vide("Modele", null, ConstruireScenes.Pivot("S1", nom)).transform, f.sharedMesh, f.GetComponent<MeshRenderer>().sharedMaterials.Select(x => AssetDatabase.LoadAssetAtPath<Material>(R + "Materiaux/" + x.name + ".mat")).ToArray()); }
            MeshRenderer Fixe(string nom, Mesh m, Material[] mats, bool lumiere) { var r = Rendu(Vide(nom, decor), m, mats[0]); r.sharedMaterials = mats; r.receiveShadows = true; r.shadowCastingMode = ShadowCastingMode.On; r.reflectionProbeUsage = ReflectionProbeUsage.Simple; r.probeAnchor = sonde; if (!lumiere) return Eclaire(r); Unwrapping.GenerateSecondaryUVSet(m); GameObjectUtility.SetStaticEditorFlags(r.gameObject, StaticEditorFlags.ContributeGI | StaticEditorFlags.ReflectionProbeStatic); r.receiveGI = ReceiveGI.Lightmaps; r.scaleInLightmap = 2f; return r; }

            {      // Coque et meubles
                var (t, m, mats) = Modele("S1_Capsule_Fusion"); var b = Ilots(t, m, out _, out var lots, out var ilot); var sable = new HashSet<int>(); for (int k = 0; k < lots.Length; k++) if (mats[k].name == "S1_Sable") foreach (int i in lots[k]) sable.Add(ilot[i]);
                bool Ici(Bounds x) => Mathf.Abs(x.center.x) < 2.5f && x.center.y > -.7f && x.center.y < 5f && x.center.z > -8.9f && x.center.z < -3.9f && x.size.x < 6f && x.size.y < 6.5f && x.size.z < 6f; var pris = new HashSet<int>(b.Where(x => Ici(x.Value) && !sable.Contains(x.Key)).Select(x => x.Key));
                Fixe("Capsule", Compacter("S5_Capsule", t, m, mats, i => pris.Contains(ilot[i]), Vector3.zero, out var restes), restes, true); Object.DestroyImmediate(t.gameObject);
            }
            {      // Porte et hublot
                var (t, m, mats) = Modele("S1_Capsule_Porte_FERMEE"); var c = Vide("Essai", null, t.position).AddComponent<MeshCollider>(); c.sharedMesh = m; Physics.SyncTransforms(); var oeil = new Vector3(.006f, 1.62f, -6.1f); bool dos = Physics.queriesHitBackfaces; Physics.queriesHitBackfaces = true; if (!c.Raycast(new Ray(oeil, Vector3.forward), out var h, 4f)) Debug.LogError("Porte introuvable"); var n = h.normal.z < 0f ? -h.normal : h.normal; n.x = 0f; n.Normalize(); float epais = .03f; if (c.Raycast(new Ray(h.point + n * 1f, -n), out var h2, 1.2f)) epais = Mathf.Clamp(Vector3.Dot(h2.point - h.point, n), .03f, .35f); var p = h.point + n * epais; Physics.queriesHitBackfaces = dos; Object.DestroyImmediate(c.gameObject);
                const float Rh = .40f; var porte = Percer("S5_Porte", t, m, p, n, Rh, .45f); Object.DestroyImmediate(t.gameObject); Fixe("Porte", porte, mats, true);
                var f = new Forme(); f.Tore(Rh + .030f, .034f, epais * .5f + .072f, 32); for (int k = 0; k < 10; k++) { float a = k * Mathf.PI / 5; f.Boite(new Vector3(Mathf.Cos(a) * (Rh + .032f), -epais * .5f - .078f, Mathf.Sin(a) * (Rh + .032f)), new Vector3(.018f, .010f, .018f), .7f); } var q = Quaternion.FromToRotation(Vector3.up, n);
                var cu = ConstruireScenes.Uni("S5_Hublot", new Color(.62f, .30f, .12f)); cu.SetFloat("_Teinte", 1); var an = Eclaire(Rendu(Vide("Hublot", decor, p - n * (epais * .5f), q), f.Finir("S5_Hublot"), cu)); an.probeAnchor = sonde;
                var vers = Quaternion.LookRotation(-n, Vector3.up); for (int k = 0; k < 2; k++) Rendu(Vide("Gouttes_" + (k + 1), decor, p - n * (epais * .5f + .012f * k), vers), Plat("S5_Gouttes_" + (k + 1), 2.1f * Rh, 2.1f * Rh, new Rect(0, 0, k == 0 ? 1.2f : .7f, k == 0 ? 1.2f : .7f)), Interface("S5_Gouttes", Tex("S5_Gouttes"), 2996, false, false));
            }
            var ecran = Actif(R + "Materiaux/S5_Ecrans.mat", () => new Material(Shader.Find("EVA/Decor"))); ecran.CopyPropertiesFromMaterial(AssetDatabase.LoadAssetAtPath<Material>(R + "Materiaux/S1_Ecrans.mat")); ecran.SetTexture("_EmissionMap", Tex("S5_Ecrans")); ecran.SetColor("_EmissionColor", Color.white * 1.05f); EditorUtility.SetDirty(ecran);
            for (int k = 1; k < 5; k++) { var (t, m, _) = Modele("S1_Capsule_Ecran_0" + k); var r = Rendu(Vide("Ecran_" + k, decor, t.position), m, ecran); Object.DestroyImmediate(t.gameObject); }
            foreach (var nom in new[] { "S1_Capsule_Bouton_Ejection", "S1_Prise_Extincteur", "S1_Prise_Fiche", "S1_Prise_Plante", "S1_Prise_Tasse" }) { var (t, m, mats) = Modele(nom); var r = Eclaire(Rendu(Vide(nom, decor, t.position), m, mats[0])); r.sharedMaterials = mats; Object.DestroyImmediate(t.gameObject); }
            Eclaire(Rendu(Vide("Panneau_Sortie", decor), new Mesh(), ecran)).gameObject.SetActive(false); Object.DestroyImmediate(decor.Find("Panneau_Sortie").gameObject);

            // Dehors
            var mi = ConstruireScenes.Uni("S5_Immeubles", new Color(.016f, .018f, .032f), Color.white * 1.15f); mi.SetTexture("_EmissionMap", Tex("S5_Facades")); mi.SetFloat("_TeinteEmission", 1); mi.SetFloat("_Teinte", 1); mi.SetFloat("_Cull", 0); EditorUtility.SetDirty(mi); Rendu(Vide("Ville", decor), Ville(), mi);
            var pl = Vide("Pluie", decor, new Vector3(0, 4.6f, .6f)).AddComponent<ParticleSystem>(); { var m = pl.main; m.loop = true; m.playOnAwake = true; m.prewarm = true; m.maxParticles = 260; m.startLifetime = .62f; m.startSpeed = 0f; m.startSize = new ParticleSystem.MinMaxCurve(.005f, .010f); m.startColor = new ParticleSystem.MinMaxGradient(new Color(.16f, .19f, .27f), new Color(.34f, .40f, .54f)); m.simulationSpace = ParticleSystemSimulationSpace.World; var e = pl.emission; e.rateOverTime = 400; var f = pl.shape; f.shapeType = ParticleSystemShapeType.Box; f.scale = new Vector3(9f, 1.2f, 8f); var v = pl.velocityOverLifetime; v.enabled = true; v.space = ParticleSystemSimulationSpace.World; v.x = .5f; v.y = -9f; v.z = 0f; var r = pl.GetComponent<ParticleSystemRenderer>(); r.sharedMaterial = LueurDe("S5_Pluie", new Color(.55f, .62f, .80f)); r.renderMode = ParticleSystemRenderMode.Stretch; r.velocityScale = .035f; r.lengthScale = 1f; r.shadowCastingMode = ShadowCastingMode.Off; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; }

            // Lumiere : plafonnier chaud, et le vert doux des ecrans.
            foreach (var (p, force, c) in new[] { (new Vector3(0, 2.75f, -6.1f), 2.1f, new Color(1f, .82f, .62f)), (new Vector3(-1.15f, 1.35f, -6.9f), .045f, new Color(.45f, 1f, .68f)), (new Vector3(1.15f, 1.35f, -6.9f), .045f, new Color(.45f, 1f, .68f)) }) { var l = Vide("Lampe_Precalculee", eclairage, p).AddComponent<Light>(); l.type = LightType.Point; l.lightmapBakeType = LightmapBakeType.Baked; l.shadows = LightShadows.Soft; l.color = c; l.intensity = force; l.range = 9f; }
            var pts = new List<Vector3>(); foreach (float x in new[] { -1f, 0f, 1f }) foreach (float y in new[] { .25f, 1.1f, 2.1f }) foreach (float z in new[] { -7f, -6.1f, -5.2f }) pts.Add(new Vector3(x, y, z)); Vide("Sondes_Lumiere", eclairage).AddComponent<LightProbeGroup>().probePositions = pts.ToArray();
            ConstruireScenes.Panorama(ConstruireScenes.FinRentrer, "S5_nuit_360.jpg", 1f, new Color(.5f, .5f, .5f, .5f), new Color(.10f, .11f, .16f));
            Scene("S5_Retour"); ConstruireScenes.Reglages(ConstruireScenes.FinRentrer); EditorSceneManager.MarkSceneDirty(s); EditorSceneManager.SaveScene(s, ConstruireScenes.Chemin(ConstruireScenes.FinRentrer));
        }

        /// <summary>Immeubles devant la porte, et leur reflet sur le sol trempe : les memes, retournes et assombris.</summary>
        static Mesh Ville()
        {
            var al = new System.Random(5); float A(float a, float b) => a + (float)al.NextDouble() * (b - a); var v = new List<Vector3>(); var u = new List<Vector2>(); var c = new List<Color>(); var n = new List<Vector3>(); var t = new List<int>(); const float Sol = -.5f;
            for (int k = 0; k < 44; k++)
            {
                float d = k < 12 ? A(34f, 52f) : A(58f, 130f), a = (-62f + 124f * ((k < 12 ? k / 12f : (k - 12) / 32f) + A(0f, .03f))) * Mathf.Deg2Rad, l = A(7f, 15f), p = A(7f, 12f), h = (k < 12 ? A(7f, 15f) : A(14f, 46f)); var o = new Vector3(Mathf.Sin(a) * d, Sol, Mathf.Cos(a) * d - 5f); var q = Quaternion.Euler(0, a * Mathf.Rad2Deg + A(-22f, 22f), 0); var du = new Vector2(al.Next(16), al.Next(16)) / 16f;
                foreach (int s in new[] { 1, -1 })
                {
                    float clair = (s > 0 ? 1f : .30f) * (d > 54f ? .62f : 1f); void Mur(Vector3 x0, Vector3 x1) { int i = v.Count; float w = (x1 - x0).magnitude; foreach (var (x, y) in new[] { (x0, 0f), (x0, h), (x1, h), (x1, 0f) }) { v.Add(o + q * x + Vector3.up * (y * s)); u.Add(du + new Vector2((x == x0 ? 0f : w) / 26f, y / 40f)); c.Add(new Color(clair, clair, clair, 1f)); n.Add(Vector3.up); } t.AddRange(new[] { i, i + 1, i + 2, i, i + 2, i + 3 }); }
                    Mur(new Vector3(-l / 2, 0, -p / 2), new Vector3(l / 2, 0, -p / 2)); Mur(new Vector3(l / 2, 0, -p / 2), new Vector3(l / 2, 0, p / 2)); Mur(new Vector3(-l / 2, 0, p / 2), new Vector3(-l / 2, 0, -p / 2));
                }
            }
            var m = Actif(R + "Maillages/S5_Ville.asset", () => new Mesh { name = "S5_Ville" }); m.Clear(); m.SetVertices(v); m.SetUVs(0, u); m.SetColors(c); m.SetNormals(n); m.SetTriangles(t, 0); m.RecalculateBounds(); EditorUtility.SetDirty(m); return m;
        }

        struct Coin { public Vector3 p, n; public Vector4 t; public Vector2 u; public Color c; public static Coin Entre(Coin a, Coin b, float k) => new Coin { p = Vector3.Lerp(a.p, b.p, k), n = Vector3.Lerp(a.n, b.n, k).normalized, t = Vector4.Lerp(a.t, b.t, k), u = Vector2.Lerp(a.u, b.u, k), c = Color.Lerp(a.c, b.c, k) }; }

        /// <summary>Perce un trou rond dans un maillage, sur toute son epaisseur : chaque triangle perd ce qui tombe dans le polygone. Le maillage rendu est dans le monde, et sa premiere matiere, la tole, retournee : on ne la voit que de l'interieur.</summary>
        static Mesh Percer(string nom, Transform t, Mesh o, Vector3 centre, Vector3 axe, float rayon, float portee)
        {
            const int N = 28; var v = o.vertices; var no = o.normals; var ta = o.tangents; var uv = o.uv; var co = o.colors; var x = Vector3.Cross(axe, Vector3.up).normalized; var y = Vector3.Cross(axe, x); var L = new List<Coin>(); var parts = new List<List<int>>();
            float Hors(Coin q, int k) { float a = k * Mathf.PI * 2 / N; var e = q.p - centre; return Vector3.Dot(e, x) * Mathf.Cos(a) + Vector3.Dot(e, y) * Mathf.Sin(a) - rayon; }
            List<Coin> Garder(List<Coin> f, int k, bool dehors) { var r = new List<Coin>(); for (int i = 0; i < f.Count; i++) { var a = f[i]; var b = f[(i + 1) % f.Count]; float da = Hors(a, k), db = Hors(b, k); if (!dehors) { da = -da; db = -db; } if (da >= 0f) r.Add(a); if (da >= 0f != db >= 0f) r.Add(Coin.Entre(a, b, da / (da - db))); } return r; }
            for (int s = 0; s < o.subMeshCount; s++)
            {
                var r = new List<int>(); parts.Add(r); void Poser_(List<Coin> f) { if (f.Count < 3) return; int i = L.Count; L.AddRange(f); for (int q = 2; q < f.Count; q++) r.AddRange(s == 0 ? new[] { i, i + q, i + q - 1 } : new[] { i, i + q - 1, i + q }); } var tr = o.GetTriangles(s);
                for (int i = 0; i < tr.Length; i += 3)
                {
                    var f = Enumerable.Range(0, 3).Select(q => { int j = tr[i + q]; return new Coin { p = t.TransformPoint(v[j]), n = s == 0 ? -no[j] : no[j], t = ta.Length > 0 ? ta[j] : Vector4.zero, u = uv[j], c = co.Length > 0 ? co[j] : Color.white }; }).ToList();
                    if (f.All(q => Mathf.Abs(Vector3.Dot(q.p - centre, axe)) > portee) || Enumerable.Range(0, N).Any(k => f.All(q => Hors(q, k) >= 0f))) { Poser_(f); continue; }
                    for (int k = 0; k < N && f.Count > 2; k++) { Poser_(Garder(f, k, true)); f = Garder(f, k, false); }
                }
            }
            var m = Actif(R + "Maillages/" + nom + ".asset", () => new Mesh { name = nom }); m.Clear(); m.SetVertices(L.Select(q => q.p).ToList()); m.SetNormals(L.Select(q => q.n).ToList()); m.SetTangents(L.Select(q => q.t).ToList()); m.SetColors(L.Select(q => q.c).ToList()); m.SetUVs(0, L.Select(q => q.u).ToList()); m.subMeshCount = parts.Count; for (int s = 0; s < parts.Count; s++) m.SetTriangles(parts[s], s); m.RecalculateBounds(); EditorUtility.SetDirty(m); return m;
        }

        // ------------------------------------------------------------ Recits
        static (Transform racine, Transform z1) DebutFin(params string[] obstacles)
        {
            var ancien = Trouver(Racine); if (ancien) Object.DestroyImmediate(ancien.gameObject); var eva = Object.FindFirstObjectByType<SceneEva>(FindObjectsInactive.Include); var racine = new GameObject(Racine).transform; var z1 = Vide("Zone_1", racine).transform; eva.zones[0].objets = eva.zones[0].objets.Where(o => o).Append(z1.gameObject).ToArray();
            foreach (var nom in obstacles) { var o = Trouver(nom); var c = Vide("Obstacle_" + nom, z1, o.position, o.rotation).AddComponent<MeshCollider>(); c.sharedMesh = o.GetComponent<MeshFilter>().sharedMesh; } Physics.SyncTransforms(); return (racine, z1);
        }

        static void Retour()
        {
            var (racine, z1) = DebutFin("Capsule", "Porte"); var re = Vide("Recit", racine).AddComponent<RecitRetour>(); re.appel = Son("Radio_Appel"); re.voix = Son("Radio_Voix"); re.motif = Son("Motif_Complet"); re.gouttes = new[] { Trouver("Gouttes_1").GetComponent<Renderer>(), Trouver("Gouttes_2").GetComponent<Renderer>() };

            // Une caisse au milieu, le livre et la radio dessus.
            Surface(new Vector3(0, 1f, -5.42f), new Vector3(0, -1f, -5.42f), out var sol, out _); const float Hc = .74f; var f = new Forme(); void Teinte(Color c, System.Action a) { int n = f.v.Count; a(); for (int k = n; k < f.v.Count; k++) { float g = f.c[k].r; f.c[k] = new Color(c.r * g, c.g * g, c.b * g, 1f); } }
            Teinte(new Color(.47f, .45f, .40f), () => { f.Boite(Vector3.up * .03f, new Vector3(.76f, Hc - .07f, .42f)); f.Boite(Vector3.up * (Hc - .04f), new Vector3(.80f, .04f, .46f)); }); Teinte(new Color(.72f, .32f, .11f), () => { foreach (int s in new[] { -1, 1 }) { f.Boite(new Vector3(s * .30f, .028f, 0), new Vector3(.06f, Hc - .066f, .428f)); f.Boite(new Vector3(s * .36f, 0, 0), new Vector3(.07f, .03f, .40f)); } }); Teinte(new Color(.14f, .13f, .13f), () => f.Boite(new Vector3(0, .42f, -.212f), new Vector3(.18f, .05f, .02f)));
            var ca = Vide("Caisse", z1, sol); var mc = ConstruireScenes.Uni("S5_Caisse", Color.white); mc.SetFloat("_Teinte", 1); Eclaire(Rendu(ca, f.Finir("S5_Caisse"), mc)); var bc = ca.AddComponent<BoxCollider>(); bc.center = Vector3.up * Hc / 2; bc.size = new Vector3(.80f, Hc, .46f); Physics.SyncTransforms(); var haut = sol + Vector3.up * Hc;
            re.livre = Livre_("Retour", z1, haut + new Vector3(-.16f, 0, 0), Vector3.forward, new Color(.28f, .16f, .42f)).objet;

            f = new Forme(); Teinte(new Color(.20f, .21f, .20f), () => { f.Boite(Vector3.zero, new Vector3(.066f, .150f, .036f)); f.Barre(new Vector3(-.022f, .15f, 0), new Vector3(-.022f, .265f, 0), .0055f, 8, 1f); f.Barre(new Vector3(.020f, .15f, 0), new Vector3(.020f, .166f, 0), .009f, 10, 1.3f); }); Teinte(new Color(.72f, .32f, .11f), () => { f.Boite(new Vector3(0, .004f, 0), new Vector3(.070f, .012f, .040f)); f.Boite(new Vector3(-.0345f, .085f, 0), new Vector3(.006f, .040f, .018f)); }); Teinte(new Color(.07f, .07f, .07f), () => { for (int k = 0; k < 6; k++) f.Boite(new Vector3(0, .030f + k * .009f, -.0182f), new Vector3(.044f, .004f, .002f)); }); Teinte(new Color(.55f, .82f, .62f), () => f.Boite(new Vector3(0, .104f, -.0182f), new Vector3(.044f, .022f, .002f)));
            var bas = f.v.Aggregate(Vector3.Min); var som = f.v.Aggregate(Vector3.Max); var mi = (bas + som) / 2f; var ra = Chose("Radio", z1, haut + new Vector3(.24f, 0, -.02f), Quaternion.Euler(0, -14f, 0), f, Color.white, .3f, .4f, ""); ra.action = "Prendre la radio"; ra.son = Son("Declic"); ra.trace = 0f; ra.poignees = new[] { new Poignee { barre = true, autourY = true, serre = .70f, point = new Vector3(0, .060f - mi.y, 0), normale = Vector3.forward } }; re.radio = ra;
            var vo = new Forme(); vo.Tour(8, 1f, (.0038f, 0), (.0032f, .003f), (0, .0036f)); re.voyant = Rendu(Vide("Radio_Voyant", ra.transform, new Vector3(.022f, .138f, -.018f) - mi, Quaternion.Euler(-90f, 0, 0)), vo.Finir("Radio_Voyant"), LueurDe("Radio_Voyant", new Color(.5f, 2.2f, 1.0f)));

            var am = Ambiance_(racine, out _); re.ambiance = am; am.lieux = new[] { new Ambiance.Lieu { nom = "Capsule", zone = 0, fond = Son("Ambiance_Pluie"), volumeFond = 1f, salle = AudioReverbPreset.Room }, new Ambiance.Lieu { nom = "Fin" } };
        }

        static void Aube()
        {
            var (racine, z1) = DebutFin("S2_Ville_Secteur_Ouest_Sud", "S2_Place_Fixe", "S2_Place_Details"); var re = Vide("Recit", racine).AddComponent<RecitAube>(); re.salut = Son("Salut"); re.motif = Son("Motif_Complet"); var c = new Vector3(0, -60f, 150f); re.centre = Vide("Centre", z1, c).transform;
            VieDeLaPlace(z1); Object.DestroyImmediate(z1.Find("Harpe").GetComponent<Interactif>());      // rien a faire ici que saluer
            // Huit personnes au premier rang, treize derriere, toutes autour du medaillon.
            var l = new List<Habitants.Installe>(); void Un(int qui, float angle, float r) { var d = new Vector3(Mathf.Sin(angle * Mathf.Deg2Rad), 0, Mathf.Cos(angle * Mathf.Deg2Rad)); for (int k = 0; k < 12 && Physics.CheckCapsule(c + d * r + Vector3.up * .5f, c + d * r + Vector3.up * 1.5f, .22f, ~0, QueryTriggerInteraction.Ignore); k++) r -= .12f; l.Add(new Habitants.Installe { planche = 0, debut = qui * 16, images = 16, jeu = Habitants.Jeu.Salut, taille = 1f, position = c + d * r, regard = c, figure = true }); }
            int[] rang = { 1, 3, 4, 0, 7, 5, 2, 6 }; for (int k = 0; k < 8; k++) Un(rang[k], 180f + k * 45f, 2.55f + k % 2 * .15f); int[] fond = { 5, 7, 3, 4, 7, 3, 5, 4, 3, 7, 4, 5, 3 }; for (int k = 0; k < 13; k++) Un(fond[k], 193f + k * 27.7f, 4.0f + k % 3 * .3f);
            var h = Vide("Accueil", z1).AddComponent<Habitants>(); h.installes = l.ToArray(); h.planches = new[] { ConstruireScenes.Accueil() }; h.sonde = Vide("Sonde_Accueil", h.transform, c + Vector3.up * 1.2f).transform; re.foule = h;
            re.reponse = Lieu_("Saluer", z1, c + Vector3.up * 1.4f, 0f, "Lever la main pour saluer", "", 0f);
            var am = Ambiance_(racine, out var P); re.ambiance = am; am.lieux = new[] { new Ambiance.Lieu { nom = "Place", zone = 0, fond = Son("Ambiance_Aube"), volumeFond = 1f, musique = Son("Musique_Decouverte"), volumeMusique = .45f, salle = AudioReverbPreset.Plain }, new Ambiance.Lieu { nom = "Fin" } };
        }
    }
}
