using System.Collections.Generic;
using System.IO;
using System.Linq;
using TMPro;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

namespace Eva.Outils
{
    /// <summary>Objets communs a plusieurs scenes : livres, longues-vues, et pieces retirees du decor sans refaire les lumieres.</summary>
    public static partial class ConstruireNarration
    {
        [System.Serializable] class Ouvrages { public Ouvrage[] livres; }
        [System.Serializable] class Ouvrage { public string id, titre; public string[] pages; }
        const string Livres = R + "Narration/Livres.json";
        const float PageL = .19f, PageH = .26f, EmPage = .0126f;

        /// <summary>Jamais de « : » ou de « ? » seul en debut de ligne.</summary>
        static string Insecable(string s) { foreach (var c in ":;?!»") s = s.Replace(" " + c, "\u00A0" + c); return s.Replace("« ", "«\u00A0"); }

        /// <summary>Livre ferme, pose a plat. haut : sens de lecture, du bas vers le haut de la page.</summary>
        static Livre Livre_(string id, Transform p, Vector3 sol, Vector3 haut, Color cuir)
        {
            var o = JsonUtility.FromJson<Ouvrages>(File.ReadAllText(Livres)).livres.First(x => x.id == id); var police = AssetDatabase.LoadAssetAtPath<TMP_FontAsset>(Police); var encre = AssetDatabase.LoadAssetAtPath<Material>(R + "Materiaux/Texte_Decor.mat");
            Color papier = new Color(.93f, .87f, .74f), tranche = new Color(.74f, .66f, .52f), dore = new Color(.86f, .62f, .24f); var mat = ConstruireScenes.Uni("Livre", Color.white, Color.white * .20f); mat.SetFloat("_Teinte", 1); mat.SetFloat("_TeinteEmission", 1);
            const float Dos = .019f, Devant = .006f, B = .006f; void Pave(Forme f, float x0, float x1, float h, float z0, float z1, Color c) { int n = f.v.Count; f.Boite(new Vector3((x0 + x1) / 2f, -h / 2f, (z0 + z1) / 2f), new Vector3(x1 - x0, h, z1 - z0)); for (int k = n; k < f.v.Count; k++) f.c[k] = c * f.c[k].r; }
            void Cercle(Forme f, float x, float y, float r, float z, int s) { for (int k = 0; k < 20; k++) { Vector3 P(int q, float e) { float a = (40f + q * 14f) * Mathf.Deg2Rad; return new Vector3(x + Mathf.Cos(a) * e, y + Mathf.Sin(a) * e, z); } if (s > 0) f.Face(dore, P(k, r - .0022f), P(k + 1, r - .0022f), P(k + 1, r + .0022f), P(k, r + .0022f)); else f.Face(dore, P(k, r - .0022f), P(k, r + .0022f), P(k + 1, r + .0022f), P(k + 1, r - .0022f)); } }

            // Centre de gravite au milieu du livre ferme ; les pages regardent -z.
            var g = Vide("Livre_" + id, p, sol + Vector3.up * (Dos + .002f), Quaternion.LookRotation(Vector3.down, haut)); var d = new Forme(); var tenu = Actif(R + "Materiaux/Livre_Tenu.mat", () => new Material(mat)); tenu.CopyPropertiesFromMaterial(mat); tenu.SetFloat("_Pochoir", 1f); EditorUtility.SetDirty(tenu);
            Pave(d, 0f, PageL, PageH, 0f, Dos - .004f, papier); Pave(d, -.004f, PageL + B, PageH + 2 * B, Dos - .004f, Dos, cuir); Pave(d, -.010f, 0f, PageH + 2 * B, -Devant, Dos, cuir * .8f); var r0 = Eclaire(Rendu(g, d.Finir("Livre_Dos_" + id), mat));
            var c = Vide("Couverture", g.transform); var e = new Forme(); Pave(e, -PageL, -.003f, PageH, 0f, Devant - .003f, papier); Pave(e, -PageL - B, 0f, PageH + 2 * B, Devant - .003f, Devant, cuir); Cercle(e, -PageL / 2f, -.055f, .026f, Devant + .0004f, 1); Cercle(e, -PageL / 2f, -.055f, .016f, Devant + .0004f, 1); var r1 = Eclaire(Rendu(c, e.Finir("Livre_Couverture_" + id), mat));
            // La feuille prend la teinte des cotes d'une boite (.8), celle des pages posees : sinon elle parait plus claire le temps de tourner.
            var f1 = Vide("Feuille", g.transform, new Vector3(0, 0, -.0012f)); var fe = new Forme(); Vector3 a0 = new Vector3(.002f, -PageH / 2f, 0), a1 = new Vector3(.002f, PageH / 2f, 0), a2 = new Vector3(PageL - .002f, PageH / 2f, 0), a3 = new Vector3(PageL - .002f, -PageH / 2f, 0); fe.Face(papier * .8f, a0, a1, a2, a3); fe.Face(papier * .8f, a3, a2, a1, a0); var r2 = Eclaire(Rendu(f1, fe.Finir("Livre_Feuille"), mat));

            TextMeshPro T(string nom, Transform t, float x, float z, bool dos, float em, float l, float h, float y = 0f)
            {
                var q = Texte(nom, t, new Vector3(x, y, z), new Vector2(l, h), em, TextAlignmentOptions.TopLeft, police); q.fontSharedMaterial = encre; q.color = new Color(.13f, .08f, .07f); q.textWrappingMode = TextWrappingModes.Normal; q.lineSpacing = 6f; if (dos) q.transform.localRotation = Quaternion.Euler(0, 180f, 0); return q;
            }
            var l0 = g.AddComponent<Livre>(); l0.couverture = c.transform; l0.feuille = f1.transform; l0.largeur = PageL; l0.hauteur = PageH; l0.pages = o.pages = o.pages.Select(Insecable).ToArray(); l0.son = Son("Page"); l0.sonPose = Son("Lacher"); l0.epaisseur = Dos; l0.corps = new Renderer[] { r0, r1, r2 }; l0.mobiles = new Renderer[] { r1, r2 }; l0.pose = mat; l0.tenu = tenu; foreach (var x in l0.corps) x.probeAnchor = g.transform; const float Tl = PageL - .034f, Th = PageH - .080f;
            l0.gauche = T("Texte_Gauche", c.transform, -PageL / 2f, -.0006f, false, EmPage, Tl, Th); l0.droite = T("Texte_Droite", g.transform, PageL / 2f, -.0006f, false, EmPage, Tl, Th); l0.recto = T("Texte_Recto", f1.transform, PageL / 2f, -.0006f, false, EmPage, Tl, Th); l0.verso = T("Texte_Verso", f1.transform, PageL / 2f, .0006f, true, EmPage, Tl, Th);
            // Mots a toucher, dans les coins. Une fine ligne au-dessus les separe du texte.
            TextMeshPro Mot(string nom, Transform t, float x, float y, float z, bool dos, bool aDroite, string s) { var q = T(nom, t, x, z, dos, .0112f, Tl, .02f, y); q.alignment = aDroite ? TextAlignmentOptions.Right : TextAlignmentOptions.Left; q.textWrappingMode = TextWrappingModes.NoWrap; q.color = new Color(.42f, .27f, .17f); q.text = s; return q; }
            const float Yb = -PageH / 2f + .020f, Yh = PageH / 2f - .018f; l0.precedente = Mot("Mot_Precedente", c.transform, -PageL / 2f, Yb, -.0006f, false, false, "‹ Page précédente"); l0.suivante = Mot("Mot_Suivante", g.transform, PageL / 2f, Yb, -.0006f, false, true, "Page suivante ›"); l0.fermer = Mot("Mot_Fermer", g.transform, PageL / 2f, Yh, -.0006f, false, true, "Fermer");
            Mot("Mot_Fermer_Feuille", f1.transform, PageL / 2f, Yh, -.0006f, false, true, "Fermer"); l0.suivanteFeuille = Mot("Mot_Suivante_Feuille", f1.transform, PageL / 2f, Yb, -.0006f, false, true, "Page suivante ›"); l0.precedenteFeuille = Mot("Mot_Precedente_Feuille", f1.transform, PageL / 2f, Yb, .0006f, true, false, "‹ Page précédente");
            var ti = T("Titre", c.transform, -PageL / 2f, Devant + .0008f, true, .0185f, PageL - .02f, .09f, .055f); ti.alignment = TextAlignmentOptions.Center; ti.textWrappingMode = TextWrappingModes.NoWrap; ti.color = new Color(.95f, .78f, .45f); ti.text = o.titre;
            foreach (var x in o.pages) { var n = l0.droite.GetPreferredValues(x, Tl, 0f); if (n.y > Th) Debug.LogError($"Livre {id} : page trop longue ({n.y:F3} m pour {Th:F3}) : {x}"); }

            var b = new Bounds(new Vector3(PageL / 2f, 0, (Dos - Devant) / 2f), new Vector3(PageL + .02f, PageH + .012f, Dos + Devant)); var i = g.AddComponent<Interactif>(); i.geste = Geste.Saisir; i.action = "Prendre et lire"; i.actionTenue = "tourner la page"; i.taille = b.size; i.trace = 0f; i.dureeEclat = .3f; i.sonChoc = Son("Choc"); i.volume = .4f; i.decalagePoint = new Vector3(PageL / 2f, PageH / 2f + .035f, -.03f);
            var bc = g.AddComponent<BoxCollider>(); bc.center = b.center; bc.size = b.size; i.forme = bc; l0.volume = bc; var rb = g.AddComponent<Rigidbody>(); rb.mass = .5f; rb.linearDamping = .3f; rb.angularDamping = .8f; rb.isKinematic = true; rb.collisionDetectionMode = CollisionDetectionMode.ContinuousSpeculative;
            // Une main a plat sous la reliure, pouce vers le haut des pages : doigts presque tendus, aucun ne traverse les pages.
            i.poignees = new[] { new Poignee { point = new Vector3(.004f, -.085f, Dos + .021f), normale = Vector3.back, pouce = Vector3.up, serre = .04f } }; i.positionTenue = new Vector3(0, 0, -.06f); l0.objet = i; return l0;
        }

