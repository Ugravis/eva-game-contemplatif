using System.Collections.Generic;
using System.IO;
using System.Linq;
using TMPro;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.TextCore.LowLevel;

namespace Eva.Outils
{
    /// <summary>
    /// Textes, interactions et sons. Le joueur porte l'affichage et le son ; chaque scene recoit une racine « _Narration »,
    /// a cote de « _Genere » et refaite avec elle. Refaire ces elements seuls ne touche pas aux lumieres precalculees.
    /// </summary>
    public static partial class ConstruireNarration
    {
        const string R = "Assets/EVA/", Racine = "_Narration", PrefabJoueur = R + "Prefabs/Joueur.prefab", Donnees = R + "Narration/Repliques.json", Police = R + "Narration/Police.asset", PoliceAstres = R + "Narration/Police_Astres.asset";
        const float EmSeul = .035f, EmPanneau = .0290f;      // hauteur de lettre, en metres, a 1,3 m du regard

        [MenuItem("EVA/Reconstruire textes, sons et interactions", false, 20)]
        public static void Tout()
        {
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            Joueur_();
            foreach (var (nom, pre) in new[] { (ConstruireScenes.FinRentrer, "S5_Retour"), (ConstruireScenes.FinRester, "S5_Aube"), (ConstruireScenes.S4, "S4"), (ConstruireScenes.S3, "S3"), (ConstruireScenes.S2, "S2"), (ConstruireScenes.S1, "S1") })
            {
                var s = EditorSceneManager.OpenScene(ConstruireScenes.Chemin(nom)); Scene(pre); EditorSceneManager.MarkSceneDirty(s); EditorSceneManager.SaveScene(s);
            }
            AssetDatabase.SaveAssets();
            Debug.Log("EVA : textes, sons et interactions reconstruits.");
        }

        /// <summary>Textes, interactions et sons de la scene ouverte.</summary>
        public static void Scene(string pre) { if (pre == "S1") Scene1(); else if (pre == "S2") Scene2(); else if (pre == "S3") Scene3(); else if (pre == "S4") Scene4(); else if (pre == "S5_Retour") Retour(); else if (pre == "S5_Aube") Aube(); }

        // ------------------------------------------------------------ Outils
        static AudioClip Son(string nom) { var c = AssetDatabase.LoadAssetAtPath<AudioClip>(R + "Sons/" + nom + ".wav"); if (!c) Debug.LogError("Son absent : " + nom); return c; }
        static AudioClip[] SonsDe(params string[] noms) => noms.Select(Son).ToArray();
        static Texture2D Tex(string nom) => AssetDatabase.LoadAssetAtPath<Texture2D>(R + "Textures/" + nom + ".png");

        static T Actif<T>(string chemin, System.Func<T> creer) where T : Object
        {
            var a = AssetDatabase.LoadAssetAtPath<T>(chemin); if (a) return a;
            Directory.CreateDirectory(Path.GetDirectoryName(chemin)); a = creer(); AssetDatabase.CreateAsset(a, chemin); return a;
        }

        static GameObject Vide(string nom, Transform parent, Vector3 pos = default, Quaternion? rot = null)
        {
            var g = new GameObject(nom); g.transform.SetParent(parent, false); g.transform.localPosition = pos; g.transform.localRotation = rot ?? Quaternion.identity; return g;
        }

        static MeshRenderer Rendu(GameObject g, Mesh m, Material mat)
        {
            g.AddComponent<MeshFilter>().sharedMesh = m; var r = g.AddComponent<MeshRenderer>(); r.sharedMaterial = mat;
            r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; r.motionVectorGenerationMode = MotionVectorGenerationMode.ForceNoMotion; return r;
        }

        static Material Interface(string nom, Texture2D image, int file, bool devant, bool additif)
        {
            var m = Actif(R + "Materiaux/" + nom + ".mat", () => new Material(Shader.Find("EVA/Interface")));
            m.shader = Shader.Find("EVA/Interface"); m.SetTexture("_Image", image); m.SetFloat("_ZTest", devant ? 8 : 4); m.SetFloat("_Melange", additif ? 1 : 10); m.renderQueue = file; EditorUtility.SetDirty(m); return m;
        }

        /// <summary>Rectangle vu depuis -z, avec sa part d'image ; verso facultatif.</summary>
        static Mesh Plat(string nom, float l, float h, Rect uv, Rect? verso = null)
        {
            var m = Actif(R + "Maillages/" + nom + ".asset", () => new Mesh { name = nom }); m.Clear();
            var v = new List<Vector3>(); var t = new List<Vector2>(); var n = new List<Vector3>(); var tri = new List<int>(); float x = l / 2, y = h / 2, e = verso != null ? .0006f : 0f;
            void Face(Rect u, int s)
            {
                int k = v.Count; v.AddRange(new[] { new Vector3(-x * s, -y, -e * s), new Vector3(x * s, -y, -e * s), new Vector3(-x * s, y, -e * s), new Vector3(x * s, y, -e * s) });
                t.AddRange(new[] { new Vector2(u.xMin, u.yMin), new Vector2(u.xMax, u.yMin), new Vector2(u.xMin, u.yMax), new Vector2(u.xMax, u.yMax) });
                for (int i = 0; i < 4; i++) n.Add(Vector3.back * s); tri.AddRange(new[] { k, k + 2, k + 1, k + 1, k + 2, k + 3 });
            }
            Face(uv, 1); if (verso != null) Face(verso.Value, -1);
            m.SetVertices(v); m.SetUVs(0, t); m.SetNormals(n); m.SetColors(Enumerable.Repeat(Color.white, v.Count).ToArray()); m.SetTriangles(tri, 0); m.RecalculateTangents(); m.RecalculateBounds(); EditorUtility.SetDirty(m); return m;
        }

        /// <summary>Ecran cintre vu depuis -z : arc de largeur l, de rayon r, ses cotes avancent vers le joueur. bx, by : part de l'image qui se fond dans le noir, sur chaque bord.</summary>
        static Mesh Cintre(string nom, float l, float h, float r, float bx, float by)
        {
            const int N = 48, K = 20; var m = Actif(R + "Maillages/" + nom + ".asset", () => new Mesh { name = nom }); m.Clear(); var v = new List<Vector3>(); var u = new List<Vector2>(); var c = new List<Color>(); var t = new List<int>(); float Doux(float x) { x = Mathf.Clamp01(x); return x * x * x * (x * (x * 6f - 15f) + 10f); }
            for (int y = 0; y <= K; y++) for (int x = 0; x <= N; x++)
            {
                float a = x / (float)N, b = y / (float)K, w = (a - .5f) * l / r; v.Add(new Vector3(Mathf.Sin(w) * r, (b - .5f) * h, (Mathf.Cos(w) - 1f) * r)); u.Add(new Vector2(a, b)); c.Add(new Color(1, 1, 1, Doux(Mathf.Min(a, 1f - a) / bx) * Doux(Mathf.Min(b, 1f - b) / by)));
                if (x < N && y < K) { int i = y * (N + 1) + x, j = i + N + 1; t.AddRange(new[] { i, j, i + 1, i + 1, j, j + 1 }); }
            }
            m.SetVertices(v); m.SetUVs(0, u); m.SetColors(c); m.SetNormals(v.Select(_ => Vector3.back).ToList()); m.SetTriangles(t, 0); m.RecalculateBounds(); EditorUtility.SetDirty(m); return m;
        }

        /// <summary>Demi-sphere vue depuis -z, avec l'image posee a plat dessus : une planete en relief, de diametre 1, pour un quart du relief reel d'une boule.</summary>
        static Mesh Globe(string nom)
        {
            const int N = 20, K = 5; var m = Actif(R + "Maillages/" + nom + ".asset", () => new Mesh { name = nom }); m.Clear(); var v = new List<Vector3> { new Vector3(0, 0, -.40f) }; var tri = new List<int>();
            for (int k = 1; k <= K; k++) for (int i = 0; i < N; i++) { float a = i * Mathf.PI * 2 / N, r = k == K ? .5f / Mathf.Cos(Mathf.PI / N) : .47f * Mathf.Sin(k * Mathf.PI * .5f / (K - .5f)), z = k == K ? 0f : -.40f * Mathf.Sqrt(Mathf.Max(0f, 1f - r * r / (.47f * .47f))); v.Add(new Vector3(Mathf.Cos(a) * r, Mathf.Sin(a) * r, z)); }
            for (int i = 0; i < N; i++) { int j = (i + 1) % N; tri.AddRange(new[] { 0, 1 + j, 1 + i }); for (int k = 0; k < K - 1; k++) { int a = 1 + k * N; tri.AddRange(new[] { a + i, a + j, a + N + i, a + j, a + N + j, a + N + i }); } }
            m.SetVertices(v); m.SetUVs(0, v.Select(q => new Vector2(q.x + .5f, q.y + .5f)).ToList()); m.SetNormals(v.Select(_ => Vector3.back).ToList()); m.SetColors(Enumerable.Repeat(Color.white, v.Count).ToArray()); m.SetTriangles(tri, 0); m.RecalculateBounds(); EditorUtility.SetDirty(m); return m;
        }

        // ------------------------------------------------------------ Police
        /// <summary>Police figee, avec seulement les lettres du francais et des repliques : rien a calculer sur le casque.</summary>
        static TMP_FontAsset CreerPolice(string chemin, string source)
        {
            if (!TMP_Settings.instance || !AssetDatabase.IsValidFolder("Assets/TextMesh Pro")) { Debug.LogError("Importer d'abord « TMP Essential Resources » (menu Window, TextMeshPro)."); return null; }
            string lettres = new string((File.ReadAllText(Donnees) + "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 .,;:!?…'’\"«»()-–—/%°©‹›ÀÂÄÇÉÈÊËÎÏÔÖÙÛÜŒÆàâäçéèêëîïôöùûüœæ\u00A0").Where(c => c >= ' ').Distinct().ToArray());
            var a = AssetDatabase.LoadAssetAtPath<TMP_FontAsset>(chemin);
            if (a && a.atlasPadding == Marge && a.HasCharacters(lettres, out List<char> _)) { Aspect(a); return a; }
            if (a) AssetDatabase.DeleteAsset(chemin);
            var ttf = AssetDatabase.LoadAssetAtPath<Font>(source);
            a = TMP_FontAsset.CreateFontAsset(ttf, 68, Marge, GlyphRenderMode.SDFAA, 1024, 1024, AtlasPopulationMode.Dynamic, false);
            if (!a.TryAddCharacters(lettres, out string manquent)) Debug.LogError("Lettres absentes de la police : " + manquent);
            a.name = Path.GetFileNameWithoutExtension(chemin); AssetDatabase.CreateAsset(a, chemin);
            a.atlasTexture.name = "Police Atlas"; AssetDatabase.AddObjectToAsset(a.atlasTexture, a); a.material.name = "Police Materiau"; AssetDatabase.AddObjectToAsset(a.material, a);
            a.atlasPopulationMode = AtlasPopulationMode.Static;
            Aspect(a); AssetDatabase.SaveAssets(); return a;
        }

        const int Marge = 14;      // place pour le contour, autour de chaque lettre

        static void Aspect(TMP_FontAsset a)
        {
            // Toujours par-dessus le decor, avec un contour sombre et doux : le texte du joueur n'a pas de cadre.
            var m = a.material; m.shader = Shader.Find("TextMeshPro/Mobile/Distance Field Overlay"); m.renderQueue = 4102;
            m.SetFloat("_Stencil", 1f); m.SetFloat("_StencilComp", 6f);      // passe derriere le livre tenu en main
            m.EnableKeyword("UNDERLAY_ON"); m.SetColor("_UnderlayColor", new Color(.02f, .01f, .05f, 1f)); m.SetFloat("_UnderlayOffsetX", 0); m.SetFloat("_UnderlayOffsetY", 0); m.SetFloat("_UnderlayDilate", .65f); m.SetFloat("_UnderlaySoftness", .28f); m.SetFloat("_Sharpness", .25f);
            if (a.name == "Police_Astres") m.SetFloat("_FaceDilate", .04f);      // Forum a des traits fins : un peu de graisse pour le casque
            EditorUtility.SetDirty(a); EditorUtility.SetDirty(m);
        }

        static TextMeshPro Texte(string nom, Transform p, Vector3 pos, Vector2 taille, float em, TextAlignmentOptions cote, TMP_FontAsset police)
        {
            var g = Vide(nom, p, pos); var t = g.AddComponent<TextMeshPro>(); t.font = police; t.fontSize = em * 10f; t.rectTransform.sizeDelta = taille; t.alignment = cote;
            t.textWrappingMode = TextWrappingModes.NoWrap; t.overflowMode = TextOverflowModes.Overflow; t.richText = false; t.text = ""; t.lineSpacing = 8f; t.isTextObjectScaleStatic = false; t.extraPadding = true;
            var r = g.GetComponent<MeshRenderer>(); r.shadowCastingMode = ShadowCastingMode.Off; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; return t;
        }

        /// <summary>Interface qui s'efface devant le livre tenu en main.</summary>
        static Material Derriere(Material m) { m.SetFloat("_Pochoir", 6f); EditorUtility.SetDirty(m); return m; }

        static Material Bulle_(string nom, int file) { var m = Actif(R + "Materiaux/" + nom + ".mat", () => new Material(Shader.Find("EVA/Bulle"))); m.shader = Shader.Find("EVA/Bulle"); m.SetTexture("_Image", Tex("Interface_Gestes")); m.renderQueue = file; EditorUtility.SetDirty(m); return m; }