        /// <summary>Longue-vue couchee sur un petit pied, a hauteur de main. sens : direction du bout large.</summary>
        static LongueVue LongueVue_(string nom, Transform p, Vector3 sol, Vector3 sens, Color pied, string replique, string decouverte, Vector3 cible, float marge, float champ)
        {
            sens = Vector3.ProjectOnPlane(sens, Vector3.up).normalized; const float H = 1.12f; var s = new Forme(); s.Tour(12, .8f, (.17f, 0), (.17f, .03f), (.06f, .06f), (.038f, .10f), (.030f, H * .5f), (.036f, H - .09f), (.060f, H - .05f), (.060f, H - .035f), (0, H - .035f));
            foreach (int k in new[] { -1, 1 }) { var q = Quaternion.LookRotation(sens); int n = s.v.Count; s.Boite(new Vector3(0, H - .04f, k * .055f), new Vector3(.075f, .05f, .012f)); for (int z = n; z < s.v.Count; z++) s.v[z] = q * s.v[z]; }
            var gp = Vide(nom + "_Pied", p, sol); var ms = ConstruireScenes.Uni(nom + "_Pied", pied); ms.SetFloat("_Teinte", 1); Eclaire(Rendu(gp, s.Finir(nom + "_Pied"), ms)); var cc = gp.AddComponent<CapsuleCollider>(); cc.radius = .06f; cc.height = H; cc.center = Vector3.up * (H * .5f - .03f);

            var f = new Forme(); Color laiton = new Color(.95f, .68f, .30f), cuir = new Color(.30f, .17f, .13f), verre = new Color(.30f, .22f, .48f); void Etage(Color c, params (float, float)[] q) { int n = f.v.Count; f.Tour(14, 1f, q); for (int k = n; k < f.v.Count; k++) f.c[k] = c; }
            Etage(verre, (0, -.147f), (.030f, -.147f)); Etage(laiton, (.030f, -.147f), (.030f, -.150f), (.0345f, -.150f), (.0345f, -.128f), (.031f, -.124f)); Etage(cuir, (.031f, -.124f), (.030f, -.030f)); Etage(laiton, (.030f, -.030f), (.033f, -.028f), (.033f, -.016f), (.0245f, -.014f), (.0240f, .052f), (.027f, .054f), (.027f, .064f), (.0190f, .066f), (.0185f, .125f), (.024f, .130f), (.024f, .150f), (.014f, .150f)); Etage(verre, (.014f, .147f), (0, .147f));
            var i = Chose(nom, p, sol + Vector3.up * (H - .032f), Quaternion.FromToRotation(Vector3.down, sens), f, Color.white, .5f, .5f, ""); i.action = "Prendre la longue-vue"; i.actionTenue = "regarder"; i.consigneTenue = "Porter à l'œil"; i.sonChoc = Son("Metal_Froid_1"); i.decalagePoint = Quaternion.Inverse(i.transform.rotation) * (Vector3.up * .075f);
            var haut = new Poignee { barre = true, autourY = true, serre = .70f, point = new Vector3(0, .005f, 0), normale = Vector3.forward, pouce = Vector3.up }; i.poignees = new[] { haut, new Poignee { barre = true, autourY = true, serre = .70f, point = haut.point, normale = Vector3.forward, pouce = Vector3.down } }; i.rotationTenue = new Vector3(-90f, 0, 0);

            var l = i.gameObject.AddComponent<LongueVue>(); l.objet = i; l.son = Son("Cran"); l.sonPose = Son("Metal_Froid_2"); l.replique = replique; l.decouverte = decouverte; l.cible = cible.normalized; l.marge = marge; var v = Vide(nom + "_Vue", p); var cam = v.AddComponent<Camera>(); cam.enabled = false; cam.fieldOfView = champ; cam.nearClipPlane = .5f; cam.farClipPlane = 4000f; cam.stereoTargetEye = StereoTargetEyeMask.None; cam.clearFlags = CameraClearFlags.Skybox; cam.depth = -10; cam.cullingMask = ~(1 << LongueVue.CoucheEcran); cam.allowHDR = false; l.vue = cam;
            var u = v.AddComponent<UnityEngine.Rendering.Universal.UniversalAdditionalCameraData>(); u.allowXRRendering = false; u.renderPostProcessing = false; u.renderShadows = false; u.requiresColorOption = UnityEngine.Rendering.Universal.CameraOverrideOption.Off; u.requiresDepthOption = UnityEngine.Rendering.Universal.CameraOverrideOption.Off;
            var m = Actif(R + "Materiaux/Lunette.mat", () => new Material(Shader.Find("EVA/Lunette"))); m.shader = Shader.Find("EVA/Lunette"); m.renderQueue = 4060; EditorUtility.SetDirty(m);
            l.image = Rendu(Vide(nom + "_Image", p), Plat("Lunette_Image", 16f, 16f, new Rect(0, 0, 1, 1)), m); l.image.gameObject.layer = LongueVue.CoucheEcran; return l;
        }

        /// <summary>Plan roule, couche sur un meuble. Pris, il se deroule : le premier grand anneau d'Ilvane, dessine sur une nappe.</summary>
        static void Rouleau_(string nom, Transform p, Vector3 sol, float lacet)
        {
            const float H = .30f, L = .46f, R0 = .020f; var g = Vide(nom, p, sol + Vector3.up * (R0 + .003f), Quaternion.Euler(0, lacet, 0) * Quaternion.Euler(90f, 0, 0)); var mat = ConstruireScenes.Uni("Rouleau", Color.white, Color.white * .10f); mat.SetFloat("_Teinte", 1); mat.SetFloat("_TeinteEmission", 1);
            Color bois = new Color(.42f, .25f, .15f), papier = new Color(.80f, .71f, .55f), ruban = new Color(.46f, .26f, .74f); void Etage(Forme f, Color c, params (float, float)[] q) { int n = f.v.Count; f.Tour(10, 1f, q); for (int k = n; k < f.v.Count; k++) f.c[k] = c * f.c[k].r; }
            var a = new Forme(); Etage(a, bois, (0, -H / 2 - .030f), (.011f, -H / 2 - .028f), (.013f, -H / 2 - .016f), (.008f, -H / 2 - .006f), (.008f, H / 2 + .006f), (.013f, H / 2 + .016f), (.011f, H / 2 + .028f), (0, H / 2 + .030f)); Eclaire(Rendu(g, a.Finir("Rouleau_Main"), mat));
            // Rayon 1, mis a l'echelle par Rouleau : il maigrit quand le papier en sort.
            var b = new Forme(); Etage(b, papier, (0, -H / 2), (1f, -H / 2), (1f, -.018f)); Etage(b, ruban, (1.03f, -.018f), (1.03f, .018f)); Etage(b, papier, (1f, .018f), (1f, H / 2), (0, H / 2)); Etage(b, bois, (0, -H / 2 - .024f), (.5f, -H / 2 - .022f), (.5f, -H / 2)); Etage(b, bois, (.5f, H / 2), (.5f, H / 2 + .022f), (0, H / 2 + .024f));
            var ba = Vide("Baton", g.transform); Eclaire(Rendu(ba, b.Finir("Rouleau_Baton"), mat)); var fe = Rendu(Vide("Feuille", g.transform), Plat("Rouleau_Feuille", 1f, H - .006f, new Rect(0, 0, 1, 1)), Interface("Rouleau_Plan", Tex("Interface_Rouleau"), 3004, false, false));
            var i = Prise(g, new Bounds(Vector3.zero, new Vector3(R0 * 2, H + .05f, R0 * 2)), .25f, .25f, "D-05"); i.action = "Prendre et dérouler"; i.delaiReplique = 1.3f; i.decalagePoint = Quaternion.Inverse(g.transform.rotation) * (Vector3.up * .06f); i.sonChoc = Son("Page"); i.poignees = new[] { new Poignee { barre = true, serre = .80f, point = new Vector3(0, -.05f, 0), normale = Vector3.forward, pouce = Vector3.up } }; i.positionTenue = new Vector3(L / 2f, 0, 0);
            var r = g.AddComponent<Rouleau>(); r.objet = i; r.feuille = fe; r.baton = ba.transform; r.son = Son("Papier"); r.longueur = L; r.rayon = R0;
        }