        // ------------------------------------------------------------ Joueur
        /// <summary>Ajoute au prefab Joueur l'affichage des textes, les points et le son. Les autres reglages du prefab sont gardes.</summary>
        public static void Joueur_()
        {
            if (!CreerPolice(Police, "Assets/TextMesh Pro/Fonts/LiberationSans.ttf")) return;      // livres et decor
            var police = CreerPolice(PoliceAstres, R + "Narration/Forum-Regular.ttf"); if (!police) return;      // interface
            var p = PrefabUtility.LoadPrefabContents(PrefabJoueur); var t = p.transform;
            foreach (var n in new[] { "Textes", "Points_Interaction", "Sons", "Menu" }) { var v = t.Find(n); if (v) Object.DestroyImmediate(v.gameObject); }
            foreach (var c in new MonoBehaviour[] { p.GetComponent<Textes>(), p.GetComponent<Interactions>(), p.GetComponent<Operateur>() }) if (c) Object.DestroyImmediate(c);

            p.AddComponent<Operateur>(); ConstruireScenes.MatFondu();      // le materiau existant recoit les paupieres
            var mains = ConstruireScenes.MatMains(); foreach (var h in p.GetComponentsInChildren<Main>(true)) h.rendu.sharedMaterial = mains;

            p.GetComponent<ReglagesCasque>().fovee = .34f;

            // Textes
            var x = p.AddComponent<Textes>(); var ra = Vide("Textes", t).transform; x.racine = ra;
            x.fichier = AssetDatabase.LoadAssetAtPath<TextAsset>(Donnees); x.sonPanneau = Son("Panneau");
            x.voix = new[]
            {
                new Textes.Voix { nom = "joueur", couleur = new Color(1f, .99f, .96f), son = Son("Ecriture_Joueur"), volume = .35f },
                new Textes.Voix { nom = "radio", couleur = new Color(.62f, .90f, .76f), son = null, volume = 0f },
                new Textes.Voix { nom = "ordinateur", couleur = new Color(1f, .60f, .20f), son = Son("Ecriture_Ordinateur"), volume = .28f },
                new Textes.Voix { nom = "naem", couleur = new Color(.97f, .94f, 1f), son = Son("Ecriture_Figure"), volume = .28f, portrait = Tex("Portrait_Naem"), titre = "Naëm, l'Écoutante" },
                new Textes.Voix { nom = "ilvane", couleur = new Color(.97f, .94f, 1f), son = Son("Ecriture_Figure"), volume = .28f, portrait = Tex("Portrait_Ilvane"), titre = "Ilvane, l'Ingénieure" },
                new Textes.Voix { nom = "teour", couleur = new Color(.97f, .94f, 1f), son = Son("Ecriture_Figure"), volume = .28f, portrait = Tex("Portrait_Teour"), titre = "Téour, le Veilleur" },
                new Textes.Voix { nom = "ame", couleur = new Color(.97f, .94f, 1f), son = Son("Ecriture_Figure"), volume = .28f, portrait = Tex("Portrait_Ame"), titre = "Une âme" },
            };
            x.seul = Texte("Texte_Seul", ra, Vector3.zero, new Vector2(.9f, .14f), EmSeul, TextAlignmentOptions.Center, police);
            var su_ = Vide("Surlignage", ra); var ms_ = Derriere(Interface("Interface_Surlignage", null, 4099, true, false)); ms_.SetColor("_Couleur", new Color(.015f, .008f, .03f, .62f)); Rendu(su_, null, ms_); x.surlignage = su_.GetComponent<MeshFilter>();
            // Dialogue : plaque a bords nets, portrait dans son disque. Une unite de dessin de Interface_Dialogue vaut D metres.
            const float D = .0010952f; var pa = Vide("Panneau", ra, new Vector3(56 * D, 0, 0)).transform; x.panneau = pa;      // decale : c'est le texte, et non la plaque, qui est presque au milieu de la vue
            x.cadre = Rendu(Vide("Cadre", pa), Plat("Panneau", 680 * D, 276 * D, new Rect(0, 0, 1, 1)), Derriere(Interface("Interface_Panneau", Tex("Interface_Dialogue"), 4100, true, false))); var plaque = x.cadre.GetComponent<MeshFilter>().sharedMesh;
            // Etoiles derriere la plaque, orbite devant : deux plans separes, pour la profondeur.
            x.etoiles = Rendu(Vide("Etoiles", pa, Vector3.forward * .10f), plaque, Derriere(Interface("Dialogue_Etoiles", Tex("Interface_Dialogue_Etoiles"), 4101, true, false))).transform; x.etoiles.localScale = Vector3.one * (1f + .10f / 1.3f); x.orbite = Rendu(Vide("Orbite", pa, Vector3.back * .02f), plaque, Derriere(Interface("Dialogue_Orbite", Tex("Interface_Dialogue_Orbite"), 4101, true, false))).transform;
            var mp_ = Derriere(Interface("Interface_Portrait", Tex("Portrait_Naem"), 4101, true, false)); mp_.EnableKeyword("_DISQUE"); mp_.SetFloat("_Decoupe", 1f); mp_.SetVector("_Disque", new Vector4(.451f, .504f, .4918f, 0f));
            x.portrait = Rendu(Vide("Portrait", pa, new Vector3(205, 2, -12) * D), Plat("Portrait", 244 * D, 244 * D, new Rect(0, 0, 1, 1)), mp_);
            const float gauche = -296 * D, large = 356 * D;
            x.nom = Texte("Nom", pa, new Vector3(gauche + large / 2, 52 * D, 0), new Vector2(large, .04f), .029f, TextAlignmentOptions.Left, police); x.nom.color = new Color(.91f, .78f, .59f);
            x.figure = Texte("Texte_Figure", pa, new Vector3(gauche + large / 2, -32 * D, 0), new Vector2(large, .12f), EmPanneau, TextAlignmentOptions.Left, police);
            var si = Vide("Signes", x.figure.transform); Rendu(si, null, Derriere(Interface("Interface_Signes", Tex("Interface_Signes"), 4103, true, false))); x.signes = si.GetComponent<MeshFilter>();
            pa.gameObject.SetActive(false);

            x.invite = Texte("Invite", ra, new Vector3(0, .125f, 0), new Vector2(.9f, .05f), .032f, TextAlignmentOptions.Center, police); x.invite.color = new Color(.96f, .92f, 1f);
            x.inviteFond = Rendu(Vide("Invite_Fond", ra, new Vector3(0, .125f, 0)), Plat("Bulle", 1f, 1f, new Rect(0, 0, 1, 1)), Bulle_("Invite", 4101)); x.inviteFond.enabled = false;

            // Panneau d'annonce, sur le noir, et menu. Sur une plaque, le texte n'a pas de contour.
            var tete = p.GetComponent<Joueur>().tete; var vb = tete.Find("Bandeau"); if (vb) Object.DestroyImmediate(vb.gameObject);
            var bn = Vide("Bandeau", tete).AddComponent<Bandeau>(); bn.coups = Son("Trois_Coups"); const float Lb = 1.16f; Material Lettres(string nom, int file, bool devant = true) { var q = Actif(R + "Materiaux/" + nom + ".mat", () => new Material(police.material)); q.CopyPropertiesFromMaterial(police.material); q.shader = police.material.shader; q.DisableKeyword("UNDERLAY_ON"); q.SetFloat("_StencilComp", devant ? 8f : 6f); q.renderQueue = file; EditorUtility.SetDirty(q); return q; }
            const float V = Bandeau.U, W = Menu.U; var carre = Plat("Menu_Astre", 1f, 1f, new Rect(0, 0, 1, 1)); var globe = Globe("Menu_Globe"); var clair = new Color(.99f, .95f, 1f); var lilas = new Color(.84f, .78f, .95f); var dore = new Color(.91f, .78f, .59f);
            Material Astre(string nom, int file, int x_, int y_) { var q = Interface(nom, Tex("Interface_Astres"), file, true, false); q.SetTextureScale("_Image", Vector2.one * .5f); q.SetTextureOffset("_Image", new Vector2(x_ * .5f, (1 - y_) * .5f)); return q; }
            bn.bande = Rendu(Vide("Bande", bn.transform), Plat("Bandeau", 1200 * V, 750 * V, new Rect(0, 0, 1, 1)), Interface("Interface_Bandeau", Tex("Interface_Ciel_Annonce"), 4104, true, false)); bn.etoiles = Rendu(Vide("Etoiles", bn.transform), bn.bande.GetComponent<MeshFilter>().sharedMesh, Interface("Annonce_Etoiles", Tex("Interface_Etoiles"), 4104, true, false)); bn.orbites = Rendu(Vide("Orbites", bn.transform), bn.bande.GetComponent<MeshFilter>().sharedMesh, Interface("Annonce_Orbites", Tex("Interface_Orbites_Annonce"), 4105, true, false)); bn.etoiles.sortingOrder = 1;
            foreach (var (q, zq) in new[] { (bn.bande, Bandeau.ZFond), (bn.etoiles, Bandeau.ZEtoiles), (bn.orbites, Bandeau.ZOrbites) }) { q.transform.localPosition = Vector3.forward * zq; q.transform.localScale = Vector3.one * Menu.Compenser(zq, bn.distance, 1f); }
            bn.halo = Rendu(Vide("Halo", bn.transform), carre, Astre("Annonce_Halo", 4106, 0, 1)); bn.halo.transform.localScale = Vector3.one * (56 / .6f * V); bn.astre = Rendu(Vide("Astre", bn.transform), globe, Astre("Annonce_Astre", 4107, 1, 0)); bn.astre.transform.localScale = Vector3.one * (56 / .94f * V);
            var lb = Lettres("Texte_Bandeau", 4108); TextMeshPro Ligne_(string nom, float y, float em, Color c) { var q = Texte(nom, bn.transform, new Vector3(0, y * V, 0), new Vector2(1f, .12f), em * V, TextAlignmentOptions.Center, police); q.color = c; q.fontSharedMaterial = lb; return q; }
            bn.numero = Ligne_("Numero", 168, 36, dore); bn.texte = Ligne_("Titre", 84, 92, clair); bn.zone = Ligne_("Zone", -8, 40, clair);
            x.nom.fontSharedMaterial = x.figure.fontSharedMaterial = Lettres("Texte_Dialogue", 4102, false); x.invite.fontSharedMaterial = x.nom.fontSharedMaterial;
            Bandeau.Titre N(string s, string q, params string[] zones) => new Bandeau.Titre { scene = s, texte = q, zones = zones };
            bn.titres = new[] { N(ConstruireScenes.S1, "Scène 1/4 : Le temple ancien", "le parvis", "la nef"), N(ConstruireScenes.S2, "Scène 2/4 : La cité", "le balcon", "la place"), N(ConstruireScenes.S3, "Scène 3/4 : La lune", "l'esplanade", "la salle des commandes"), N(ConstruireScenes.S4, "Scène 4/4 : Le temple des airs", "le promontoire", "le temple"), N(ConstruireScenes.FinRentrer, "Épilogue : rentrer"), N(ConstruireScenes.FinRester, "Épilogue : rester") };
            var me = Vide("Menu", t).AddComponent<Menu>(); var mp = Vide("Panneau_Menu", me.transform).transform; me.panneau = mp; var lettres = Lettres("Texte_Menu", 4115); me.ciels = new[] { Tex("Interface_Ciel_Menu"), Tex("Interface_Ciel_Scenes"), Tex("Interface_Ciel_Message") }; me.traits = new[] { Tex("Interface_Orbites_Menu"), Tex("Interface_Orbites_Scenes"), Tex("Interface_Orbites_Message") }; me.astres = Tex("Interface_Astres"); me.mondes = Tex("Interface_Mondes");
            me.fond = Rendu(Vide("Fond", mp), Plat("Menu_Fond", 1200 * W, 750 * W, new Rect(0, 0, 1, 1)), Interface("Interface_Menu", me.ciels[0], 4109, true, false)); var plan = me.fond.GetComponent<MeshFilter>().sharedMesh; me.etoiles = Rendu(Vide("Etoiles", mp), plan, Interface("Menu_Etoiles", Tex("Interface_Etoiles"), 4110, true, false)); me.orbites = Rendu(Vide("Orbites", mp), plan, Interface("Menu_Orbites", me.traits[0], 4110, true, false)); me.orbites.sortingOrder = 1;
            foreach (var (q, zq) in new[] { (me.fond, Menu.ZFond), (me.etoiles, Menu.ZEtoiles), (me.orbites, Menu.ZOrbites) }) { q.transform.localPosition = Vector3.forward * zq; q.transform.localScale = Vector3.one * Menu.Compenser(zq, Menu.Distance, Menu.Echelle); }
            me.halo = Rendu(Vide("Halo", mp), carre, Interface("Menu_Halo", me.astres, 4111, true, false)); me.anneau = Rendu(Vide("Anneau", mp), carre, Interface("Menu_Anneau", me.astres, 4113, true, false)); var ma = Interface("Menu_Ligne", me.astres, 4112, true, false);
            TextMeshPro Mot(string nom, float em, Color c) { var q = Texte(nom, mp, Vector3.zero, new Vector2(.5f, .06f), em, TextAlignmentOptions.Center, police); q.fontSharedMaterial = lettres; q.color = c; return q; }
            me.titre = Mot("Titre", .037f, clair); me.note = Mot("Note", .0175f, lilas); me.message = Mot("Message", .0202f, clair);
            me.musiqueFin = Son("Musique_Fin"); me.musiqueTitre = Son("Musique_Titre"); me.lignes = new Menu.Ligne[8]; for (int k = 0; k < me.lignes.Length; k++) { var q = Vide("Ligne_" + (k + 1), mp).transform; var e = Texte("Texte", q, Vector3.zero, new Vector2(.26f, .05f), .0245f, TextAlignmentOptions.Left, police); e.fontSharedMaterial = lettres; me.lignes[k] = new Menu.Ligne { racine = q, astre = Rendu(Vide("Astre", q), globe, ma), texte = e }; }
            me.curseur = Rendu(Vide("Curseur", mp), Plat("Menu_Curseur", .018f, .018f, new Rect(0, 0, 1, 1)), Interface("Menu_Curseur", Tex("Interface_Nuage"), 4121, true, false)); var ry = Vide("Rayon", me.transform).AddComponent<LineRenderer>(); me.rayon = ry; ry.useWorldSpace = true; ry.positionCount = 2; ry.startWidth = .0035f; ry.endWidth = .0022f; ry.numCapVertices = 2; ry.sharedMaterial = Interface("Menu_Rayon", null, 4119, true, false); ry.startColor = new Color(.80f, .70f, 1f, 0f); ry.endColor = new Color(.86f, .78f, 1f, .9f); ry.shadowCastingMode = ShadowCastingMode.Off; ry.lightProbeUsage = LightProbeUsage.Off; ry.reflectionProbeUsage = ReflectionProbeUsage.Off; ry.enabled = false;
            mp.localScale = Vector3.one * Menu.Echelle; me.sonSurvol = Son("Cran"); me.sonChoix = Son("Declic"); me.sonOuvrir = Son("Panneau");
            me.scenes = new[] { N(ConstruireScenes.S1, "1. Le temple ancien"), N(ConstruireScenes.S2, "2. La cité"), N(ConstruireScenes.S3, "3. La lune"), N(ConstruireScenes.S4, "4. Le temple des airs") }; mp.gameObject.SetActive(false);

            // Points d'interaction
            var i = p.AddComponent<Interactions>(); var pt = Vide("Points_Interaction", t);
            Rendu(pt, null, Actif(R + "Materiaux/Point_Interaction.mat", () => new Material(Shader.Find("EVA/Point")))); i.points = pt.GetComponent<MeshFilter>();
            var bu = Vide("Bulle", pt.transform).AddComponent<Bulle>(); i.bulle = bu; bu.fond = Rendu(Vide("Fond", bu.transform), Plat("Bulle", 1f, 1f, new Rect(0, 0, 1, 1)), Bulle_("Bulle", 4090));
            bu.texte = Texte("Action", bu.transform, Vector3.zero, new Vector2(.6f, .05f), .0265f, TextAlignmentOptions.Center, police); bu.texte.color = new Color(1f, .99f, .96f);
            var mb = Actif(R + "Materiaux/Texte_Bulle.mat", () => new Material(police.material)); mb.CopyPropertiesFromMaterial(police.material); mb.shader = police.material.shader; mb.DisableKeyword("UNDERLAY_ON"); mb.SetFloat("_StencilComp", 6f); mb.renderQueue = 4091; EditorUtility.SetDirty(mb); bu.texte.fontSharedMaterial = mb;
            i.sonSaisir = Son("Saisir"); i.sonLacher = Son("Lacher"); i.sonCran = Son("Cran"); i.sonCale = Son("Cale");

            // Son
            var so = Vide("Sons", t); var s = so.AddComponent<Sons>();
            var z = Vide("Reverberation", so.transform).AddComponent<AudioReverbZone>(); z.minDistance = 50f; z.maxDistance = 60f; z.reverbPreset = AudioReverbPreset.Off; s.salle = z;
            PrefabUtility.SaveAsPrefabAsset(p, PrefabJoueur); PrefabUtility.UnloadPrefabContents(p);
        }

        // ------------------------------------------------------------ Scene 1
        static Transform Trouver(string nom) => Resources.FindObjectsOfTypeAll<Transform>().FirstOrDefault(t => t.name == nom && t.gameObject.scene == EditorSceneManager.GetActiveScene());