        /// <summary>Image nette d'un astre, vue par les seules longues-vues. taille : diametre apparent, en degres.</summary>
        static void Lointain(string nom, Transform p, Vector3 oeil, Vector3 sens, float taille, string image)
        {
            const float D = 900f; float l = 2f * D * Mathf.Tan(taille * .5f * Mathf.Deg2Rad); var g = Vide(nom, p, oeil + sens.normalized * D, Quaternion.LookRotation(sens)); Rendu(g, Plat(nom, l, l, new Rect(0, 0, 1, 1)), Interface(nom, Tex(image), 2950, false, false)); g.layer = LongueVue.Couche;
        }

        // ------------------------------------------------------------ Pieces du decor
        static readonly Dictionary<string, Mesh> origines = new Dictionary<string, Mesh>();
        /// <summary>Maillage tel que sorti de Blender, meme si l'objet porte deja une copie allegee.</summary>
        static Mesh Origine(MeshFilter f)
        {
            string n = f.sharedMesh.name; if (!n.EndsWith("_Allege")) return f.sharedMesh; n = n.Substring(0, n.Length - 7); if (origines.TryGetValue(n, out var m) && m) return m;
            foreach (var g in AssetDatabase.FindAssets("t:Model", new[] { "Assets/EVA/Modeles" })) foreach (var x in AssetDatabase.LoadAllAssetsAtPath(AssetDatabase.GUIDToAssetPath(g)).OfType<Mesh>()) if (x.name == n) return origines[n] = x; Debug.LogError("Maillage d'origine introuvable : " + n); return f.sharedMesh;
        }

        /// <summary>
        /// Retire d'un objet les morceaux entiers choisis, par une copie du maillage : couleurs, coordonnees et lumieres precalculees restent justes.
        /// Rend les triangles retires sous forme d'un second maillage, pour en faire une piece mobile.
        /// </summary>
        static Mesh Detacher(string objet, System.Func<Bounds, bool> choisir, string piece)
        {
            var t = Trouver(objet); var f = t.GetComponent<MeshFilter>(); var o = Origine(f); var boites = Ilots(t, o, out _, out var lots, out var ilot); var pris = new HashSet<int>(boites.Where(x => choisir(x.Value)).Select(x => x.Key)); if (pris.Count == 0) { Debug.LogError("Rien a detacher : " + objet); return null; }
            Mesh Copie(string nom, bool garder)
            {
                string c = R + "Maillages/" + nom + ".asset"; var m = Object.Instantiate(o); m.name = nom; for (int s = 0; s < lots.Length; s++) { var x = lots[s]; var r = new List<int>(); for (int i = 0; i < x.Length; i += 3) if (pris.Contains(ilot[x[i]]) != garder) { r.Add(x[i]); r.Add(x[i + 1]); r.Add(x[i + 2]); } m.SetTriangles(r, s); }
                m.RecalculateBounds(); var deja = AssetDatabase.LoadAssetAtPath<Mesh>(c); if (!deja) { AssetDatabase.CreateAsset(m, c); return m; } EditorUtility.CopySerialized(m, deja); deja.name = nom; Object.DestroyImmediate(m); EditorUtility.SetDirty(deja); return deja;
            }
            f.sharedMesh = Copie(o.name + "_Allege", true); EditorUtility.SetDirty(f); return piece == null ? null : Copie(piece, false);
        }