        static Interactif Objet(string nom, Transform p, Vector3 pos, Quaternion rot, Geste g, Vector3 taille, Vector3 point)
        {
            var i = Vide(nom, p, pos, rot).AddComponent<Interactif>(); i.geste = g; i.taille = taille; i.decalagePoint = point; return i;
        }

        static Ambiance.Source Boucle(string nom, Transform place, string son, float volume, float portee) => new Ambiance.Source { nom = nom, place = place, sons = SonsDe(son), volume = volume, portee = portee };
        static Ambiance.Source Rare(string nom, Transform place, float volume, float portee, float min, float max, float dispersion, params string[] sons) =>
            new Ambiance.Source { nom = nom, place = place, sons = SonsDe(sons), volume = volume, portee = portee, boucle = false, attente = new Vector2(min, max), dispersion = dispersion };

        /// <summary>Scene 1 ouverte. Les positions viennent de temple-terre_v8.blend (x, z, y de Blender).</summary>
        public static void Scene1()
        {
            var ancien = Trouver(Racine); if (ancien) Object.DestroyImmediate(ancien.gameObject);
            var eva = Object.FindFirstObjectByType<SceneEva>(FindObjectsInactive.Include); var racine = new GameObject(Racine).transform;
            Transform z1 = Vide("Zone_1", racine).transform, z2 = Vide("Zone_2", racine).transform;
            for (int k = 0; k < 2; k++) eva.zones[k].objets = eva.zones[k].objets.Where(o => o).Append(k == 0 ? z1.gameObject : z2.gameObject).ToArray();
            var capsule = Object.FindFirstObjectByType<Capsule>(FindObjectsInactive.Include);

            // Obstacles pour les objets laches ; le joueur n'en depend pas.
            foreach (var (nom, zone) in new[] { ("S1_Capsule_Fusion", z1), ("S1_Decor_Parvis_Fusion", z1), ("S1_Terrain_Fusion", z1), ("S1_Decor_Interieur_Fusion", z2), ("S1_Salle_Fusion", z2) })
            {
                var o = Trouver(nom); var c = Vide("Obstacle_" + nom, zone, o.position, o.rotation).AddComponent<MeshCollider>(); c.sharedMesh = o.GetComponent<MeshFilter>().sharedMesh;
            }
            Physics.SyncTransforms();      // les pieces a presser se posent sur ces surfaces
            if (!capsule.porte.GetComponent<Collider>()) capsule.porte.gameObject.AddComponent<BoxCollider>();

            // Capsule : bouton, ecrans, photo, fiche
            var bn = -capsule.enfoncement.normalized; var bm = capsule.bouton.GetComponent<MeshFilter>().sharedMesh.vertices.Select(q => capsule.bouton.TransformPoint(q)).ToArray(); var milieu = bm.Aggregate(Vector3.zero, (a, q) => a + q) / bm.Length;
            var bouton = Objet("Bouton_Ejection", z1, milieu + bn * bm.Max(q => Vector3.Dot(q - milieu, bn)), Base(bn), Geste.Toucher, new Vector3(.13f, .03f, .13f), new Vector3(-.10f, .03f, .06f)); bouton.action = "Appuyer de la main";
            bouton.capuchon = capsule.bouton; bouton.course = .022f; bouton.paume = true; bouton.sonAppui = Son("Declic"); bouton.trace = 0f;
            // Centre, normale et haut des quatre ecrans : gauche avant et arriere, droite arriere et avant.
            // Chacun se commande par un vrai bouton, juste dessous.
            var ecrans = new List<Interactif>(); var cadres = new List<Transform>();
            foreach (var (nom, titre, son, replique, delai, duree) in new[] { ("Erreur_07", "ANNÉE", "Annee", "C-02", 1.5f, 1.8f), ("Coque", "COQUE", "Relais", "C-05", .6f, 1.5f), ("Signal_Perdu", "APPEL", "Appel", "C-01", 6.4f, 6.2f), ("Atterrissage", "SOL", "Relais", "C-08", 1.6f, 2.5f) })
            {
                int k = ecrans.Count; float s = k < 2 ? 1f : -1f; var c = k == 0 ? new Vector3(-1.6198f, 1.24f, -6.6892f) : k == 1 ? new Vector3(-1.4306f, 1.24f, -7.3006f) : k == 2 ? new Vector3(1.4306f, 1.24f, -7.3006f) : new Vector3(1.6198f, 1.24f, -6.6892f);
                var n = new Vector3(.9485f * s, -.1197f, .2934f); cadres.Add(Vide("Ecran_" + nom, z1, c, Quaternion.LookRotation(-n, Vector3.up)).transform);
                float cote = k < 2 ? -1 : 1, x = k == 0 || k == 2 ? .32f : -.32f; Surface(Console(cote, x, -.36f, .985f), Console(cote, x, .2f, .985f), out var pb, out var nb);
                var e = Bouton("Bouton_" + nom, z1, pb, nb, .029f, .010f, ConstruireScenes.Uni("Bouton_Ecran", new Color(.45f, .10f, .05f), Color.white), new Color(.55f, .10f, .03f), new Color(2.4f, .75f, .25f), titre);
                e.sonAppui = Son("Declic"); e.son = Son(son); e.replique = replique; e.delaiReplique = delai; e.dureeEclat = duree; e.trace = 0f; ecrans.Add(e);
            }
            // Pupitre de gauche : un bouton rond et un cadran par bloc de voyants. Chacun fait bouger son aiguille, et l'ordinateur la lit.
            var pi = Vide("Pupitre", z1).AddComponent<Pupitre>(); pi.aiguilles = new Transform[3]; pi.sol = ecrans[3]; pi.porte = new Vector3(0, 1.2f, -4.6f); pi.sonVapeur = Son("Vapeur"); pi.sonCoque = Son("Coque_Gemit"); var reglages = new List<Interactif>();
            Surface(Console(-1, .16f, -.3f, 1.95f), Console(-1, .16f, 1.6f, 1.95f), out var pv, out var nv); pi.vapeur = Bouffee("Vapeur", z1, pv + nv * .04f, Quaternion.LookRotation(nv), 40, 1.3f, .06f, .42f, 1.5f, 12f, -.02f, new Color(.62f, .62f, .64f, .26f));
            pi.poussiere = Bouffee("Poussiere_Capsule", z1, new Vector3(0, 2.55f, -6.2f), Quaternion.LookRotation(Vector3.down), 40, 1.9f, .025f, .07f, .1f, 0f, .16f, new Color(.42f, .35f, .28f, .5f)); var sh = pi.poussiere.shape; sh.shapeType = ParticleSystemShapeType.Box; sh.scale = new Vector3(1.9f, 1.9f, .05f);
            foreach (var (nom, titre, x, replique, delai, teinte) in new[] { ("Air", "AIR", -.42f, "C-09", 1.5f, new Color(.25f, 1.3f, .55f)), ("Cap", "CAP", -.24f, "C-10", 1.8f, new Color(1.6f, .85f, .15f)), ("Temps", "TEMPS", -.06f, "C-11", 1.5f, new Color(1.7f, .22f, .12f)) })
            {
                Surface(Console(-1, x, -.255f, 1.05f), Console(-1, x, -.255f, .7f), out var pb, out var nb);
                var e = Bouton("Bouton_" + nom, z1, pb, nb, .016f, .008f, ConstruireScenes.Uni("Bouton_Pupitre", new Color(.32f, .30f, .28f), Color.white), teinte * .18f, teinte * 1.6f, ""); e.sonAppui = Son("Declic"); e.son = Son("Pupitre_" + nom); e.volume = .6f; e.dureeEclat = 1.4f; e.trace = .25f; e.replique = replique; e.delaiReplique = delai; pi.aiguilles[reglages.Count] = Cadran(nom, e.transform, z1, x + .052f, reglages.Count == 0); reglages.Add(e);
            }
            pi.air = reglages[0]; pi.cap = reglages[1]; pi.temps = reglages[2];
            capsule.touches = ecrans.ToArray(); capsule.attente = 8.5f; capsule.dureeEjection = 1.6f; EditorUtility.SetDirty(capsule);

            var np = new Vector3(.857f, .3429f, .3847f).normalized; var posPhoto = new Vector3(-1.4837f, .9767f, -7.0055f) + np * .006f;
            var photo = Objet("Photo", z1, posPhoto, Quaternion.LookRotation(-np, new Vector3(-.3127f, .9394f, -.1407f)), Geste.Saisir, new Vector3(.09f, .09f, .01f), new Vector3(.065f, .03f, -.01f)); photo.action = "Prendre et retourner";
            photo.gameObject.AddComponent<MeshFilter>().sharedMesh = Plat("Photo", .088f, .088f, new Rect(0, 0, .5f, 1), new Rect(.5f, 0, .5f, 1));
            var rp = photo.gameObject.AddComponent<MeshRenderer>(); rp.sharedMaterial = MatPhoto(); rp.shadowCastingMode = ShadowCastingMode.Off; rp.reflectionProbeUsage = ReflectionProbeUsage.Off;
            photo.poignees = new[] { new Poignee { point = new Vector3(.048f, -.048f, .004f), normale = Vector3.back, pouce = new Vector3(1, 1, 0), miroir = true } }; photo.rendu = rp; photo.eteint = Color.black; photo.allume = Color.white * .32f; photo.trace = 0f; photo.dureeEclat = .6f; photo.replique = "C-03"; photo.delaiReplique = 1.2f; photo.sonChoc = Son("Choc"); photo.volume = .5f; photo.aVerso = true;
            photo.positionTenue = new Vector3(0, .075f, .02f); photo.rotationTenue = new Vector3(-10f, 0, 0);
            var bc = photo.gameObject.AddComponent<BoxCollider>(); bc.size = new Vector3(.088f, .088f, .008f); photo.forme = bc;
            var rb = photo.gameObject.AddComponent<Rigidbody>(); rb.mass = .05f; rb.linearDamping = 1.6f; rb.angularDamping = 1.2f; rb.isKinematic = true; rb.collisionDetectionMode = CollisionDetectionMode.ContinuousSpeculative;

            // Tout ce qui tient dans une main se saisit, chaque objet avec sa facon d'etre tenu.
            var fiche = Prise("Fiche", .3f, .4f, "C-04"); fiche.delaiReplique = 1.2f; fiche.positionTenue = new Vector3(0, .02f, .06f); fiche.rotationTenue = new Vector3(-70f, 35f, 0); fiche.poignees = new[] { Feuille(fiche, 1), Feuille(fiche, 2) };
            var tasse = Prise("Tasse", .25f, .2f, "C-13"); tasse.poignees = new[] { new Poignee { barre = true, serre = .95f, point = Console(-1, .200f, -.40f, .883f) - tasse.transform.position, normale = Console(-1, 0, 0, 0) - Console(-1, 1, 0, 0) } };
            Prise("Plante", .4f, .25f, "C-06").poignees = new[] { Cote(.036f, -.045f) }; var ex = Prise("Extincteur", 3f, 1f, "C-12"); ex.poignees = new[] { Cote(.072f, .06f) }; ex.actionTenue = "pulvériser"; ex.delaiReplique = .6f; if (ex.TryGetComponent<Extincteur>(out var vieux)) Object.DestroyImmediate(vieux);
            var xt = ex.gameObject.AddComponent<Extincteur>(); xt.objet = ex; xt.son = Son("Extincteur"); xt.jet = Bouffee("Jet_Extincteur", z1, ex.transform.position, Quaternion.identity, 40, .85f, .05f, .40f, 3.4f, 7f, .04f, new Color(.80f, .82f, .86f, .42f)); var fe = xt.jet.emission; fe.rateOverTime = 44f; var fm = xt.jet.main; fm.loop = true;
            Feu_(z1, xt); Torche(z1);
            // Les trois eclats de pierre du sable ne servaient a rien : retires de la scene.
            for (int k = 1; k < 4; k++) { var ps = Trouver("S1_Prise_Pierre_Sable_" + k); if (!ps) continue; foreach (var c in new Component[] { ps.GetComponent<Interactif>(), ps.GetComponent<Rigidbody>(), ps.GetComponent<Collider>() }) if (c) Object.DestroyImmediate(c); ps.gameObject.SetActive(false); }

            // Temple : les six fresques, racontees par Naem
            var matF = Interface("Fresque_Lueur", Tex("S1_Fresques"), 3010, false, true);
            for (int k = 0; k < 6; k++)
            {
                bool g = k < 3; int c = k % 3; var uv = new Rect(c / 3f, g ? .5f : 0f, 1 / 3f, .5f);
                var f = Objet("Fresque_" + (k + 1), z2, new Vector3(g ? -16.92f : 16.92f, 8.4f, 151.5f + 8.5f * c), Quaternion.LookRotation(g ? Vector3.left : Vector3.right), Geste.Regarder, new Vector3(5.5f, 8.4f, .1f), new Vector3(0, -4.6f, -.4f)); f.action = $"Regarder la fresque {k + 1}/6";
                f.rendu = Rendu(f.gameObject, Plat("Fresque_" + (k + 1), 5.5f, 8.4f, uv), matF); f.propriete = "_Couleur"; f.eteint = new Color(1, 1, 1, 0); f.allume = new Color(1f, .96f, 1f, .42f); f.trace = .25f; f.dureeEclat = 5f;
                f.replique = "F-" + (k + 1); f.redire = true; f.delaiReplique = .5f; f.son = Son("Fresque"); f.volume = .8f; f.distanceRegard = 26f; f.angleRegard = 11f;
            }

            // Sons des lieux
            var am = Vide("Ambiance", racine).AddComponent<Ambiance>(); var lieux = Vide("Sources", racine).transform; Transform P(string n, float x, float y, float z) => Vide(n, lieux, new Vector3(x, y, z)).transform;
            var foyer = z1.Find("Foyer"); Transform alarme = P("Alarme", 1.3f, 1.35f, -5.1f), dehors = P("Dehors", 0, 1.5f, 3f), tole = P("Tole", 0, 2.6f, -6.3f), caps = P("Capsule", 0, 1.4f, -6.2f), table = P("Parvis", 0, 1.5f, 2f), mineur = P("Teleporteur_Mineur", -2.5f, .4f, 5.8f);
            am.lieux = new[]
            {
                new Ambiance.Lieu { nom = "Silence" },
                new Ambiance.Lieu { nom = "Capsule", fond = Son("Ambiance_Capsule"), volumeFond = .55f, salle = AudioReverbPreset.Livingroom, sources = new[]
                {
                    Boucle("Alarme", alarme, "Alarme", .32f, 9f), Boucle("Foyer", foyer, "Feu", .55f, 4f), Boucle("Gresillement", P("Gresillement_Gauche", -1.5f, 1.24f, -7f), "Gresillement", .5f, 4f), Boucle("Gresillement", P("Gresillement_Droit", 1.5f, 1.24f, -7f), "Gresillement", .5f, 4f),
                    Boucle("Fuite", P("Fuite_Air", -.5f, .6f, -7.7f), "Fuite_Air", .22f, 5f), Rare("Etincelle", P("Cable", .7f, 2.1f, -7.2f), .35f, 6f, 5f, 12f, .1f, "Etincelle"),
                    Rare("Tole", tole, .4f, 9f, 8f, 15f, .8f, "Tole_1", "Tole_2", "Tole_3"), Rare("Motif", dehors, .10f, 25f, 25f, 45f, 0f, "Motif_Loin"),
                } },
                new Ambiance.Lieu { nom = "Porte", fond = Son("Ambiance_Parvis"), volumeFond = .15f, musiqueDesLArrivee = false, salle = AudioReverbPreset.Livingroom, sources = new[] { Boucle("Foyer", foyer, "Feu", .55f, 4f) } },
                new Ambiance.Lieu { nom = "Parvis", zone = 0, musique = Son("Musique_Parvis"), volumeMusique = .6f, musiqueDesLArrivee = false, fond = Son("Ambiance_Parvis"), volumeFond = .7f, salle = AudioReverbPreset.Cave, sources = new[]
                {
                    Boucle("Murmure", P("Urnes", 4.5f, .9f, 1.7f), "Murmure", .5f, 1.6f), Boucle("Teleporteur", mineur, "Teleporteur", .16f, 9f), Rare("Gouttes", P("Gouttes", 7f, 3f, 9f), .30f, 26f, 4f, 11f, 5f, "Goutte_1", "Goutte_2", "Goutte_3"), Rare("Pierres", table, .16f, 18f, 7f, 16f, 4f, "Pierre_1", "Pierre_2", "Pierre_3"),
                    Rare("Metal", caps, .30f, 9f, 3f, 9f, 1f, "Metal_Froid_1", "Metal_Froid_2"), Rare("Sable", P("Sable", -6f, 2f, 1f), .30f, 18f, 9f, 20f, 2f, "Sable"), Boucle("Foyer", foyer, "Feu", .45f, 3f),
                } },
                new Ambiance.Lieu { nom = "Nef", zone = 1, musique = Son("Musique_Nef"), volumeMusique = .65f, fond = Son("Ambiance_Nef"), volumeFond = .6f, salle = AudioReverbPreset.Hangar, sources = new[]
                {
                    Boucle("Murmure", P("Urnes_Nef", -3.6f, .9f, 156.2f), "Murmure", .5f, 1.6f), Boucle("Eau", P("Eau_Gauche", -4.8f, 0f, 150f), "Eau", .32f, 12f), Boucle("Eau", P("Eau_Droite", 4.8f, 0f, 152f), "Eau", .32f, 12f), Boucle("Feu", P("Feu_Gauche", -4f, 1.9f, 157.2f), "Feu", .28f, 11f), Boucle("Feu", P("Feu_Droit", 4f, 1.9f, 157.2f), "Feu", .28f, 11f), Boucle("Teleporteur", P("Teleporteur_Majeur", 2.4f, .5f, 154.9f), "Teleporteur", .16f, 9f),
                    Rare("Gouttes", P("Gouttes_Nef", 0f, 3f, 156f), .34f, 34f, 3f, 8f, 7f, "Goutte_1", "Goutte_2", "Goutte_3"), Rare("Barque", P("Barque", -4f, .3f, 150.3f), .40f, 14f, 10f, 22f, .3f, "Bois_1", "Bois_2"),
                } },
            };

            var re = Vide("Recit", racine).AddComponent<RecitScene1>(); re.ambiance = am; re.capsule = capsule; re.bouton = bouton; re.photo = photo; re.sonBouton = Son("Bouton"); re.sonEjection = Son("Ejection"); re.sonPorte = Son("Porte_Tombe"); re.ouverture = Son("Musique_Ouverture"); re.anneau = P("Grand_Anneau", 0f, 25f, 20f);
            Parvis(racine, z1, capsule); Temple(racine, z2);
            Ecrans(re, ecrans, cadres); Intro(eva, racine, z1, am, re, capsule, bouton);
        }