        /// <summary>Morceaux d'un seul tenant d'un maillage, et leur boite dans le monde. ilot : le morceau de chaque sommet.</summary>
        static Dictionary<int, Bounds> Ilots(Transform t, Mesh o, out Vector3[] monde, out int[][] triangles, out int[] ilot)
        {
            var v = o.vertices; var w = v.Select(q => t.TransformPoint(q)).ToArray(); var pere = new int[v.Length]; var coins = new Dictionary<Vector3Int, int>();
            int Racine_(int x) { while (pere[x] != x) { pere[x] = pere[pere[x]]; x = pere[x]; } return x; }
            for (int i = 0; i < v.Length; i++) { var k = Vector3Int.RoundToInt(w[i] * 2000f); if (!coins.TryGetValue(k, out int q)) coins[k] = q = i; pere[i] = q; }
            var lots = Enumerable.Range(0, o.subMeshCount).Select(s => o.GetTriangles(s)).ToArray(); foreach (var x in lots) for (int i = 0; i < x.Length; i += 3) { pere[Racine_(x[i + 1])] = Racine_(x[i]); pere[Racine_(x[i + 2])] = Racine_(x[i]); }
            var boites = new Dictionary<int, Bounds>(); foreach (var x in lots) foreach (int i in x) { int q = Racine_(i); if (boites.TryGetValue(q, out var b)) { b.Encapsulate(w[i]); boites[q] = b; } else boites[q] = new Bounds(w[i], Vector3.zero); }
            monde = w; triangles = lots; ilot = Enumerable.Range(0, v.Length).Select(Racine_).ToArray(); return boites;
        }