        /// <summary>Rend saisissable un objet detache par l'export (S1_Prise_...). Le composant est refait a chaque construction.</summary>
        static Interactif Prise(string nom, float masse, float choc, string replique)
        {
            var t = Trouver("S1_Prise_" + nom); if (!t) { Debug.LogError("Objet a saisir absent : " + nom); return new GameObject("Absent_" + nom).AddComponent<Interactif>(); }
            return Prise(t.gameObject, t.GetComponent<MeshFilter>().sharedMesh.bounds, masse, choc, replique);
        }

        static Interactif Prise(GameObject g, Bounds b, float masse, float choc, string replique)
        {
            foreach (var c in new Component[] { g.GetComponent<Lampe>(), g.GetComponent<Barque>(), g.GetComponent<Interactif>(), g.GetComponent<Rigidbody>() }.Concat(g.GetComponents<Collider>())) if (c) Object.DestroyImmediate(c);
            var i = g.AddComponent<Interactif>(); i.geste = Geste.Saisir; i.action = "Prendre en main"; i.taille = b.size; i.volume = choc; i.replique = replique; i.sonChoc = Son("Choc"); i.trace = 0f; i.dureeEclat = .6f; i.decalagePoint = b.center + Vector3.up * (b.extents.y + .045f); i.delaiReplique = 1f;
            // Forme reelle : les doigts s'y arretent, et la main la trouve au plus juste.
            if (g.TryGetComponent<MeshFilter>(out var mf)) { var x = g.AddComponent<MeshCollider>(); x.sharedMesh = mf.sharedMesh; x.convex = true; i.forme = x; } else { var x = g.AddComponent<SphereCollider>(); x.center = b.center; x.radius = b.extents.x; i.forme = x; }
            var r = g.AddComponent<Rigidbody>(); r.mass = masse; r.linearDamping = .15f; r.angularDamping = .5f; r.isKinematic = true; r.collisionDetectionMode = CollisionDetectionMode.ContinuousSpeculative; EditorUtility.SetDirty(g); return i;
        }

        /// <summary>Copie du maillage, visible des deux cotes.</summary>
        static void DeuxFaces(MeshFilter f, string nom)
        {
            var o = f.sharedMesh; if (o.name.EndsWith("_Deux_Faces")) return; int n = o.vertexCount; var m = Actif(R + "Maillages/" + nom + "_Deux_Faces.asset", () => new Mesh()); m.Clear(); m.name = nom + "_Deux_Faces";
            m.SetVertices(o.vertices.Concat(o.vertices).ToList()); m.SetNormals(o.normals.Concat(o.normals.Select(v => -v)).ToList()); m.SetTangents(o.tangents.Concat(o.tangents).ToList()); m.SetUVs(0, o.uv.Concat(o.uv).ToList()); if (o.colors.Length == n) m.SetColors(o.colors.Concat(o.colors).ToList());
            m.subMeshCount = o.subMeshCount; for (int s = 0; s < o.subMeshCount; s++) { var t = o.GetTriangles(s); m.SetTriangles(t.Concat(t.Reverse().Select(i => i + n)).ToArray(), s); } m.RecalculateBounds(); EditorUtility.SetDirty(m); f.sharedMesh = m; EditorUtility.SetDirty(f);
        }

        // ------------------------------------------------------------ Facons de tenir
        /// <summary>Ramene un objet du modele a la taille d'une main, sans le decoller de son support.</summary>
        static void Reduire(Interactif i, float e)
        {
            var t = i.transform; var b = i.GetComponent<MeshFilter>().sharedMesh.bounds; if (t.localScale.x > .99f) { t.position += Vector3.up * (b.min.y * (1f - e)); t.localScale = Vector3.one * e; }
            i.taille = b.size * e; i.decalagePoint = new Vector3(0, b.extents.y + .045f / e, 0);
        }

        /// <summary>Objet rond tenu par le cote, pouce vers le haut.</summary>
        static Poignee Cote(float r, float y) => new Poignee { point = new Vector3(r, y, 0), normale = Vector3.left, pouce = Vector3.up, autourY = true };

        /// <summary>Feuille tenue par son coin bas : pouce devant, doigts derriere. Le sens de lecture part du joueur vers le fond de la console.</summary>
        static Poignee Feuille(Interactif i, int cote)
        {
            var m = i.GetComponent<MeshFilter>().sharedMesh; var v = m.vertices; var t = m.triangles; Vector3 loin = Console(-1, 0, 1, 0) - Console(-1, 0, 0, 0); var mieux = new List<Vector3>(); float haut = -9f;
            for (int k = 0; k + 5 < t.Length; k += 3)      // la feuille : la face la plus haute tournee vers le ciel
            {
                var n = Vector3.Cross(v[t[k + 1]] - v[t[k]], v[t[k + 2]] - v[t[k]]).normalized; if (n.y < .7f) continue;
                var q = t.Select(a => v[a]).Where(p => Mathf.Abs(Vector3.Dot(p - v[t[k]], n)) < .0008f && Vector3.Distance(p, v[t[k]]) < .4f).Distinct().ToList(); float h = q.Average(p => p.y); if (q.Count >= 4 && h > haut) { haut = h; mieux = q; }
            }
            if (mieux.Count < 4) { Debug.LogError("Feuille introuvable : " + i.name); return Cote(.05f, 0); }
            var c = mieux.Aggregate(Vector3.zero, (a, p) => a + p) / mieux.Count; var f = Vector3.Cross(mieux[1] - mieux[0], mieux[2] - mieux[0]).normalized; if (f.y < 0) f = -f;
            var cotes = mieux.SelectMany(a => mieux.Select(b => b - a)).Where(e => e.magnitude > .05f).Select(e => e.normalized).OrderByDescending(e => Vector3.Dot(e, loin)).ToList(); var u = cotes[0]; var d = Vector3.Cross(f, u).normalized; if (cote == 2) d = -d;
            float du = mieux.Min(p => Vector3.Dot(p - c, u)), dd = mieux.Max(p => Vector3.Dot(p - c, d));
            return new Poignee { point = c + u * (du + .02f) + d * (dd + .012f) - f * .004f, normale = f, pouce = u + d, cote = cote };
        }

        // ------------------------------------------------------------ Pieces a presser
        /// <summary>Repere d'une console de la capsule : x le long, y vers le fond, z la hauteur. cote : -1 a gauche, 1 a droite.</summary>
        static Vector3 Console(float cote, float x, float y, float z) { float a = -cote * 1.87274f, c = Mathf.Cos(a), s = Mathf.Sin(a); return new Vector3(cote * 1.525f + x * c - y * s, z, -6.995f + x * s + y * c); }

        /// <summary>y selon la normale, z vers le haut de la surface.</summary>
        static Quaternion Base(Vector3 n) { var h = Vector3.ProjectOnPlane(Mathf.Abs(n.y) > .97f ? Vector3.forward : Vector3.up, n); return Quaternion.LookRotation(h, n); }

        /// <summary>Premier point du decor rencontre entre deux points.</summary>
        static bool Surface(Vector3 de, Vector3 vers, out Vector3 p, out Vector3 n)
        {
            bool ok = Physics.Raycast(de, vers - de, out var h, Vector3.Distance(de, vers), ~0, QueryTriggerInteraction.Ignore); p = ok ? h.point : vers; n = ok ? h.normal : (de - vers).normalized;
            if (!ok) Debug.LogError("Surface absente entre " + de + " et " + vers); return ok;
        }

        /// <summary>Bouton lumineux de la capsule : une bague fixe, un capuchon qui s'enfonce, un nom grave au-dessous : au-dessus, le rebord de l'ecran le cache.</summary>
        static Interactif Bouton(string nom, Transform p, Vector3 pos, Vector3 n, float r, float course, Material capot, Color eteint, Color allume, string titre)
        {
            float h = course + .007f; var i = Objet(nom, p, pos + n * h, Base(n), Geste.Toucher, new Vector3(r * 2, .03f, r * 2), new Vector3(r + .022f, 0, 0)); i.course = course; i.action = "Appuyer sur le bouton";
            var bague = new Forme(); bague.Tour(14, 1f, (r * 1.38f, -.004f), (r * 1.38f, .003f), (r * 1.22f, .006f), (r * 1.06f, .006f), (r * 1.04f, -.004f)); Eclaire(Rendu(Vide(nom + "_Bague", i.transform, new Vector3(0, -h, 0)), bague.Finir("Bague_" + Mathf.RoundToInt(r * 1000)), ConstruireScenes.Uni("Bouton_Bague", new Color(.10f, .10f, .11f))));
            var cap = new Forme(); cap.Tour(14, 1f, (r, -h - .003f), (r, -.004f), (r * .86f, 0), (0, .0012f)); var c = Vide(nom + "_Capuchon", i.transform); i.rendu = Eclaire(Rendu(c, cap.Finir("Capuchon_" + Mathf.RoundToInt(r * 1000)), capot)); i.capuchon = c.transform; i.eteint = eteint; i.allume = allume;
            if (titre != "") { var t = Texte(nom + "_Nom", i.transform, new Vector3(0, -h + .002f, -r * 1.38f - .014f), new Vector2(.14f, .03f), .021f, TextAlignmentOptions.Center, AssetDatabase.LoadAssetAtPath<TMP_FontAsset>(Police)); t.transform.localRotation = Quaternion.Euler(90f, 0, 0); t.fontSharedMaterial = AssetDatabase.LoadAssetAtPath<Material>(R + "Materiaux/Texte_Decor.mat"); t.color = new Color(.92f, .84f, .70f); t.text = titre; }
            return i;
        }

        /// <summary>Pierre a presser du peuple ancien : une main gravee qui luit. Le meme signe partout veut dire « pose ta main ici ».</summary>
        static Interactif Empreinte(string nom, Transform p, Vector3 pos, Vector3 n, float r, Color pierre)
        {
            const float C = .014f; float h = C + .006f; var i = Objet(nom, p, pos + n * h, Base(n), Geste.Toucher, new Vector3(r * 2, .04f, r * 2), new Vector3(r + .035f, 0, 0)); i.course = C; i.paume = true; i.action = "Appuyer sur la pierre"; i.sonAppui = Son("Pierre_Pressee"); int mm = Mathf.RoundToInt(r * 1000);
            var bague = new Forme(); bague.Tour(18, .75f, (r * 1.30f, -.05f), (r * 1.26f, .008f), (r * 1.08f, .010f), (r * 1.05f, -.02f)); Eclaire(Rendu(Vide("Parvis_" + nom + "_Bague", i.transform, new Vector3(0, -h, 0)), bague.Finir("Empreinte_Bague_" + mm), ConstruireScenes.Uni("Empreinte_Bague", pierre * .55f)));
            var d = new Forme(); d.Tour(18, 1f, (r, -h - .02f), (r, -.004f), (r * .95f, 0), (0, 0)); var c = Vide("Parvis_" + nom + "_Pierre", i.transform); Eclaire(Rendu(c, d.Finir("Empreinte_Pierre_" + mm), ConstruireScenes.Uni("Empreinte_Pierre", pierre))); i.capuchon = c.transform;
            var g = Vide("Parvis_" + nom + "_Main", c.transform, new Vector3(0, .0015f, 0), Quaternion.Euler(90f, 0, 0)); i.rendu = Rendu(g, Plat("Empreinte_Main_" + mm, r * 1.7f, r * 1.7f, new Rect(0, 0, 1, 1)), Interface("Empreinte_Main", Tex("Interface_Empreinte"), 2995, false, false)); i.propriete = "_Couleur"; i.eteint = new Color(.50f, .20f, 1.15f, .95f); i.allume = new Color(1.5f, .95f, 2.6f, 1f); i.trace = .1f; return i;
        }

        /// <summary>Lampe de poche, posee sur la console de droite. Tenue en main, elle eclaire du cote du pouce, la ou pointe la manette.</summary>
        static void Torche(Transform z1)
        {
            Surface(Console(1, .02f, -.43f, 1.2f), Console(1, .02f, -.43f, .7f), out var p, out var n); var axe = Vector3.ProjectOnPlane(Console(1, 1, 0, 0) - Console(1, 0, 0, 0), n).normalized;
            var f = new Forme(); f.Tour(12, 1f, (0, -.075f), (.013f, -.075f), (.0155f, -.070f), (.0155f, .030f), (.024f, .050f), (.025f, .078f), (.021f, .078f), (.019f, .070f)); var g = Vide("Prise_Torche", z1, p + n * .026f, Quaternion.FromToRotation(Vector3.up, axe)); Eclaire(Rendu(g, f.Finir("Torche"), ConstruireScenes.Uni("Torche", new Color(.62f, .20f, .05f))));
            var v = new Forme(); v.Tour(12, 1f, (.0195f, .071f), (0, .073f)); var r = Eclaire(Rendu(Vide("Torche_Verre", g.transform), v.Finir("Torche_Verre"), ConstruireScenes.Uni("Torche_Verre", new Color(.35f, .35f, .33f), Color.white)));
            var i = Prise(g, f.Finir("Torche").bounds, .25f, .35f, ""); i.son = Son("Declic"); i.poignees = new[] { new Poignee { barre = true, autourY = true, serre = .74f, point = new Vector3(0, -.02f, 0), normale = Vector3.forward } }; i.rotationTenue = new Vector3(90f, 0, 0);
            var l = g.AddComponent<Lampe>(); l.objet = i; l.place = new Vector3(0, .085f, 0); l.couleur = new Color(1f, .90f, .72f); l.force = 1.7f; l.attenuation = .28f; l.angle = 24f; l.resteAllumee = true; l.clic = Son("Declic"); i.actionTenue = "allumer, éteindre"; i.replique = "C-14"; l.verre = r; l.couleurVerre = new Color(2.2f, 2f, 1.6f);
        }

        /// <summary>Meme matiere, qui peut luire quand on la tient.</summary>
        static Material Chaude(Material m)
        {
            if (m.name.EndsWith("_Chaude")) return m; var n = Actif(R + "Materiaux/" + m.name + "_Chaude.mat", () => new Material(m)); n.CopyPropertiesFromMaterial(m); n.SetFloat("_Emet", 1); n.EnableKeyword("_EMISSION"); n.SetTexture("_EmissionMap", null); n.SetColor("_EmissionColor", Color.black); n.globalIlluminationFlags = MaterialGlobalIlluminationFlags.EmissiveIsBlack; EditorUtility.SetDirty(n); return n;
        }