        /// <summary>Morceaux choisis d'un maillage, seuls, avec leur propre pivot : ni sommet inutile, ni matiere vide.</summary>
        static Mesh Compacter(string nom, Transform t, Mesh o, Material[] mats, System.Func<int, bool> garder, Vector3 pivot, out Material[] restes)
        {
            var w = o.vertices.Select(q => t.TransformPoint(q)).ToArray(); var no = o.normals; var ta = o.tangents; var co = o.colors; var uv = o.uv; var ou = new Dictionary<int, int>(); var v = new List<int>(); var parts = new List<(List<int>, Material)>();
            for (int s = 0; s < o.subMeshCount; s++) { var r = new List<int>(); foreach (int i in o.GetTriangles(s)) if (garder(i)) { if (!ou.TryGetValue(i, out int q)) { ou[i] = q = v.Count; v.Add(i); } r.Add(q); } if (r.Count > 0) parts.Add((r, mats[s])); }
            var m = Actif(R + "Maillages/" + nom + ".asset", () => new Mesh { name = nom }); m.Clear(); m.indexFormat = v.Count > 65000 ? IndexFormat.UInt32 : IndexFormat.UInt16; m.SetVertices(v.Select(i => w[i] - pivot).ToList()); m.SetNormals(v.Select(i => t.TransformDirection(no[i])).ToList()); if (ta.Length > 0) m.SetTangents(v.Select(i => { var d = t.TransformDirection(ta[i]); return new Vector4(d.x, d.y, d.z, ta[i].w); }).ToList()); if (co.Length > 0) m.SetColors(v.Select(i => co[i]).ToList()); m.SetUVs(0, v.Select(i => uv[i]).ToList());
            m.subMeshCount = parts.Count; for (int s = 0; s < parts.Count; s++) m.SetTriangles(parts[s].Item1, s); m.RecalculateBounds(); EditorUtility.SetDirty(m); restes = parts.Select(x => x.Item2).ToArray(); return m;
        }

        /// <summary>Roue du vehicule de la lune : le pneu et ses crampons. Les garde-boue et les attaches restent au decor.</summary>
        static bool Pneu(Bounds b) => b.center.x < -4.9f && b.center.x > -7.6f && b.center.z > -1.6f && b.center.z < 2.6f && b.size.y > 1.05f && b.size.y < 1.13f && b.size.x < 1.1f;
        static bool Crampon(Bounds b) => b.size.y < .10f && b.size.x > .25f && b.size.x < .35f && b.size.z > .14f && b.size.z < .27f;

        /// <summary>Roues sorties du decor, chacune avec son pivot au centre et son axe, oriente pour rouler vers l'avant du vehicule.</summary>
        static (Transform roue, Vector3 axe)[] Roues(string objet, Transform parent, Vector3 avant)
        {
            var t = Trouver(objet); var o = Origine(t.GetComponent<MeshFilter>()); var mats = t.GetComponent<Renderer>().sharedMaterials; var boites = Ilots(t, o, out _, out _, out var ilot); var rep = new List<(Transform, Vector3)>();
            foreach (var pneu in boites.Where(x => Pneu(x.Value)))
            {
                var c = pneu.Value.center; var cr = boites.Where(x => Crampon(x.Value) && Vector3.Distance(x.Value.center, c) < .66f).ToArray(); var pris = new HashSet<int>(cr.Select(x => x.Key)) { pneu.Key }; var axe = Vector3.zero; var sens = Vector3.Cross(Vector3.up, avant);
                for (int i = 0; i < cr.Length; i++) for (int j = 0; j < i; j++) { var n = Vector3.Cross(cr[i].Value.center - c, cr[j].Value.center - c); axe += Vector3.Dot(n, sens) < 0f ? -n : n; } axe.Normalize();
                string nom = "Roue_" + (rep.Count + 1); var m = Compacter("S3_" + nom, t, o, mats, i => pris.Contains(ilot[i]), c, out var m2);
                var g = Vide(nom, parent, c); var re = Rendu(g, m, m2[0]); re.sharedMaterials = m2; Eclaire(re); rep.Add((g.transform, axe));
            }
            if (rep.Count != 3) Debug.LogError("Roues du vehicule : " + rep.Count + " au lieu de 3"); return rep.ToArray();
        }

        static bool Dedans(Bounds b, Vector3 bas, Vector3 haut) => b.min.x > bas.x && b.min.y > bas.y && b.min.z > bas.z && b.max.x < haut.x && b.max.y < haut.y && b.max.z < haut.z;
    }
}