        // ------------------------------------------------------------ Parvis
        /// <summary>Petit constructeur de maillages : boites, anneaux et cristaux, avec la couleur de sommet comme opacite des lueurs.</summary>
        class Forme
        {
            public readonly List<Vector3> v = new List<Vector3>(); public readonly List<Color> c = new List<Color>(); public readonly List<int> t = new List<int>();
            public void Face(Color k, params Vector3[] p) { int i = v.Count; v.AddRange(p); foreach (var _ in p) c.Add(k); for (int q = 2; q < p.Length; q++) t.AddRange(new[] { i, i + q - 1, i + q }); }
            public void Boite(Vector3 a, Vector3 d, float g = 1f, float haut = 1f)      // a : centre de la base ; haut : resserrement du sommet
            {
                Color k = new Color(g, g, g), s = k * .8f; s.a = 1; Vector3 P(int x, int y, int z) => a + new Vector3(x * d.x / 2 * (y > 0 ? haut : 1), y * d.y, z * d.z / 2 * (y > 0 ? haut : 1));
                Face(k, P(-1, 1, -1), P(-1, 1, 1), P(1, 1, 1), P(1, 1, -1)); Face(s, P(-1, 0, -1), P(-1, 1, -1), P(1, 1, -1), P(1, 0, -1)); Face(s, P(1, 0, 1), P(1, 1, 1), P(-1, 1, 1), P(-1, 0, 1)); Face(s, P(-1, 0, 1), P(-1, 1, 1), P(-1, 1, -1), P(-1, 0, -1)); Face(s, P(1, 0, -1), P(1, 1, -1), P(1, 1, 1), P(1, 0, 1));
            }
            public void Bande(Vector3 centre, float r, float l, int n, float g) { for (int i = 0; i < n; i++) { Vector3 D(int q) { float a = q * Mathf.PI * 2 / n; return new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)); } var k = new Color(g, g, g); Face(k, centre + D(i) * (r - l), centre + D(i + 1) * (r - l), centre + D(i + 1) * (r + l), centre + D(i) * (r + l)); } }
            /// <summary>Profil (rayon, hauteur) tourne autour de y, du dehors vers le dedans ou de bas en haut.</summary>
            public void Tour(int n, float g, params (float r, float y)[] p)
            {
                var k = new Color(g, g, g); for (int i = 0; i < n; i++) for (int q = 0; q + 1 < p.Length; q++)
                {
                    Vector3 P(int a, int b) { float x = a * Mathf.PI * 2 / n; return new Vector3(Mathf.Cos(x) * p[b].r, p[b].y, Mathf.Sin(x) * p[b].r); }
                    if (p[q].r == 0) Face(k, P(i, q), P(i, q + 1), P(i + 1, q + 1)); else if (p[q + 1].r == 0) Face(k, P(i, q), P(i, q + 1), P(i + 1, q)); else Face(k, P(i, q), P(i, q + 1), P(i + 1, q + 1), P(i + 1, q));
                }
            }
            public void Barre(Vector3 a, Vector3 b, float r, int n, float g)      // cylindre ferme, entre deux points
            {
                var q = Quaternion.FromToRotation(Vector3.up, b - a); var k = new Color(g, g, g);
                for (int i = 0; i < n; i++) { Vector3 P(int x, Vector3 o) { float w = x * Mathf.PI * 2 / n; return o + q * new Vector3(Mathf.Cos(w) * r, 0, Mathf.Sin(w) * r); } Face(k, P(i, a), P(i, b), P(i + 1, b), P(i + 1, a)); Face(k, b, P(i + 1, b), P(i, b)); Face(k, a, P(i, a), P(i + 1, a)); }
            }
            public void Tore(float r, float e, float h, int n)      // anneau a section carree, axe y
            {
                for (int i = 0; i < n; i++)
                {
                    Vector3 P(int q, float x, float y) { float a = q * Mathf.PI * 2 / n; return new Vector3(Mathf.Cos(a) * (r + x), y, Mathf.Sin(a) * (r + x)); } var k = Color.white; int j = i + 1;
                    Face(k, P(i, e, -h), P(i, e, h), P(j, e, h), P(j, e, -h)); Face(k, P(j, -e, -h), P(j, -e, h), P(i, -e, h), P(i, -e, -h)); Face(k, P(i, -e, h), P(j, -e, h), P(j, e, h), P(i, e, h)); Face(k, P(i, e, -h), P(j, e, -h), P(j, -e, -h), P(i, -e, -h));
                }
            }
            public void Cristal(float r, float bas, float haut, int n, Vector3 axe)      // pointes le long de l'axe
            {
                var q = Quaternion.FromToRotation(Vector3.up, axe); for (int i = 0; i < n; i++) { Vector3 P(int x) { float a = x * Mathf.PI * 2 / n; return q * new Vector3(Mathf.Cos(a) * r, 0, Mathf.Sin(a) * r); } Face(Color.white, q * Vector3.up * haut, P(i + 1), P(i)); Face(Color.white, q * Vector3.down * bas, P(i), P(i + 1)); }
            }
            public Mesh Finir(string nom)
            {
                var m = Actif(R + "Maillages/" + nom + ".asset", () => new Mesh { name = nom }); m.Clear(); m.SetVertices(v); m.SetColors(c); m.SetUVs(0, v.Select(p => new Vector2(p.x + p.y, p.z) * 3f).ToList()); m.SetTriangles(t, 0); m.RecalculateNormals(); m.RecalculateTangents(); m.RecalculateBounds(); EditorUtility.SetDirty(m); return m;
            }
        }

        static void Parvis(Transform racine, Transform z1, Capsule capsule)
        {
            var re = Vide("Recit_Parvis", racine).AddComponent<RecitParvis>(); re.capsule = capsule; re.motif = SonsDe("Motif_1", "Motif_2", "Motif_3"); re.sonAnneau = Son("Anneau_Repond");
            var violet = ConstruireScenes.Uni("Cristal_Violet", new Color(.30f, .16f, .55f), new Color(.42f, .16f, 1.15f));

            // Table : sable par-dessus la gravure, traits de lumiere, quatre reliefs de 20 cm.
            var dessus = new Vector3(2.7f, .92f, .6f); var ta = Vide("Table_Sable", z1, dessus).AddComponent<TableSable>(); re.table = ta; ta.son = Son("Balayage");
            var sa = Vide("Sable", ta.transform); var ms = Interface("Sable_Table", Tex("S1_Sable"), 2990, false, false); Rendu(sa, null, ms); ta.sable = sa.GetComponent<MeshFilter>();
            ta.touche = Objet("Table_Main", ta.transform, new Vector3(0, .05f, 0), Quaternion.identity, Geste.Toucher, new Vector3(.9f, .08f, .8f), new Vector3(-.5f, .06f, -.42f)); ta.touche.trace = 0f; ta.touche.action = "Balayer le sable de la main";
            var g = new Forme(); var y = Vector3.up * .003f; g.Bande(y, .045f, .006f, 16, 1f); g.Bande(y, .148f, .003f, 28, .8f); g.Bande(y, .345f, .003f, 40, .55f); var lieux = new[] { new Vector3(.185f, 0, -.176f), new Vector3(.185f, 0, .176f), new Vector3(-.185f, 0, .176f), new Vector3(-.185f, 0, -.176f) };
            foreach (var p in lieux) { g.Bande(p + y, .048f, .005f, 16, 1f); var d = p.normalized; var n = Vector3.Cross(Vector3.up, d) * .003f; g.Face(Color.white, d * .05f - n + y, d * .205f - n + y, d * .205f + n + y, d * .05f + n + y); }
            var lu = LueurDe("Gravure_Table", new Color(.85f, .45f, 2.2f)); re.gravure = Rendu(Vide("Parvis_Gravure", z1, dessus), g.Finir("Gravure_Table"), lu); re.reliefs = new Renderer[4]; Material ici = Maquette("Relief_Ici", new Color(.95f, .62f, .18f), new Color(.85f, .46f, .09f)), ailleurs = Maquette("Relief_Ailleurs", new Color(.36f, .22f, .62f), new Color(.22f, .09f, .62f));
            for (int k = 0; k < 4; k++) re.reliefs[k] = Eclaire(Rendu(Vide("Parvis_Relief_" + (k + 1), z1, dessus + lieux[k] * 1.06f + Vector3.up * .012f, Quaternion.Euler(0, 90f, 0)), Relief(k), k == 0 ? ici : ailleurs));
            var rf = new Forme(); rf.Bande(Vector3.zero, .118f, .004f, 32, 1f); rf.Cristal(.011f, .030f, .012f, 4, Vector3.up); for (int q = 32 * 4; q < rf.v.Count; q++) rf.v[q] += Vector3.up * .225f; var rg = Vide("Parvis_Repere", z1, dessus + lieux[0] * 1.06f + Vector3.up * .014f); var lr = LueurDe("Repere_Table", new Color(1.9f, 1.05f, .25f)); Rendu(rg, rf.Finir("Repere_Table"), lr); re.repere = rg.transform;

            // Morceau d'anneau, et les eclats du grand anneau.
            Surface(new Vector3(2.5f, 1.25f, 4.12f), new Vector3(3.95f, .38f, 4.12f), out var pf, out var nf); var fr = Empreinte("Fragment_Anneau", z1, pf, nf, .10f, new Color(.62f, .48f, .30f)); fr.replique = "P-03"; fr.delaiReplique = 4.2f; fr.dureeEclat = 8f; re.fragment = fr;
            Surface(new Vector3(-1.9f, 1.70f, 1.93f), new Vector3(-4.4f, 1.60f, 1.93f), out var pg, out var ng); // Gardien : rien a presser. On pose la main sur son front, la pierre garde un instant la lueur de la main.
            var ga = Objet("Gardien_Tete", z1, pg, Base(ng), Geste.Toucher, new Vector3(.22f, .05f, .24f), new Vector3(.15f, .02f, 0)); ga.action = "Poser la main sur le front"; ga.paume = true; ga.tenir = .5f;
            ga.rendu = Rendu(Vide("Parvis_Gardien_Lueur", ga.transform, Vector3.zero), Moule("Gardien_Lueur", ga.transform, .19f), Interface("Gardien_Lueur", Tex("Interface_Empreinte"), 2995, false, true)); ga.propriete = "_Couleur"; ga.eteint = new Color(.6f, .25f, 1.3f, 0); ga.allume = new Color(.6f, .25f, 1.3f, .9f); ga.trace = 0f; ga.replique = "P-04"; ga.delaiReplique = 1.6f; ga.dureeEclat = 5f; re.gardien = ga; re.sonGardien = Son("Gardien");
            re.poussiere = Particules("Poussiere_Gardien", z1, pg + Vector3.up * .35f, 40, 1.6f, .012f, new Color(.62f, .50f, .34f), false, Vector3.one); var pm = re.poussiere.main; pm.gravityModifier = .16f; pm.startSpeed = new ParticleSystem.MinMaxCurve(.05f, .5f); var ps = re.poussiere.shape; ps.radius = .45f;
            re.mineur = Object.FindObjectsByType<Teleporteur>(FindObjectsInactive.Include, FindObjectsSortMode.None).OrderBy(q => Vector3.Distance(q.transform.position, new Vector3(-2.5f, 0, 5.8f))).First();
            Dalle(re.mineur, z1);
            re.lueurFragment = Trouver("S1_Fragment_Anneau_Lueur").GetComponent<Renderer>(); re.eclats = Trouver("S1_Eclats_Levitation"); re.lueurEclats = Trouver("S1_Eclats_Lueur").GetComponent<Renderer>();

            // Instrument a anneaux, sur la caisse renversee ; eclat violet, qui flotte pres du morceau d'anneau.
            var bronze = ConstruireScenes.Uni("Instrument", new Color(.52f, .36f, .17f)); var b = Vide("Prise_Instrument", z1, new Vector3(-3.30f, .71f, -1.02f), Quaternion.Euler(8f, 35f, 0)); var bo = b.AddComponent<Boussole>(); bo.anneaux = new Transform[3];
            for (int k = 0; k < 3; k++) { var f = new Forme(); f.Tore(.082f - .016f * k, .0035f, .0055f, 20); var a = Vide("Anneau_" + (k + 1), b.transform, default, Quaternion.Euler(k * 48f + 10f, k * 35f, 0)); Eclaire(Rendu(a, f.Finir("Instrument_" + (k + 1)), bronze)); bo.anneaux[k] = a.transform; }
            var ai = new Forme(); ai.Cristal(.010f, .018f, .040f, 5, Vector3.forward); var ag = Vide("Aiguille", b.transform); Rendu(ag, ai.Finir("Instrument_Aiguille"), violet); bo.aiguille = ag.transform;
            bo.objet = Prise(b, new Bounds(Vector3.zero, Vector3.one * .142f), .35f, .5f, "P-05"); bo.objet.delaiReplique = 2.2f;
            var ec = new Forme(); ec.Cristal(.032f, .055f, .095f, 6, new Vector3(.2f, 1f, .1f)); var e = Vide("Prise_Eclat_Violet", z1, new Vector3(3.02f, 1.18f, 2.75f)); Rendu(e, ec.Finir("Eclat_Violet"), violet); e.name = "Parvis_Prise_Eclat"; var ei = Prise(e, ec.Finir("Eclat_Violet").bounds, .1f, .3f, ""); ei.flotte = true; ei.replique = "P-07"; ei.poignees = new[] { Cote(.026f, .01f) }; var rb = e.GetComponent<Rigidbody>(); rb.linearDamping = .55f; rb.angularDamping = .2f;
        }

        /// <summary>Image carree moulee sur le decor autour d'un objet pose dessus : elle suit les facettes au lieu de les traverser.</summary>
        static Mesh Moule(string nom, Transform o, float c)
        {
            const int N = 12; var m = Actif(R + "Maillages/" + nom + ".asset", () => new Mesh { name = nom }); m.Clear(); var v = new List<Vector3>(); var u = new List<Vector2>(); var t = new List<int>();
            for (int j = 0; j <= N; j++) for (int i = 0; i <= N; i++)
            {
                var p = new Vector3((i / (float)N - .5f) * c, 0, (j / (float)N - .5f) * c); if (Physics.Raycast(o.TransformPoint(p + Vector3.up * .15f), -o.up, out var h, .3f, ~0, QueryTriggerInteraction.Ignore)) p.y = o.InverseTransformPoint(h.point).y;
                v.Add(p + Vector3.up * .004f); u.Add(new Vector2(i / (float)N, j / (float)N)); if (i < N && j < N) { int k = j * (N + 1) + i; t.AddRange(new[] { k, k + N + 1, k + 1, k + 1, k + N + 1, k + N + 2 }); }
            }
            m.SetVertices(v); m.SetUVs(0, u); m.SetColors(Enumerable.Repeat(Color.white, v.Count).ToArray()); m.SetTriangles(t, 0); m.RecalculateNormals(); m.RecalculateBounds(); EditorUtility.SetDirty(m); return m;
        }

        /// <summary>Bulle au-dessus d'une dalle de passage.</summary>
        static void Dalle(Teleporteur t, Transform zone) { Objet("Bulle_" + t.name, zone, t.transform.position, Quaternion.identity, Geste.Monter, Vector3.one, Vector3.up * .55f).action = "Se placer sur la dalle"; }

        static MeshRenderer Eclaire(MeshRenderer r) { r.lightProbeUsage = LightProbeUsage.BlendProbes; return r; }

        /// <summary>Maquettes des quatre lieux, sur 20 cm de large au plus : opaques, teintees par la couleur de sommet.</summary>
        static Mesh Relief(int k)
        {
            var f = new Forme(); void B(float x, float y, float z, float l, float h, float p, float g = .7f, float haut = 1f) => f.Boite(new Vector3(x, y, z), new Vector3(l, h, p), g, haut);
            void Fut(float x, float y, float z, float r, float h, float g = .95f) { int d = f.v.Count; f.Tour(6, g, (r * 1.35f, 0), (r * 1.35f, h * .07f), (r, h * .09f), (r * .82f, h * .90f), (r * 1.35f, h * .94f), (r * 1.35f, h)); for (int i = d; i < f.v.Count; i++) f.v[i] += new Vector3(x, y, z); }
            void Anneau(Vector3 c, float r, float e, float g, float tour = 0f) { int d = f.v.Count; f.Tore(r, e, e * 1.2f, 20); for (int i = d; i < f.v.Count; i++) { f.v[i] = c + Quaternion.Euler(0, tour, 0) * (Quaternion.Euler(90f, 0, 0) * f.v[i]); f.c[i] = new Color(g, g, g); } }
            void Fronton(float y, float l, float h, float p, float g) { Vector3 P(float x, float v, int z) => new Vector3(x * l / 2, y + v, z * p / 2); var c = new Color(g, g, g); var s = c * .7f; s.a = 1; f.Face(c, P(-1, 0, -1), P(0, h, -1), P(1, 0, -1)); f.Face(c, P(1, 0, 1), P(0, h, 1), P(-1, 0, 1)); f.Face(s, P(-1, 0, 1), P(0, h, 1), P(0, h, -1), P(-1, 0, -1)); f.Face(s, P(1, 0, -1), P(0, h, -1), P(0, h, 1), P(1, 0, 1)); }
            void Temple(float y, float s)      // trois marches, peristyle, salle, fronton
            {
                B(0, y, 0, .176f * s, .009f * s, .134f * s, .55f); B(0, y + .009f * s, 0, .162f * s, .009f * s, .120f * s, .62f); B(0, y + .018f * s, 0, .148f * s, .009f * s, .106f * s, .7f); float b = y + .027f * s; B(0, b, 0, .092f * s, .070f * s, .058f * s, .42f);
                foreach (float x in new[] { -.060f, -.030f, 0f, .030f, .060f }) foreach (float z in new[] { -.042f, .042f }) if (x != 0f || z > 0f) Fut(x * s, b, z * s, .0062f * s, .074f * s); foreach (float x in new[] { -.060f, .060f }) Fut(x * s, b, 0, .0062f * s, .074f * s);
                B(0, b + .074f * s, 0, .150f * s, .011f * s, .108f * s, .8f); Fronton(b + .085f * s, .156f * s, .036f * s, .112f * s, .95f);
            }
            if (k == 0) { Temple(0, 1f); Anneau(new Vector3(0, .105f, .078f), .082f, .0055f, .9f); foreach (int s in new[] { -1, 1 }) { B(s * .095f, 0, -.055f, .016f, .088f, .016f, .85f, .55f); B(s * .095f, .088f, -.055f, .0088f, .012f, .0088f, 1f, .05f); } }
            else if (k == 1)      // tours autour d'une place, aqueduc, portail au sommet
            {
                f.Tour(20, .45f, (.098f, 0), (.098f, .008f), (.092f, .012f), (0, .012f)); var r = new System.Random(4);
                for (int i = 0; i < 26; i++) { float a = i * 2.39996f, d = .030f + .011f * Mathf.Sqrt(i * 1.35f); if (d > .088f) continue; float h = Mathf.Lerp(.095f, .030f, d / .09f) * (.65f + .6f * (float)r.NextDouble()), l = .011f + .006f * (float)r.NextDouble(); var p = new Vector3(Mathf.Cos(a) * d, .012f, Mathf.Sin(a) * d); B(p.x, p.y, p.z, l, h, l, .55f + .35f * (float)r.NextDouble(), i % 4 == 0 ? .45f : .92f); if (i % 3 == 0) B(p.x, p.y + h, p.z, l * .55f, h * .28f, l * .55f, 1f, .2f); }
                f.Tour(10, .8f, (.017f, .012f), (.014f, .070f), (.018f, .074f), (.011f, .078f), (.008f, .104f), (0, .108f)); Anneau(new Vector3(0, .138f, 0), .030f, .0032f, 1f, 35f);
                for (int i = 0; i < 6; i++) { float x = -.100f + i * .008f; B(x, .012f, -.070f + i * .004f, .0028f, .026f, .006f, .8f); } B(-.080f, .038f, -.060f, .046f, .004f, .007f, 1f);
            }
            else if (k == 2)      // lune ouverte en deux, refuges en dome et eclats
            {
                Vector3 S(int i, int j, bool droite) { float a = i * Mathf.PI * 2 / 16, b = (j - 5) * Mathf.PI / 10; return new Vector3(Mathf.Cos(a) * Mathf.Cos(b), Mathf.Sin(b), Mathf.Sin(a) * Mathf.Cos(b)) * .074f + new Vector3(droite ? .010f : -.010f, .100f + (droite ? .007f : -.004f), 0); }
                for (int i = 0; i < 16; i++) for (int j = 0; j < 10; j++) { bool d = i < 4 || i >= 12; float g = .55f + .4f * (((i * 7 + j * 5) % 5) / 4f); f.Face(new Color(g, g, g), S(i, j, d), S(i, j + 1, d), S(i + 1, j + 1, d), S(i + 1, j, d)); }
                foreach (var (x, y, z, e) in new[] { (.012f, .190f, .01f, .007f), (-.014f, .200f, -.02f, .005f), (.030f, .196f, -.01f, .004f), (-.030f, .188f, .02f, .006f) }) B(x, y, z, e, e * 1.4f, e, .8f, .4f);
                f.Tour(16, .4f, (.060f, 0), (.050f, .012f), (0, .014f)); Anneau(new Vector3(0, .100f, 0), .094f, .0030f, 1f, 90f);
            }
            else      // le temple sur son socle de nuages, et les colonnes qui en jaillissent
            {
                foreach (var (x, y, z, l) in new[] { (-.045f, .018f, .02f, .085f), (.050f, .014f, -.02f, .080f), (0f, .030f, 0f, .120f), (.02f, .010f, .045f, .070f), (-.02f, .012f, -.045f, .075f), (.072f, .026f, .03f, .045f), (-.078f, .026f, -.02f, .045f) }) { int d = f.v.Count; f.Tour(9, .8f, (0, -l * .20f), (l * .34f, -l * .12f), (l * .50f, 0), (l * .36f, l * .16f), (0, l * .22f)); for (int i = d; i < f.v.Count; i++) { f.v[i] += new Vector3(x, y + .012f, z); if (f.v[i].y < y + .010f) f.c[i] = new Color(.45f, .45f, .45f); } }
                Temple(.052f, .74f); foreach (var (x, z, h) in new[] { (-.082f, .040f, .125f), (.084f, .034f, .150f), (-.072f, -.052f, .095f), (.078f, -.050f, .110f) }) { Fut(x, .020f, z, .0045f, h, 1f); B(x, .020f + h, z, .006f, .016f, .006f, 1f, .05f); }
            }
            return f.Finir("Relief_" + (k + 1));
        }

        /// <summary>Matiere d'une maquette : claire et sombre selon la couleur de sommet, avec une lueur propre.</summary>
        static Material Maquette(string nom, Color c, Color lueur) { var m = ConstruireScenes.Uni(nom, c, lueur); m.SetFloat("_Teinte", 1); m.SetFloat("_TeinteEmission", 1); EditorUtility.SetDirty(m); return m; }

        /// <summary>Les deux poignees d'un miroir : une barre au bout de deux pattes fixees sur le bord du disque.</summary>
        static Mesh Poignees()
        {
            var f = new Forme(); float a = Miroirs.AnglePoignee * Mathf.Deg2Rad;
            foreach (int s in new[] { 1, -1 })
            {
                var u = new Vector3(Mathf.Cos(a) * s, Mathf.Sin(a), 0); var t = Vector3.Cross(Vector3.forward, u); var c = u * Miroirs.RayonPoignee; float l = Miroirs.DemiPoignee;
                f.Barre(c - t * (l + .022f), c + t * (l + .022f), .0135f, 8, 1f); foreach (int k in new[] { -1, 1 }) { f.Barre(t * (k * (l + .010f)) + u * .47f, c + t * (k * (l + .010f)), .0105f, 6, .75f); f.Barre(c + t * (k * (l + .020f)), c + t * (k * (l + .030f)), .019f, 8, .85f); }
            }
            return f.Finir("Poignees_Miroir");
        }

        // ------------------------------------------------------------ Temple
        static void Temple(Transform racine, Transform z2)
        {
            var re = Vide("Recit_Temple", racine).AddComponent<RecitTemple>(); re.choeur = Son("Choeur"); re.quatrieme = Son("Motif_4"); re.extinction = Son("Planete_Eteinte");
            // Au milieu du soleil grave sur la page de droite.
            Surface(new Vector3(-.048f, 1.5f, 156.98f), new Vector3(-.048f, .6f, 156.98f), out var pp, out var np); var pu = Empreinte("Pupitre", z2, pp, np, .085f, new Color(.66f, .55f, .38f)); pu.son = Son("Fresque"); re.pupitre = pu;

            // Autel : rien que trois coupes en ligne, une note chacune, de la plus petite a la plus grande. On les tapote, ou on les prend.
            Surface(new Vector3(3.5f, 1.5f, 146.74f), new Vector3(3.5f, .5f, 146.74f), out var pc, out _); var moyenne = Trouver("S1_Prise_Coupe_2"); moyenne.position = new Vector3(3.5f, .955f, 147.29f); var petite = Vide("Prise_Coupe_3", z2, pc); petite.transform.localScale = Vector3.one * .72f; var rc = petite.AddComponent<MeshRenderer>(); petite.AddComponent<MeshFilter>().sharedMesh = moyenne.GetComponent<MeshFilter>().sharedMesh; petite.transform.position += Vector3.up * (-moyenne.GetComponent<MeshFilter>().sharedMesh.bounds.min.y * .72f);
            rc.sharedMaterials = moyenne.GetComponent<Renderer>().sharedMaterials; Eclaire(rc); re.coupes = new Interactif[3];
            // Dans le modele, une seule face : la coupe disparait vue de l'exterieur. Les deux faces ici.
            for (int k = 0; k < 3; k++)
            {
                var g = k == 0 ? petite : k == 1 ? moyenne.gameObject : Trouver("S1_Prise_Coupe_1").gameObject; DeuxFaces(g.GetComponent<MeshFilter>(), k == 2 ? "Coupe_1" : "Coupe_2"); var b = g.GetComponent<MeshFilter>().sharedMesh.bounds; float e = g.transform.localScale.x, r0 = b.extents.x; var o = Prise(g, new Bounds(b.center * e, b.size * e), .5f + .2f * k, .9f, ""); re.coupes[k] = o; o.sonTape = o.sonChoc = Son("Coupe_" + (k + 1)); o.action = "Tapoter du doigt, ou prendre";
                r0 *= e; o.poignees = new[] { new Poignee { point = new Vector3(r0 * .82f + .019f, b.max.y * e * .35f - .018f, 0), normale = new Vector3(-.72f, .69f, 0), pouce = new Vector3(-.69f, -.72f, 0), parDoigts = true, autourY = true } };      // la paroi dans la paume, les doigts vers le fond
                o.rendu = g.GetComponent<Renderer>(); o.rendu.sharedMaterials = o.rendu.sharedMaterials.Select(Chaude).ToArray(); o.eteint = Color.black; o.allume = new Color(1.1f, .70f, .30f) * .45f;
            }

            Surface(new Vector3(3.40f, 1.5f, 147.62f), new Vector3(3.40f, .5f, 147.62f), out var pcp, out _); Livre_("Passeur", z2, pcp, Vector3.right, new Color(.36f, .25f, .17f));
            // Barque : on la pousse, elle roule. Eau : on la frole.
            var ba = Trouver("S1_Barque").gameObject; foreach (var c in new Component[] { ba.GetComponent<Barque>(), ba.GetComponent<Interactif>(), ba.GetComponent<MeshCollider>(), Trouver("S1_Colosse_Tete").GetComponent<RegardStatue>() }) if (c) Object.DestroyImmediate(c);
            var bi = ba.AddComponent<Interactif>(); bi.geste = Geste.Toucher; bi.action = "Pousser la barque"; bi.taille = new Vector3(5.5f, .8f, 1.2f); var bx = ba.AddComponent<MeshCollider>(); bx.sharedMesh = ba.GetComponent<MeshFilter>().sharedMesh; bx.convex = true; bi.forme = bx; bi.son = Son("Barque_Grince"); bi.volume = 1f; bi.replique = "N-06"; bi.delaiReplique = .9f; bi.trace = 0f; bi.dureeEclat = .5f;
            bi.decalagePoint = Physics.ClosestPoint(new Vector3(-.9f, .9f, 150.4f), bx, ba.transform.position, ba.transform.rotation) + new Vector3(.03f, .05f, 0) - ba.transform.position; var bq = ba.AddComponent<Barque>(); bq.objet = bi;
            var eau = Vide("Eau", z2).AddComponent<Eau>(); eau.sons = SonsDe("Clapotis_1", "Clapotis_2", "Clapotis_3"); var on = new Forme(); on.Bande(Vector3.zero, .5f, .035f, 24, .9f); var mo = LueurDe("Rond_Eau", new Color(.55f, .62f, .60f)); eau.ronds = Enumerable.Range(1, 6).Select(k => (Renderer)Rendu(Vide("Rond_" + k, eau.transform), on.Finir("Rond_Eau"), mo)).ToArray();
            // Poussee, elle roule, l'eau s'ecarte, et des lueurs partent vers l'anneau, comme ceux qu'elle attendait.
            bq.eau = eau; bq.sonLueurs = Son("Lueurs"); bq.bords = new[] { new Vector3(-2.0f, 0, 149.2f), new Vector3(-1.1f, 0, 150.5f), new Vector3(-3.4f, 0, 149.1f), new Vector3(-2.6f, 0, 151.3f) };
            var pl = Particules("Lueurs_Barque", z2, new Vector3(-3.4f, .75f, 150.2f), 60, 5f, .15f, new Color(1f, 1f, 1f), false, Vector3.one); bq.lueurs = pl; var pm = pl.main; pm.gravityModifier = 0f; pm.startSpeed = .05f; pm.startLifetime = new ParticleSystem.MinMaxCurve(4f, 5.2f); var pf = pl.shape; pf.shapeType = ParticleSystemShapeType.Box; pf.scale = new Vector3(3.4f, .15f, .7f);
            var pv = pl.velocityOverLifetime; pv.enabled = true; pv.space = ParticleSystemSimulationSpace.World; pv.x = 1.22f; pv.y = .24f; pv.z = .98f; var pb = pl.noise; pb.enabled = true; pb.strength = .22f; pb.frequency = .5f; pb.quality = ParticleSystemNoiseQuality.Low; var pr0 = pl.GetComponent<ParticleSystemRenderer>(); pr0.renderMode = ParticleSystemRenderMode.Billboard; pr0.sharedMaterial = Interface("Lueur_Barque", Tex("Interface_Nuage"), 3041, false, true); pr0.sharedMaterial.SetColor("_Couleur", new Color(.85f, .30f, 2.1f, 1f)); var pg = new Gradient(); pg.SetKeys(new[] { new GradientColorKey(Color.white, 0) }, new[] { new GradientAlphaKey(0, 0), new GradientAlphaKey(1, .15f), new GradientAlphaKey(1, .75f), new GradientAlphaKey(0, 1) }); var pc0 = pl.colorOverLifetime; pc0.color = pg;

            // Colosse : sa tete suit le joueur. Le regarder en face le fait reagir.
            var tc = Trouver("S1_Colosse_Tete"); var rs = tc.gameObject.AddComponent<RegardStatue>(); rs.son = Son("Statue_Tourne"); EditorUtility.SetDirty(tc.gameObject);
            var st = Objet("Statue_Regard", z2, new Vector3(0, 20.6f, 173.4f), Quaternion.identity, Geste.Regarder, new Vector3(3f, 4f, 3f), new Vector3(2.1f, .2f, -1.2f)); st.action = "Regarder la statue"; st.replique = "A-01"; st.delaiReplique = .2f; st.distanceRegard = 60f; st.angleRegard = 14f; st.trace = 0f; st.dureeEclat = 2f;
            foreach (var q in Object.FindObjectsByType<Teleporteur>(FindObjectsInactive.Include, FindObjectsSortMode.None)) if (q.zoneDepart == 1 && !q.arriveeSeule) Dalle(q, z2);
            re.cristal = Trouver("S1_Machine_Coeur").GetComponent<Renderer>(); re.anneauColosse = Trouver("S1_Colosse_Anneau_Lueur").GetComponent<Renderer>();
            re.fresques = Enumerable.Range(1, 6).Select(k => Trouver("Fresque_" + k).GetComponent<Interactif>()).ToArray();

            var mi = Vide("Miroirs", z2).AddComponent<Miroirs>(); re.miroirs = mi; var ci = Vide("Cible_Cristal", mi.transform, new Vector3(0f, 1.39f, 159.4f)); mi.cristal = ci.transform; mi.miroirs = new Miroirs.Miroir[3]; mi.aimant = 6f;
            var axes = new[] { new Vector3(.62f, .71f, .34f), new Vector3(-1f, 0f, .01f), new Vector3(.95f, 0f, .30f) };      // faces polies, dans temple-terre_v8.blend
            for (int k = 0; k < 3; k++)
            {
                var d = Trouver($"S1_Miroir_0{k + 1}_Disque"); var n = axes[k].normalized;
                var h = Objet("Miroir_" + (k + 1), z2, d.position, Quaternion.LookRotation(n), Geste.Tourner, new Vector3(1.04f, 1.04f, .14f), new Vector3(0, -.62f, 0)); h.trace = 0f; h.action = "Tenir, et incliner le miroir";
                h.rendu = Eclaire(Rendu(Vide("Poignees", h.transform), Poignees(), ConstruireScenes.Uni("Poignee_Miroir", new Color(.50f, .31f, .13f), Color.white))); h.eteint = Color.black; h.allume = new Color(.30f, .17f, .06f); h.dureeEclat = .4f;
                // Bien diriges au debut : la lumiere nourrit le cristal. La devier assombrit la nef.
                mi.miroirs[k] = new Miroirs.Miroir { disque = d, fourche = Trouver($"S1_Miroir_0{k + 1}_Fourche"), poignee = h, origine = n, depart = n };
            }
            var rai = LueurDe("Rayon_Miroir", new Color(.95f, .66f, .30f)); var pr = new Forme();
            for (int i = 0; i < 6; i++) { Vector3 P(int q, float r, float z) { float a = q * Mathf.PI / 3; return new Vector3(Mathf.Cos(a) * r, Mathf.Sin(a) * r, z); } foreach (var (r, g) in new[] { (.010f, .20f), (.022f, .14f), (.036f, .09f), (.052f, .05f) }) pr.Face(new Color(g, g, g), P(i, r, 0), P(i, r, 1), P(i + 1, r, 1), P(i + 1, r, 0)); }
            var prisme = pr.Finir("Rayon_Miroir"); mi.troncons = Enumerable.Range(1, 5).Select(k => (Renderer)Rendu(Vide("Rayon_" + k, mi.transform), prisme, rai)).ToArray();
            var ta = new Forme(); for (int i = 0; i < 12; i++) { Vector3 P(int q, float r) { float a = q * Mathf.PI / 6; return new Vector3(Mathf.Cos(a) * r, Mathf.Sin(a) * r, 0); } int f0 = ta.v.Count; ta.Face(Color.white * .7f, Vector3.zero, P(i + 1, .16f), P(i, .16f)); ta.Face(Color.white * .7f, P(i, .16f), P(i + 1, .16f), P(i + 1, .30f), P(i, .30f)); for (int q = ta.v.Count - 2; q < ta.v.Count; q++) ta.c[q] = Color.black; }
            mi.tache = Rendu(Vide("Tache_Lumiere", mi.transform), ta.Finir("Tache_Lumiere"), rai);
        }

        /// <summary>Par-dessus deux ecrans : l'annee qui defile, et une breche de plus sur la coque.</summary>
        static void Ecrans(RecitScene1 re, List<Interactif> ecrans, List<Transform> cadres)
        {
            re.ecranErreur = ecrans[0]; re.ecranCoque = ecrans[1];
            var an = Vide("Annee", cadres[0], new Vector3(.112f, -.043f, -.006f)); re.annee = an; Rendu(an, Plat("Annee", .15f, .05f, new Rect(0, 0, 1, 1)), Fond());
            var police = AssetDatabase.LoadAssetAtPath<TMP_FontAsset>(Police); var t = Texte("Chiffres", an.transform, new Vector3(0, 0, -.003f), new Vector2(.15f, .05f), .046f, TextAlignmentOptions.Center, police);
            // Texte pose dans le decor : cache par ce qui passe devant, contrairement aux repliques.
            t.fontSharedMaterial = Actif(R + "Materiaux/Texte_Decor.mat", () => new Material(police.material)); var m = t.fontSharedMaterial; m.CopyPropertiesFromMaterial(police.material); m.shader = Shader.Find("TextMeshPro/Mobile/Distance Field"); m.DisableKeyword("UNDERLAY_ON"); m.SetFloat("_StencilComp", 8f); m.renderQueue = 3020; EditorUtility.SetDirty(m);
            t.color = new Color(1f, .36f, .22f); t.text = "0000"; re.chiffres = t;
            var b = Vide("Breche", cadres[1], new Vector3(-.058f, .062f, -.006f)); re.breche = b;
            var e = Actif(R + "Maillages/Breche.asset", () => new Mesh { name = "Breche" }); e.Clear();
            e.vertices = new[] { new Vector3(.018f, .014f), new Vector3(-.045f, .032f), new Vector3(-.018f, .004f), new Vector3(-.052f, -.012f), new Vector3(.012f, -.018f) }; e.colors = Enumerable.Repeat(new Color(1f, .30f, .20f), 5).ToArray(); e.uv = new Vector2[5]; e.triangles = new[] { 0, 2, 1, 0, 4, 2, 2, 4, 3 }; e.RecalculateBounds(); EditorUtility.SetDirty(e);
            Rendu(b, e, Interface("Ecran_Ajout", null, 3010, false, false));
        }

        static Material Fond() { var m = Interface("Ecran_Fond", null, 3009, false, false); m.SetColor("_Couleur", new Color(.13f, .012f, .012f)); return m; }

        static Material LueurDe(string nom, Color c)
        {
            var m = Actif(R + "Materiaux/" + nom + ".mat", () => new Material(Shader.Find("EVA/Lueur"))); m.shader = Shader.Find("EVA/Lueur"); m.SetColor("_Couleur", c); m.SetFloat("_AlphaSommet", 1); m.SetFloat("_Melange", 1); m.SetFloat("_ZTest", 4); m.SetFloat("_Intensite", 1); m.renderQueue = 3030; EditorUtility.SetDirty(m); return m;
        }

        /// <summary>Film, panneau, verrous, trait de lumiere et particules de l'introduction.</summary>
        static void Intro(SceneEva eva, Transform racine, Transform z1, Ambiance am, RecitScene1 re, Capsule capsule, Interactif bouton)
        {
            var i = Vide("Introduction", racine).AddComponent<Introduction>(); var t = i.transform; i.capsule = capsule; i.ambiance = am; i.recit = re; i.bouton = bouton;
            i.impact = Son("Impact"); i.acouphene = Son("Acouphene"); i.coeur = Son("Coeur"); i.souffle = Son("Souffle"); i.relais = Son("Relais"); i.verrou = Son("Verrou"); i.sifflement = Son("Sifflement"); i.echo = Son("Echo_Caverne");

            // Ecran du film, par-dessus le noir : 6,2 m de large a 4 m, legerement courbe, et ses bords se fondent dans le noir. Aucun cadre visible.
            var clip = AssetDatabase.LoadAssetAtPath<UnityEngine.Video.VideoClip>(R + "Film/Film_Crash.mp4"); if (!clip) Debug.LogError("Film absent : " + R + "Film/Film_Crash.mp4");
            var f = Vide("Ecran_Film", t); i.ecranFilm = Rendu(f, Cintre("Ecran_Film", 6.2f, 6.2f * 536f / 1280f, 4.6f, .085f, .13f), Interface("Film", null, 4050, true, false)); i.ecranFilm.enabled = false;
            var s = f.AddComponent<AudioSource>(); s.playOnAwake = false; s.spatialBlend = 0f; s.reverbZoneMix = 0f; s.priority = 0; i.sonFilm = s;
            var v = f.AddComponent<UnityEngine.Video.VideoPlayer>(); v.playOnAwake = false; v.waitForFirstFrame = true; v.skipOnDrop = true; v.isLooping = false; v.source = UnityEngine.Video.VideoSource.VideoClip; v.clip = clip; v.renderMode = UnityEngine.Video.VideoRenderMode.RenderTexture; v.audioOutputMode = UnityEngine.Video.VideoAudioOutputMode.AudioSource; v.controlledAudioTrackCount = 1; v.EnableAudioTrack(0, true); v.SetTargetAudioSource(0, s); i.film = v;

            // Coins de la porte fermee, vus de l'interieur : haut gauche, haut droit, bas droit, bas gauche.
            var coins = new[] { new Vector3(-.505f, 2.887f, -5.055f), new Vector3(.899f, 2.79f, -5.055f), new Vector3(1.19f, -.027f, -4.296f), new Vector3(-1.184f, .14f, -4.296f) };
            var np = Vector3.Cross(coins[1] - coins[0], coins[3] - coins[0]).normalized; if (np.z > 0) np = -np; i.versInterieur = np; var milieu = (coins[0] + coins[1] + coins[2] + coins[3]) / 4f;

            // Panneau « SORTIE », en haut de la porte : visible sans lever la tete, et il part avec elle sans cacher le temple.
            for (int k = capsule.porte.childCount - 1; k >= 0; k--) Object.DestroyImmediate(capsule.porte.GetChild(k).gameObject);      // panneau et verrous d'une construction precedente
            i.panneau = Rendu(Vide("Panneau_Sortie", z1, Vector3.Lerp((coins[0] + coins[1]) / 2f, (coins[2] + coins[3]) / 2f, .19f) + np * .09f, Quaternion.LookRotation(-np)), Plat("Panneau_Sortie", .54f, .169f, new Rect(0, 0, 1, 1)), Interface("Panneau_Sortie", Tex("S1_Sortie"), 3005, false, false));
            i.panneau.transform.SetParent(capsule.porte, true); i.rougePorte = new Vector3(.18f, 2.2f, -5.4f); i.rougeBouton = new Vector3(1.05f, 1.5f, -5.4f);
            i.neons = Trouver("S1_Capsule_Fusion").GetComponent<Renderer>(); i.materiauNeon = System.Array.FindIndex(i.neons.sharedMaterials, m => m.name == "S1_Emissif_Capsule");

            var boite = Verrou(); var metal = ConstruireScenes.Uni("Verrou", new Color(.34f, .31f, .33f)); i.verrous = new Transform[4];
            for (int k = 0; k < 4; k++)
            {
                var a = coins[k == 0 || k == 3 ? 0 : 1]; var b = coins[k == 0 || k == 3 ? 3 : 2]; var p = Vector3.Lerp(a, b, k < 2 ? .24f : .68f); p += (Vector3.Lerp(coins[0] + coins[1], coins[3] + coins[2], k < 2 ? .24f : .68f) / 2f - p).normalized * .13f;
                var g = Vide("Verrou_" + (k + 1), z1, p + np * .06f, Quaternion.LookRotation(-np, b - a)); g.transform.SetParent(capsule.porte, true); var r = Rendu(g, boite, metal); r.lightProbeUsage = LightProbeUsage.BlendProbes; i.verrous[k] = g.transform;
            }
            // Trait de lumiere : contour de la porte, plein au milieu et fondu sur les bords.
            var tr = Actif(R + "Maillages/Trait_Porte.asset", () => new Mesh { name = "Trait_Porte" }); tr.Clear(); var vs = new List<Vector3>(); var cs = new List<Color>(); var ts = new List<int>();
            foreach (var (e, a) in new[] { (.87f, 0f), (.985f, 1f), (1.06f, 0f) }) foreach (var c in coins) { vs.Add(milieu + (c - milieu) * e + np * .07f); cs.Add(new Color(a, a, a, 1)); }
            for (int q = 0; q < 2; q++) for (int k = 0; k < 4; k++) { int a = q * 4 + k, b = q * 4 + (k + 1) % 4; ts.AddRange(new[] { a, a + 4, b, b, a + 4, b + 4 }); }
            tr.SetVertices(vs); tr.SetColors(cs); tr.SetTriangles(ts, 0); tr.RecalculateBounds(); EditorUtility.SetDirty(tr);
            i.trait = Rendu(Vide("Trait_Porte", z1), tr, LueurDe("Trait_Porte", new Color(2.4f, 2.1f, 1.7f))); i.trait.enabled = false;

            i.etincelles = Particules("Etincelles", z1, coins[0], 40, .5f, .012f, new Color(1f, .75f, .4f), false, Vector3.one * .02f);
            i.poussiere = Particules("Poussiere_Porte", z1, milieu + new Vector3(0, .1f, 1.2f), 100, 9f, .011f, new Color(.55f, .48f, .38f), true, new Vector3(3.6f, 2.8f, 4f));

            // Ce qui est dehors, et ce que l'on voit de l'interieur.
            var tous = eva.zones[0].objets.Where(o => o).SelectMany(o => o.GetComponentsInChildren<Renderer>(true)).Distinct().ToArray();
            bool Dehors(Renderer r) => r.name.StartsWith("S1_Terrain") || r.name.StartsWith("S1_Decor_Parvis") || r.name.StartsWith("S1_Temple_Ext") || r.name.StartsWith("S1_Teleporteur") || r.name.StartsWith("S1_Eclats") || r.name.StartsWith("S1_Fragment") || r.name.StartsWith("S1_Prise_Pierre") || r.name.StartsWith("Parvis_") || r.GetComponentInParent<TableSable>(true) || r.GetComponentInParent<Boussole>(true) || r.GetComponentInParent<Teleporteur>(true);
            i.exterieur = tous.Where(Dehors).ToArray(); i.interieur = tous.Where(r => !Dehors(r)).ToArray();
        }

        /// <summary>Verrou : un bloc a pans coupes, 10 triangles.</summary>
        static Mesh Verrou()
        {
            var m = Actif(R + "Maillages/Verrou.asset", () => new Mesh { name = "Verrou" }); m.Clear(); var v = new List<Vector3>(); var t = new List<int>();
            Vector3 P(int x, int y, bool haut) => new Vector3(x * (haut ? .036f : .055f), y * (haut ? .062f : .085f), haut ? -.045f : .02f);
            void Face(params Vector3[] c) { int k = v.Count; v.AddRange(c); t.AddRange(new[] { k, k + 1, k + 2, k, k + 2, k + 3 }); }
            Face(P(-1, -1, true), P(-1, 1, true), P(1, 1, true), P(1, -1, true));
            Face(P(-1, 1, false), P(1, 1, false), P(1, 1, true), P(-1, 1, true)); Face(P(1, -1, false), P(-1, -1, false), P(-1, -1, true), P(1, -1, true));
            Face(P(-1, -1, false), P(-1, 1, false), P(-1, 1, true), P(-1, -1, true)); Face(P(1, 1, false), P(1, -1, false), P(1, -1, true), P(1, 1, true));
            m.SetVertices(v); m.SetColors(Enumerable.Repeat(Color.white, v.Count).ToArray()); m.SetUVs(0, new Vector2[v.Count]); m.SetTriangles(t, 0); m.RecalculateNormals(); m.RecalculateTangents(); m.RecalculateBounds(); EditorUtility.SetDirty(m); return m;
        }

        static ParticleSystem Particules(string nom, Transform p, Vector3 pos, int max, float vie, float taille, Color c, bool boucle, Vector3 zone)
        {
            var g = Vide(nom, p, pos); var s = g.AddComponent<ParticleSystem>(); s.Stop(); var m = s.main; m.playOnAwake = false; m.loop = boucle; m.duration = vie; m.maxParticles = max; m.simulationSpace = ParticleSystemSimulationSpace.World;
            m.startLifetime = new ParticleSystem.MinMaxCurve(vie * .5f, vie); m.startSize = new ParticleSystem.MinMaxCurve(taille * .4f, taille); m.startSpeed = boucle ? new ParticleSystem.MinMaxCurve(0f, .03f) : new ParticleSystem.MinMaxCurve(.6f, 2.2f); m.gravityModifier = boucle ? .0006f : .55f; m.startColor = c;
            var e = s.emission; e.enabled = boucle; e.rateOverTime = max / (vie * .8f); var f = s.shape; f.shapeType = boucle ? ParticleSystemShapeType.Box : ParticleSystemShapeType.Sphere; if (boucle) f.scale = zone; else f.radius = .02f;
            if (boucle) { var b = s.noise; b.enabled = true; b.strength = .05f; b.frequency = .25f; b.quality = ParticleSystemNoiseQuality.Low; }
            var k = s.colorOverLifetime; k.enabled = true; var d = new Gradient(); d.SetKeys(new[] { new GradientColorKey(boucle ? Color.black : Color.white, 0), new GradientColorKey(Color.white, .2f), new GradientColorKey(Color.black, 1) }, new[] { new GradientAlphaKey(1, 0), new GradientAlphaKey(1, 1) }); k.color = d;
            var r = g.GetComponent<ParticleSystemRenderer>(); r.sharedMaterial = LueurDe("Particules", new Color(1.2f, 1.1f, 1f)); r.shadowCastingMode = ShadowCastingMode.Off; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; if (!boucle) { r.renderMode = ParticleSystemRenderMode.Stretch; r.velocityScale = .02f; r.lengthScale = 1.5f; } return s;
        }

        /// <summary>Un cable a grille au pied du mur, entre la console de droite et la porte : petites flammes devant la grille d'aeration, fumee qui monte. Bien visible debout ; l'extincteur est de l'autre cote.</summary>
        static void Feu_(Transform z1, Extincteur xt)
        {
            // y positif : vers la coque. Le mur penche vers l'interieur : les flammes s'en ecartent.
            Surface(Console(1, -1.28f, -.7f, .24f), Console(1, -1.28f, .9f, .24f), out var p, out var n); const float E = .11f; n = Vector3.ProjectOnPlane(n, Vector3.up).normalized; var g = Vide("Foyer", z1, p + n * E, Quaternion.LookRotation(-n)); var f = g.AddComponent<Foyer>(); f.extincteur = xt; f.sonEteint = Son("Vapeur");
            var gr = new Forme(); gr.Boite(new Vector3(0, -.075f, E - .005f), new Vector3(.27f, .15f, .012f), .35f); for (int k = 0; k < 5; k++) gr.Boite(new Vector3(0, -.065f + k * .028f, E - .014f), new Vector3(.24f, .010f, .014f), .8f); Eclaire(Rendu(Vide("Foyer_Grille", g.transform), gr.Finir("Foyer_Grille"), ConstruireScenes.Uni("Foyer_Grille", new Color(.10f, .085f, .09f))));
            Mesh Flamme(string nom, float l, float h)
            {
                var m = new Forme(); var c = new[] { (.55f, 0f, .30f), (1f, .20f, .95f), (.80f, .45f, .80f), (.38f, .72f, .45f), (0f, 1f, 0f) };      // demi-largeur, hauteur, eclat au milieu
                for (int k = 0; k + 1 < c.Length; k++) foreach (int s in new[] { -1, 1 }) { var (x0, y0, e0) = c[k]; var (x1, y1, e1) = c[k + 1]; int i = m.v.Count; m.Face(Color.white, new Vector3(0, y0 * h, 0), new Vector3(0, y1 * h, 0), new Vector3(s * x1 * l, y1 * h, 0), new Vector3(s * x0 * l, y0 * h, 0)); m.c[i] = Gris(e0); m.c[i + 1] = Gris(e1); m.c[i + 2] = m.c[i + 3] = Gris(0); }
                return m.Finir(nom);
            }
            Material dehors = LueurDe("Flamme_Orange", new Color(2.6f, .46f, .03f)), dedans = LueurDe("Flamme_Jaune", new Color(2.2f, 1.10f, .14f)); Mesh grande = Flamme("Foyer_Flamme", .105f, .40f), petite = Flamme("Foyer_Coeur", .052f, .23f);
            f.flammes = new[] { (0f, 0f, grande, dehors, 1f), (-.075f, .008f, grande, dehors, .66f), (.082f, .006f, grande, dehors, .55f), (.006f, -.012f, petite, dedans, 1f), (-.07f, -.006f, petite, dedans, .6f) }.Select((x, k) => { var o = Vide("Foyer_Flamme_" + (k + 1), g.transform, new Vector3(x.Item1, -.055f, x.Item2)); o.transform.localScale = Vector3.one * x.Item5; return (Renderer)Rendu(o, x.Item3, x.Item4); }).ToArray();
            var h = new Forme(); for (int k = 0; k < 16; k++) { Vector3 P(int q) { float a = q * Mathf.PI / 8f; return new Vector3(Mathf.Cos(a) * .42f, Mathf.Sin(a) * .42f + .05f, E - .020f); } int i = h.v.Count; h.Face(Gris(0), new Vector3(0, .05f, E - .020f), P(k + 1), P(k)); h.c[i] = Gris(.42f); } f.lueur = Rendu(Vide("Foyer_Lueur", g.transform), h.Finir("Foyer_Lueur"), LueurDe("Foyer_Lueur", new Color(.95f, .15f, .012f)));
            f.fumee = Bouffee("Foyer_Fumee", g.transform, new Vector3(0, .12f, -.02f), Quaternion.LookRotation(new Vector3(0, 1f, -.12f)), 48, 3.2f, .08f, .42f, .42f, 7f, -.004f, new Color(.46f, .40f, .40f, .38f)); var e = f.fumee.emission; e.enabled = true; e.rateOverTime = 7f; var m = f.fumee.main; m.loop = true; m.playOnAwake = true;
            f.objet = Regard("Foyer_Regard", g.transform, Vector3.zero, 4.5f, 9f, new Vector3(0, .30f, 0), "Regarder le feu", "C-15", 1.0f);
        }

        /// <summary>Bouffees douces dans un cone, vers z : poudre, vapeur, poussiere. taille : au depart puis a la fin. Lancees par Emit, ou en continu.</summary>
        static ParticleSystem Bouffee(string nom, Transform p, Vector3 pos, Quaternion rot, int max, float vie, float petit, float grand, float vitesse, float angle, float poids, Color c)
        {
            var g = Vide(nom, p, pos, rot); var s = g.AddComponent<ParticleSystem>(); s.Stop(); var m = s.main; m.playOnAwake = false; m.loop = false; m.duration = 2f; m.maxParticles = max; m.simulationSpace = ParticleSystemSimulationSpace.World;
            m.startLifetime = new ParticleSystem.MinMaxCurve(vie * .7f, vie); m.startSize = new ParticleSystem.MinMaxCurve(grand * .7f, grand); m.startSpeed = new ParticleSystem.MinMaxCurve(vitesse * .7f, vitesse); m.startRotation = new ParticleSystem.MinMaxCurve(0f, 6.28f); m.gravityModifier = poids; m.startColor = c;
            var e = s.emission; e.enabled = false; e.rateOverTime = 0f; var f = s.shape; f.shapeType = ParticleSystemShapeType.Cone; f.angle = angle; f.radius = .012f; var t = s.sizeOverLifetime; t.enabled = true; t.size = new ParticleSystem.MinMaxCurve(1f, new AnimationCurve(new Keyframe(0, petit / grand, 0, 2f), new Keyframe(1, 1f, .2f, 0)));
            var l = s.limitVelocityOverLifetime; l.enabled = true; l.drag = vitesse > 1f ? 1.6f : 0f; l.limit = 50f; var k = s.colorOverLifetime; k.enabled = true; var d = new Gradient(); d.SetKeys(new[] { new GradientColorKey(Color.white, 0) }, new[] { new GradientAlphaKey(0, 0), new GradientAlphaKey(1, .08f), new GradientAlphaKey(0, 1) }); k.color = d;
            var r = g.GetComponent<ParticleSystemRenderer>(); r.sharedMaterial = Interface("Nuage", Tex("Interface_Nuage"), 3040, false, false); r.shadowCastingMode = ShadowCastingMode.Off; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; r.maxParticleSize = 2f; return s;
        }

        /// <summary>Petit cadran a aiguille pres d'un bouton du pupitre. Rend l'aiguille, qui tourne autour de y ; zero vers le haut du cadran.</summary>
        static Transform Cadran(string nom, Transform bouton, Transform z1, float x, bool rouge)
        {
            const float C = .024f; Surface(Console(-1, x, -.255f, 1.05f), Console(-1, x, -.255f, .7f), out var p, out var n); var haut = Vector3.ProjectOnPlane(Console(-1, 0, 1, 0) - Console(-1, 0, 0, 0), n); var g = Vide("Cadran_" + nom, z1, p + n * .001f, Quaternion.LookRotation(haut, n)).transform;
            var f = new Forme(); f.Tour(18, 1f, (C, -.002f), (C, .0045f), (C * .90f, .005f), (C * .88f, .003f), (0, .003f)); Eclaire(Rendu(g.gameObject, f.Finir("Cadran"), ConstruireScenes.Uni("Cadran", new Color(.10f, .10f, .11f), new Color(.035f, .035f, .04f))));
            var m = new Forme(); void Arc(Forme o, float a, float b, float r0, float r1) { Vector3 P(float w, float r) => new Vector3(Mathf.Sin(w * Mathf.Deg2Rad) * r, .0034f, Mathf.Cos(w * Mathf.Deg2Rad) * r); o.Face(Color.white, P(a, r0), P(a, r1), P(b, r1), P(b, r0)); }
            for (int k = 0; k < 12; k++) Arc(m, k * 30 - (k % 3 == 0 ? 4 : 2), k * 30 + (k % 3 == 0 ? 4 : 2), C * .68f, C * .84f); Rendu(Vide("Traits", g), m.Finir("Cadran_Traits"), ConstruireScenes.Uni("Cadran_Traits", Color.white * .5f, new Color(.40f, .38f, .34f)));
            if (rouge) { var z = new Forme(); for (int k = 0; k < 4; k++) Arc(z, -150 + k * 18, -132 + k * 18, C * .50f, C * .64f); Rendu(Vide("Rouge", g), z.Finir("Cadran_Rouge"), ConstruireScenes.Uni("Cadran_Rouge", new Color(.6f, .05f, .03f), new Color(1.3f, .10f, .05f))); }
            var q = new Forme(); q.Face(Color.white, new Vector3(-.0016f, 0, -.004f), new Vector3(-.0005f, 0, C * .80f), new Vector3(.0005f, 0, C * .80f), new Vector3(.0016f, 0, -.004f)); var a0 = Vide("Aiguille", g, new Vector3(0, .0046f, 0)); Rendu(a0, q.Finir("Cadran_Aiguille"), ConstruireScenes.Uni("Cadran_Aiguille", new Color(.9f, .85f, .75f), new Color(1.4f, 1.25f, 1f))); return a0.transform;
        }

        static Material MatPhoto()
        {
            var m = Actif(R + "Materiaux/S1_Photo.mat", () => new Material(Shader.Find("EVA/Decor"))); m.shader = Shader.Find("EVA/Decor");
            m.SetTexture("_BaseMap", Tex("S1_Photo")); m.SetColor("_BaseColor", Color.white); m.SetFloat("_Teinte", 0); m.SetTexture("_EmissionMap", Tex("S1_Photo")); m.SetColor("_EmissionColor", Color.black); m.SetFloat("_Emet", 1); m.EnableKeyword("_EMISSION"); m.SetFloat("_Rugosite", .7f);
            m.globalIlluminationFlags = MaterialGlobalIlluminationFlags.EmissiveIsBlack; EditorUtility.SetDirty(m); return m;
        }
    }
}
