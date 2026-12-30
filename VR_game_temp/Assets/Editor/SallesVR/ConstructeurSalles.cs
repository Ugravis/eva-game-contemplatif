// Construit les scènes Unity des salles VR à partir des exports Blender (commun/exporter_unity.py) :
// un FBX (objets « Mesh » et « Other ») + un JSON (matériaux, lumières, sondes, light probes, zones de jeu,
// dispositif de sortie, ciel). Cible : Meta Quest 2 autonome, arène EVA (aire physique de 10 x 12 m).
//
//   - 1 scène par salle (Assets/Scenes/SallesVR/<Salle>.unity) + la scène « Jeu » (joueur, fondu, GestionSalles)
//     qui charge une salle à la fois : quand la suivante apparaît, l'ancienne est déchargée ;
//   - éclairage précalculé au maximum : lightmaps non directionnelles + occlusion ambiante, ombres précalculées ;
//     2 lumières temps réel au plus (celles marquées « _TempsReel » dans Blender), sans ombres ;
//     lumières émissives (BakedEmissive) ; sondes de réflexion précalculées (projection en boîte) ;
//     light probes dans les zones de jeu (objets mobiles : mains, manettes) ;
//   - matériaux URP « Simple Lit » pour les surfaces mates (le moins cher), « Lit » pour les surfaces
//     brillantes ou métalliques (reflets des sondes), shader additif « SallesVR/Aura » pour les effets ;
//   - résolution des lightmaps calculée pour tenir dans ~3 textures de 2048 par salle, moins de texels au loin ;
//   - textures : 2048 sur PC, 1024 en ASTC 6x6 sur Android (Quest) ;
//   - réglages Quest du pipeline « Mobile_RPAsset » (MSAA 4x, sans HDR, sans ombres temps réel…).
// Bilan par salle (triangles <= 70 000, appels de rendu, lumières, sondes, sols des zones mesurés) :
// Assets/Salles/Bilan_Quest.txt et la console.
//
// Menu VR > Salles VR. Un fichier « SallesVR.construire » (ou « SallesVR.precalculer ») à la racine du projet
// lance la construction (ou le précalcul de l'éclairage) à la prochaine compilation.
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using SallesVR;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;
using Object = UnityEngine.Object;

[InitializeOnLoad]
public static class ConstructeurSalles
{
    const string FichierConstruire = "SallesVR.construire";
    const string FichierPrecalculer = "SallesVR.precalculer";
    const string DossierScenes = "Assets/Scenes/SallesVR";
    const string DossierTextures = "Assets/Salles/_Textures";
    const string DossierCommun = "Assets/Salles/_Commun";
    const string SceneJeu = DossierScenes + "/Jeu.unity";
    const string Bilan = "Assets/Salles/Bilan_Quest.txt";
    const int BudgetTriangles = 70000;
    const float TexelsLightmapBudget = 3f * 2048f * 2048f * 0.5f;   // ~3 lightmaps de 2048, remplies à 50 %
    const string CleFile = "SallesVR.precalcul.file";

    // ------------------------------------------------------------------ salles, dans l'ordre de visite
    class Def
    {
        public string id, dossier, fbx, json;
        public float brouillard;        // densité (exponentielle au carré), 0 = sans brouillard
    }

    static readonly Def[] Salles =
    {
        new Def { id = "Salle1_Temple", dossier = "Assets/Salles/Salle1_Temple",
                  fbx = "Assets/Salles/Salle1_Temple/Temple.fbx", json = "Assets/Salles/Salle1_Temple/Temple.json" },
        new Def { id = "Salle2_MareLamentorum", dossier = "Assets/Salles/Salle2_MareLamentorum",
                  fbx = "Assets/Scenes/MareLamentorum.fbx", json = "Assets/Salles/Salle2_MareLamentorum/MareLamentorum.json" },
        new Def { id = "Salle4_Amaurot", dossier = "Assets/Salles/Salle4_Amaurot", brouillard = 0.004f,
                  fbx = "Assets/Salles/Salle4_Amaurot/Amaurot_Quest.fbx", json = "Assets/Salles/Salle4_Amaurot/Amaurot_Quest.json" },
        new Def { id = "Salle6_ColonnesLances", dossier = "Assets/Salles/Salle6_ColonnesLances",
                  fbx = "Assets/Salles/Salle6_ColonnesLances/ColonnesLances.fbx", json = "Assets/Salles/Salle6_ColonnesLances/ColonnesLances.json" },
    };

    // anciens fichiers de la première version de la salle 4 (Salle4AmaurotBuilder.cs)
    static readonly string[] Anciens =
    {
        "Assets/Scenes/Salle4_Amaurot.unity", "Assets/Salles/Salle4_Amaurot/Amaurot.fbx",
        "Assets/Salles/Salle4_Amaurot/Salle4_Lumieres.json", "Assets/Salles/Salle4_Amaurot/Textures",
        "Assets/Salles/Salle4_Amaurot/Materiaux/S4_Ciel.mat",
    };

    // ------------------------------------------------------------------ JSON (commun/exporter_unity.py)
#pragma warning disable 0649
    [Serializable] class Mat { public string nom, texture, normale; public float[] echelle, couleur, emission; public float rotation, metal, rugosite, emission_force, alpha; public bool transparent, additif, invisible, motif; }
    [Serializable] class Lum { public string nom, type; public float[] pos, dir, haut, couleur, taille; public float energie, rayon, angle, cone, fondu; public bool ombre, temps_reel; }
    [Serializable] class Rep { public string nom; public float[] pos; public float rot_z; }
    [Serializable] class Sonde { public string nom; public float[] pos, taille; }
    [Serializable] class Zone { public string nom; public float[] centre, taille; public float rot_z, sol; }
    [Serializable] class Sortie { public float[] pos; public float rayon; }
    [Serializable] class Arret { public float pos; public float[] couleur; }
    [Serializable] class Monde { public Arret[] ciel; public float force; public bool etoiles; }
    [Serializable] class Obj { public string nom; public string[] materiaux; }
    [Serializable] class Donnees { public string scene; public int triangles; public string[] caches; public Obj[] objets; public Mat[] materiaux; public Lum[] lumieres; public Rep[] reperes; public Sonde[] sondes; public float[] light_probes; public Zone[] zones; public Sortie sortie; public Monde monde; }
#pragma warning restore 0649

    enum Categorie { Opaque, Transparent, Additif, Invisible }

    // Blender (Z vers le haut) -> Unity (Y vers le haut), FBX exporté « -Z avant, Y haut »
    static Vector3 B2U(float x, float y, float z) => new Vector3(-x, z, -y);
    static Vector3 B2U(float[] v) => B2U(v[0], v[1], v[2]);
    static Color Lin(float[] c, float k = 1f) => new Color(c[0] * k, c[1] * k, c[2] * k, 1f);
    static Color Gamma(Color lin) => new Color(Mathf.LinearToGammaSpace(lin.r), Mathf.LinearToGammaSpace(lin.g), Mathf.LinearToGammaSpace(lin.b), lin.a);
    static float CompressionEmission(float f) => f / (1f + f / 3f);   // HDR Blender -> écran sans HDR

    // ------------------------------------------------------------------ déclencheurs
    static ConstructeurSalles()
    {
        if (!string.IsNullOrEmpty(SessionState.GetString(CleFile, "")))
        {
            Lightmapping.bakeCompleted -= PrecalculTermine;
            Lightmapping.bakeCompleted += PrecalculTermine;
        }
        EditorApplication.delayCall += () =>
        {
            if (EditorApplication.isPlayingOrWillChangePlaymode) return;
            if (File.Exists(FichierConstruire))
            {
                File.Delete(FichierConstruire);
                Construire();
            }
            else if (File.Exists(FichierPrecalculer))
            {
                File.Delete(FichierPrecalculer);
                PrecalculerTout();
            }
        };
    }

    [MenuItem("VR/Salles VR/1. Construire les salles et la scène Jeu", priority = 1)]
    public static void Construire()
    {
        if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) { Debug.LogWarning("[SallesVR] Construction annulée."); return; }
        var t0 = DateTime.Now;
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        foreach (var p in Anciens)
            if (AssetDatabase.IsValidFolder(p) || AssetDatabase.LoadMainAssetAtPath(p) != null) AssetDatabase.DeleteAsset(p);
        Dossier(DossierScenes); Dossier(DossierTextures); Dossier(DossierCommun);

        RegleQuest();
        var communs = new Communs();
        var donnees = new Dictionary<Def, Donnees>();
        foreach (var def in Salles)
        {
            if (!File.Exists(def.json) || !File.Exists(def.fbx)) { Debug.LogError($"[SallesVR] {def.id} : fichier manquant ({def.fbx} / {def.json})"); continue; }
            donnees[def] = JsonUtility.FromJson<Donnees>(File.ReadAllText(def.json));
        }
        var textures = ImporterTextures(donnees.Values);

        var bilan = new StringBuilder();
        bilan.AppendLine($"Bilan Quest 2 des salles VR ({DateTime.Now:yyyy-MM-dd HH:mm}) : budget {BudgetTriangles} triangles, 2 lumières temps réel au plus.");
        var scenes = new List<string>();
        foreach (var def in Salles)
        {
            if (!donnees.TryGetValue(def, out var d)) continue;
            try
            {
                scenes.Add(ConstruireSalle(def, d, textures, communs, bilan));
            }
            catch (Exception e)
            {
                Debug.LogException(e);
                bilan.AppendLine($"\n== {def.id} : ÉCHEC ({e.Message})");
            }
        }
        ConstruireJeu(communs, scenes);
        File.WriteAllText(Bilan, bilan.ToString());
        AssetDatabase.ImportAsset(Bilan);
        foreach (var ligne in bilan.ToString().Split('\n')) if (ligne.Trim().Length > 0) Debug.Log("[SallesVR] " + ligne.TrimEnd());
        Debug.Log($"[SallesVR] CONSTRUCTION_TERMINEE en {(DateTime.Now - t0).TotalSeconds:0} s : {scenes.Count} salles + {SceneJeu}. " +
                  "Éclairage à précalculer : VR > Salles VR > 3.");
    }

    // ------------------------------------------------------------------ réglages Quest du pipeline
    static void RegleQuest()
    {
        var urp = AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>("Assets/Settings/Mobile_RPAsset.asset");
        if (urp == null) { Debug.LogWarning("[SallesVR] Mobile_RPAsset introuvable : réglages Quest non appliqués"); return; }
        var so = new SerializedObject(urp);
        void Regle(string nom, int v) { var p = so.FindProperty(nom); if (p == null) return; if (p.propertyType == SerializedPropertyType.Boolean) p.boolValue = v != 0; else p.intValue = v; }
        void RegleF(string nom, float v) { var p = so.FindProperty(nom); if (p != null) p.floatValue = v; }
        Regle("m_MSAA", 4);                          // anticrénelage 4x : peu coûteux sur le GPU à tuiles du Quest
        Regle("m_SupportsHDR", 0);                   // pas de tampon HDR (bande passante)
        RegleF("m_RenderScale", 1f);
        Regle("m_RequireDepthTexture", 0);
        Regle("m_RequireOpaqueTexture", 0);
        Regle("m_MainLightShadowsSupported", 0);     // ombres précalculées seulement
        Regle("m_AdditionalLightShadowsSupported", 0);
        Regle("m_SoftShadowsSupported", 0);
        Regle("m_AdditionalLightsPerObjectLimit", 2);
        Regle("m_MixedLightingSupported", 1);
        Regle("m_ReflectionProbeBlending", 0);       // une seule sonde par objet
        Regle("m_ReflectionProbeBoxProjection", 1);
        Regle("m_SupportsLightCookies", 0);
        Regle("m_EnableLODCrossFade", 0);
        Regle("m_SupportDataDrivenLensFlare", 0);
        Regle("m_SupportScreenSpaceLensFlare", 0);
        Regle("m_SupportsTerrainHoles", 0);
        Regle("m_UseSRPBatcher", 1);
        so.ApplyModifiedPropertiesWithoutUndo();
        AssetDatabase.SaveAssetIfDirty(urp);
    }

    // ------------------------------------------------------------------ textures partagées
    static Dictionary<string, Texture2D> ImporterTextures(IEnumerable<Donnees> toutes)
    {
        var sources = new HashSet<string>();
        foreach (var d in toutes)
            foreach (var m in d.materiaux)
            {
                if (!string.IsNullOrEmpty(m.texture)) sources.Add(m.texture);
                if (!string.IsNullOrEmpty(m.normale)) sources.Add(m.normale);
            }
        var copies = new Dictionary<string, string>();
        foreach (var src in sources)
        {
            if (!File.Exists(src)) { Debug.LogWarning("[SallesVR] Texture introuvable : " + src); continue; }
            string dest = $"{DossierTextures}/{Path.GetFileName(src)}";
            if (!File.Exists(dest)) File.Copy(src, dest);
            copies[src] = dest;
        }
        AssetDatabase.Refresh();
        AssetDatabase.StartAssetEditing();
        try
        {
            foreach (var dest in copies.Values.Distinct())
            {
                if (!(AssetImporter.GetAtPath(dest) is TextureImporter ti)) continue;
                bool normale = dest.Contains("_nor_");
                ti.textureType = normale ? TextureImporterType.NormalMap : TextureImporterType.Default;
                ti.sRGBTexture = !normale;
                ti.mipmapEnabled = true;
                ti.anisoLevel = 2;
                ti.maxTextureSize = 2048;
                ti.SetPlatformTextureSettings(new TextureImporterPlatformSettings
                {
                    name = "Android", overridden = true, maxTextureSize = 1024,
                    format = TextureImporterFormat.ASTC_6x6, compressionQuality = 50,
                });
                ti.SaveAndReimport();
            }
        }
        finally { AssetDatabase.StopAssetEditing(); }
        var res = new Dictionary<string, Texture2D>();
        foreach (var kv in copies) res[kv.Key] = AssetDatabase.LoadAssetAtPath<Texture2D>(kv.Value);
        return res;
    }

    // ------------------------------------------------------------------ éléments communs (dalles, fondu)
    class Communs
    {
        public Shader aura = Shader.Find("SallesVR/Aura"), ciel = Shader.Find("SallesVR/CielDegrade"), fondu = Shader.Find("SallesVR/Fondu");
        public Shader lit = Shader.Find("Universal Render Pipeline/Lit"), simple = Shader.Find("Universal Render Pipeline/Simple Lit");
        public Material dalleZone, dalleSortie, matFondu;
        public Mesh dalle;

        public Communs()
        {
            if (aura == null || ciel == null || fondu == null) throw new Exception("shaders SallesVR introuvables (Assets/Shaders/SallesVR)");
            dalleZone = MatAura(DossierCommun + "/Dalle_Zone.mat", new Color(0.25f, 0.75f, 1f), 0.9f);
            dalleSortie = MatAura(DossierCommun + "/Dalle_Sortie.mat", new Color(1f, 0.62f, 0.25f), 1f);
            matFondu = Charger(DossierCommun + "/Fondu.mat", fondu);
            matFondu.SetColor("_Couleur", Color.black);
            dalle = MaillageDalle();
        }

        Material MatAura(string chemin, Color c, float force)
        {
            var m = Charger(chemin, aura);
            m.SetColor("_Couleur", Gamma(c * force));
            m.SetFloat("_Fresnel", 0.35f);
            return m;
        }

        Mesh MaillageDalle()
        {
            const string chemin = DossierCommun + "/Dalle.asset";
            var mesh = AssetDatabase.LoadAssetAtPath<Mesh>(chemin);
            bool nouveau = mesh == null;
            if (nouveau) mesh = new Mesh();
            mesh.Clear();
            mesh.name = "Dalle";
            const int n = 40;
            const float r0 = 0.6f, r1 = 0.75f, h = 0.14f;      // anneau au sol + petit liseré vertical
            var v = new List<Vector3>(); var nr = new List<Vector3>(); var t = new List<int>();
            for (int etage = 0; etage < 2; etage++)
            {
                int b = v.Count;
                for (int i = 0; i <= n; i++)
                {
                    float a = 2f * Mathf.PI * i / n, c = Mathf.Cos(a), s = Mathf.Sin(a);
                    if (etage == 0) { v.Add(new Vector3(c * r0, 0f, s * r0)); v.Add(new Vector3(c * r1, 0f, s * r1)); nr.Add(Vector3.up); nr.Add(Vector3.up); }
                    else { v.Add(new Vector3(c * r1, 0f, s * r1)); v.Add(new Vector3(c * r1, h, s * r1)); nr.Add(new Vector3(c, 0f, s)); nr.Add(new Vector3(c, 0f, s)); }
                }
                for (int i = 0; i < n; i++)
                {
                    int k = b + 2 * i;
                    t.AddRange(new[] { k, k + 1, k + 2, k + 1, k + 3, k + 2 });
                }
            }
            mesh.SetVertices(v); mesh.SetNormals(nr); mesh.SetTriangles(t, 0);
            mesh.RecalculateBounds();
            if (nouveau) AssetDatabase.CreateAsset(mesh, chemin);
            else EditorUtility.SetDirty(mesh);
            return mesh;
        }
    }

    static Material Charger(string chemin, Shader shader)
    {
        var frais = new Material(shader);
        var m = AssetDatabase.LoadAssetAtPath<Material>(chemin);
        if (m == null) { AssetDatabase.CreateAsset(frais, chemin); return frais; }
        string nom = m.name;
        EditorUtility.CopySerialized(frais, m);      // repart d'un matériau propre (même GUID)
        m.name = nom;
        Object.DestroyImmediate(frais);
        EditorUtility.SetDirty(m);
        return m;
    }

    // ------------------------------------------------------------------ matériaux d'une salle
    static Material Materiau(Mat d, string dossier, Dictionary<string, Texture2D> textures, Communs c, out Categorie cat)
    {
        cat = d.invisible ? Categorie.Invisible : d.additif ? Categorie.Additif : d.transparent ? Categorie.Transparent : Categorie.Opaque;
        bool brillant = d.metal >= 0.3f || d.rugosite < 0.45f;
        Shader sh = cat >= Categorie.Additif ? c.aura : (cat == Categorie.Transparent || brillant) ? c.lit : c.simple;
        string nomFichier = string.Concat(d.nom.Select(ch => Path.GetInvalidFileNameChars().Contains(ch) ? '_' : ch));
        var m = Charger($"{dossier}/{nomFichier}.mat", sh);
        float f = d.emission_force;
        bool emet = f > 0f && d.emission != null && d.emission.Sum() > 0.01f;

        if (cat >= Categorie.Additif)
        {
            Color col = cat == Categorie.Invisible ? Color.black
                : emet ? Lin(d.emission, CompressionEmission(f) * d.alpha) : Lin(d.couleur, d.alpha);
            m.SetColor("_Couleur", Gamma(col));
            m.SetFloat("_Fresnel", d.nom.Contains("Halo") || d.nom.Contains("Aura") || d.nom.Contains("Gaine") || d.nom.Contains("Voile") ? 0.6f : 0.25f);
            return m;
        }

        textures.TryGetValue(d.texture ?? "", out var diff);
        Color baseCol = Lin(d.couleur);
        if (diff == null)                                       // albédo physique : 0,85 au plus
        {
            float mx = Mathf.Max(baseCol.r, baseCol.g, baseCol.b);
            if (mx > 0.85f) baseCol *= 0.85f / mx;
        }
        baseCol.a = d.alpha;
        m.SetColor("_BaseColor", Gamma(baseCol));
        if (diff != null)
        {
            m.SetTexture("_BaseMap", diff);
            m.SetTextureScale("_BaseMap", d.echelle != null && d.echelle.Length >= 2 ? new Vector2(d.echelle[0], d.echelle[1]) : Vector2.one);
        }
        if (sh == c.lit)
        {
            m.SetFloat("_Metallic", d.metal);
            m.SetFloat("_Smoothness", Mathf.Clamp01(1f - d.rugosite));
            // carte de normales : seulement avec les reflets (avec des lightmaps non directionnelles, elle
            // n'agit pas sur l'éclairage précalculé des surfaces mates : on l'économise sur « Simple Lit »)
            if (textures.TryGetValue(d.normale ?? "", out var nor) && nor != null)
            {
                m.SetTexture("_BumpMap", nor);
                m.EnableKeyword("_NORMALMAP");
            }
        }
        else m.SetFloat("_Smoothness", 0.1f);
        if (emet)
        {
            m.SetColor("_EmissionColor", Gamma(Lin(d.emission, CompressionEmission(f))));
            m.EnableKeyword("_EMISSION");
            m.globalIlluminationFlags = MaterialGlobalIlluminationFlags.BakedEmissive;   // éclaire les lightmaps
        }
        else m.globalIlluminationFlags = MaterialGlobalIlluminationFlags.EmissiveIsBlack;
        if (cat == Categorie.Transparent)
        {
            m.SetFloat("_Surface", 1f); m.SetFloat("_Blend", 0f);
            m.SetFloat("_SrcBlend", (float)BlendMode.SrcAlpha); m.SetFloat("_DstBlend", (float)BlendMode.OneMinusSrcAlpha);
            m.SetFloat("_SrcBlendAlpha", (float)BlendMode.One); m.SetFloat("_DstBlendAlpha", (float)BlendMode.OneMinusSrcAlpha);
            m.SetFloat("_ZWrite", 0f);
            m.SetOverrideTag("RenderType", "Transparent");
            m.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
            m.SetShaderPassEnabled("DepthOnly", false);
            m.renderQueue = (int)RenderQueue.Transparent;
        }
        EditorUtility.SetDirty(m);
        return m;
    }

    // ------------------------------------------------------------------ une salle
    static string ConstruireSalle(Def def, Donnees d, Dictionary<string, Texture2D> textures, Communs c, StringBuilder bilan)
    {
        Dossier(def.dossier + "/Materiaux");
        var cats = new Dictionary<Material, Categorie>();
        var parNom = new Dictionary<string, Material>();
        foreach (var md in d.materiaux)
        {
            var m = Materiau(md, def.dossier + "/Materiaux", textures, c, out var cat);
            cats[m] = cat; parNom[md.nom] = m;
        }
        AssetDatabase.SaveAssets();

        // --- import du FBX : matériaux remplacés, UV de lightmap générés, rien d'autre
        var mi = (ModelImporter)AssetImporter.GetAtPath(def.fbx);
        mi.importCameras = false; mi.importLights = false; mi.importVisibility = false;
        mi.importBlendShapes = false; mi.importAnimation = false; mi.animationType = ModelImporterAnimationType.None;
        mi.materialImportMode = ModelImporterMaterialImportMode.ImportStandard;
        mi.materialLocation = ModelImporterMaterialLocation.InPrefab;
        mi.isReadable = false;
        mi.optimizeMeshPolygons = true; mi.optimizeMeshVertices = true; mi.weldVertices = true;
        mi.importNormals = ModelImporterNormals.Import;
        mi.importTangents = ModelImporterTangents.CalculateMikk;
        mi.generateSecondaryUV = true;
        mi.secondaryUVMarginMethod = ModelImporterSecondaryUVMarginMethod.Calculate;
        mi.secondaryUVMinLightmapResolution = 2f;
        mi.secondaryUVMinObjectScale = 1f;
        foreach (var kv in parNom) mi.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material), kv.Key), kv.Value);
        mi.SaveAndReimport();

        // --- scène
        var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        var racine = new GameObject(def.id);
        var salle = racine.AddComponent<SalleVR>();
        var modele = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(def.fbx), scene);
        PrefabUtility.UnpackPrefabInstance(modele, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction);
        modele.transform.SetParent(racine.transform, false);
        modele.name = "Decor";

        // objets cachés au rendu dans Blender, murs invisibles, repères
        var caches = new HashSet<string>(d.caches ?? Array.Empty<string>());
        int murs = 0, retires = 0, nonRemappes = 0, corriges = 0;
        var matsObjets = new Dictionary<string, string[]>();
        foreach (var o in d.objets ?? Array.Empty<Obj>())
            if (o.materiaux != null && o.materiaux.Length > 0) matsObjets[o.nom] = o.materiaux;
        foreach (var t in modele.GetComponentsInChildren<Transform>(true).ToArray())
        {
            if (t == null) continue;
            var r = t.GetComponent<MeshRenderer>();
            if (r == null) continue;
            var mf = t.GetComponent<MeshFilter>();
            if (t.name.Contains("_Collision_"))
            {
                Object.DestroyImmediate(r);
                if (mf != null) t.gameObject.AddComponent<MeshCollider>().sharedMesh = mf.sharedMesh;
                murs++;
                continue;
            }
            var mats = r.sharedMaterials;
            // matériaux perdus à l'import (objets instanciés, maillage partagé) : repris de la liste du JSON
            if (mats.Any(m => m == null || !cats.ContainsKey(m)) && matsObjets.TryGetValue(t.name, out var nomsMats))
            {
                for (int i = 0; i < mats.Length; i++)
                    if ((mats[i] == null || !cats.ContainsKey(mats[i])) && parNom.TryGetValue(nomsMats[Mathf.Min(i, nomsMats.Length - 1)], out var juste))
                        mats[i] = juste;
                r.sharedMaterials = mats;
                corriges++;
            }
            bool invisible = mats.All(m => m == null || (cats.TryGetValue(m, out var k) && k == Categorie.Invisible));
            if (caches.Contains(t.name) || t.name.Contains("_Zone_Jeu_") || t.name.StartsWith("PlayArea") || invisible)
            {
                Object.DestroyImmediate(r);
                if (mf != null) Object.DestroyImmediate(mf);
                retires++;
                continue;
            }
            nonRemappes += mats.Count(m => m == null || !cats.ContainsKey(m));
        }

        // --- zones de jeu (10 x 12,5 m, contiennent l'aire physique de 10 x 12 m)
        var zonesGo = new GameObject("Zones_de_jeu").transform;
        zonesGo.SetParent(racine.transform, false);
        var zones = new List<ZoneJeu>();
        var ignorees = new List<string>();
        foreach (var z in d.zones ?? Array.Empty<Zone>())
        {
            float tx = z.taille[0], ty = z.taille[1], rot = z.rot_z * Mathf.Rad2Deg;
            if (tx > ty) { (tx, ty) = (ty, tx); rot += 90f; }
            if (tx < 9.9f || ty < 11.9f) { ignorees.Add($"{z.nom} ({z.taille[0]:0.#} x {z.taille[1]:0.#} m, plus petite que l'aire de 10 x 12 m)"); continue; }
            var go = new GameObject("Zone_" + z.nom);
            go.transform.SetParent(zonesGo, false);
            go.transform.SetPositionAndRotation(B2U(z.centre[0], z.centre[1], z.sol), Quaternion.Euler(0f, 180f - rot, 0f));
            var zj = go.AddComponent<ZoneJeu>();
            zj.taille = new Vector2(tx, ty);
            zones.Add(zj);
        }
        if (zones.Count == 0) throw new Exception("aucune zone de jeu de 10 x 12 m");
        salle.zones = zones.ToArray();

        // départ (test sur PC) : repère « Spawn » / « PlayerStart » dans la première zone
        var spawn = (d.reperes ?? Array.Empty<Rep>()).FirstOrDefault(r => r.nom.Contains("Spawn") || r.nom.Contains("PlayerStart"));
        if (spawn != null)
        {
            var lpDepart = zones[0].transform.InverseTransformPoint(B2U(spawn.pos));
            salle.departLocal = new Vector3(lpDepart.x, 0f, lpDepart.z);
        }

        // --- dalles : passage à la zone suivante, sortie vers la salle suivante
        var dalles = new GameObject("Dalles").transform;
        dalles.SetParent(racine.transform, false);
        Vector3? sortieLocale = null;
        if (d.sortie != null && d.sortie.pos != null && d.sortie.pos.Length >= 3)
        {
            Vector3 p = B2U(d.sortie.pos);
            var derniere = zones[zones.Count - 1].transform;
            sortieLocale = derniere.InverseTransformPoint(p);
            var dz = zones[zones.Count - 1];
            if (Mathf.Abs(sortieLocale.Value.x) > dz.taille.x / 2f || Mathf.Abs(sortieLocale.Value.z) > dz.taille.y / 2f)
                Debug.LogWarning($"[SallesVR] {def.id} : la sortie n'est pas dans la dernière zone de jeu");
            Dalle(c, dalles, "Dalle_Sortie_vers_salle_suivante", p, derniere.rotation, d.sortie.rayon > 0f ? d.sortie.rayon : 1f,
                  c.dalleSortie, ActionDalle.SalleSuivante, 0);
        }
        for (int k = 0; k < zones.Count - 1; k++)
        {
            var local = new Vector3(0f, 0f, -2.65f);
            if (k + 1 == zones.Count - 1 && sortieLocale.HasValue && Vector3.Distance(Plat(sortieLocale.Value), local) < 2.5f) local.z = 2.65f;
            var zt = zones[k].transform;
            Dalle(c, dalles, $"Dalle_{zones[k].name}_vers_{zones[k + 1].name}", zt.TransformPoint(local), zt.rotation, 0.75f,
                  c.dalleZone, ActionDalle.ZoneSuivante, k + 1);
        }

        // --- rendus : statiques, lightmaps (moins de texels au loin), ombres
        var rendus = modele.GetComponentsInChildren<MeshRenderer>(true);
        Bounds bornes = new Bounds(zones[0].transform.position, Vector3.zero);
        var lightmappes = new List<(MeshRenderer r, double aire, float echelle)>();
        foreach (var r in rendus)
        {
            bornes.Encapsulate(r.bounds);
            var mats = r.sharedMaterials;
            bool opaque = mats.Any(m => m != null && cats.TryGetValue(m, out var k) && k == Categorie.Opaque)
                          || mats.Any(m => m != null && !cats.ContainsKey(m));
            bool additif = !opaque && mats.All(m => m == null || (cats.TryGetValue(m, out var k) && k >= Categorie.Additif));
            float dist = zones.Min(z => Mathf.Sqrt(r.bounds.SqrDistance(z.transform.position + Vector3.up * 1.5f))) - 8f;
            if (opaque)
            {
                GameObjectUtility.SetStaticEditorFlags(r.gameObject, StaticEditorFlags.ContributeGI | StaticEditorFlags.OccluderStatic |
                    StaticEditorFlags.OccludeeStatic | StaticEditorFlags.BatchingStatic | StaticEditorFlags.ReflectionProbeStatic);
                r.receiveGI = ReceiveGI.Lightmaps;
                r.shadowCastingMode = ShadowCastingMode.On;
                float echelle = dist <= 15f ? 1f : dist <= 50f ? 0.5f : dist <= 150f ? 0.25f : 0.1f;
                lightmappes.Add((r, Aire(r), echelle));
            }
            else
            {
                GameObjectUtility.SetStaticEditorFlags(r.gameObject, StaticEditorFlags.OccludeeStatic | StaticEditorFlags.BatchingStatic);
                r.shadowCastingMode = ShadowCastingMode.Off;
                r.receiveShadows = false;
                r.lightProbeUsage = additif ? LightProbeUsage.Off : LightProbeUsage.BlendProbes;
                r.reflectionProbeUsage = additif ? ReflectionProbeUsage.Off : ReflectionProbeUsage.BlendProbes;
            }
        }
        // Densité des lightmaps : la plus forte (8 texels/m au plus) qui tient dans le budget, un objet ne prenant
        // jamais plus de 20 % de la place (sinon un sol lunaire de plusieurs km² rend tout le reste flou).
        float texels = 8f;
        float Plafond(double a, float T) => (float)Math.Sqrt(0.2 * TexelsLightmapBudget / Math.Max(a * T * T, 1e-6));
        for (int essai = 0; essai < 60; essai++)
        {
            double total = 0;
            foreach (var e in lightmappes) { float s = Mathf.Min(e.echelle, Plafond(e.aire, texels)); total += e.aire * s * s * texels * texels; }
            if (total <= TexelsLightmapBudget || texels <= 0.5f) break;
            texels = Mathf.Max(texels * 0.92f, 0.5f);
        }
        int plafonnes = 0;
        foreach (var e in lightmappes)
        {
            float s = Mathf.Min(e.echelle, Plafond(e.aire, texels));
            if (s < e.echelle) plafonnes++;
            e.r.scaleInLightmap = Mathf.Max(s, 0.001f);
        }
        float vue = 0f;
        foreach (var z in zones)
            for (int i = 0; i < 8; i++)
            {
                var coin = new Vector3((i & 1) == 0 ? bornes.min.x : bornes.max.x, (i & 2) == 0 ? bornes.min.y : bornes.max.y, (i & 4) == 0 ? bornes.min.z : bornes.max.z);
                vue = Mathf.Max(vue, Vector3.Distance(coin, z.transform.position));
            }
        salle.distanceVue = Mathf.Clamp(vue * 1.02f, 60f, 3000f);

        // --- lumières : 2 temps réel au plus (marquées dans Blender), toutes les autres précalculées
        var lumGo = new GameObject("Lumieres").transform;
        lumGo.SetParent(racine.transform, false);
        var lums = (d.lumieres ?? Array.Empty<Lum>()).Where(l => l.energie > 0f).ToList();
        var tempsReel = new HashSet<Lum>(lums.Where(l => l.temps_reel).OrderByDescending(l => l.energie).Take(2));
        int nbTempsReel = 0, nbPrecalc = 0;
        foreach (var l in lums)
        {
            Lumiere(l, lumGo, tempsReel.Contains(l));
            if (tempsReel.Contains(l)) nbTempsReel++; else nbPrecalc++;
        }
        if (lums.Count == 0)            // salle sans lumière (glTF) : un soleil précalculé
        {
            var go = new GameObject("Soleil_par_defaut");
            go.transform.SetParent(lumGo, false);
            go.transform.rotation = Quaternion.Euler(42f, 150f, 0f);
            var li = go.AddComponent<Light>();
            li.type = LightType.Directional; li.color = new Color(1f, 0.95f, 0.86f); li.intensity = 1.3f;
            li.shadows = LightShadows.Soft; li.shadowAngle = 1.5f;
            li.lightmapBakeType = LightmapBakeType.Baked;
            nbPrecalc++;
        }

        // --- sondes de réflexion (précalculées, projection en boîte)
        var sondesGo = new GameObject("Sondes_reflexion").transform;
        sondesGo.SetParent(racine.transform, false);
        var sondes = d.sondes ?? Array.Empty<Sonde>();
        if (sondes.Length > 0)
            foreach (var s in sondes)
            {
                Vector3 taille = s.taille != null && s.taille.Length >= 3 ? new Vector3(s.taille[0], s.taille[2], s.taille[1]) : new Vector3(16f, 8f, 16f);
                CreerSonde(sondesGo, s.nom, B2U(s.pos), taille, salle.distanceVue);
            }
        else
            foreach (var z in zones)
            {
                bool tourne = Mathf.Abs(Mathf.Sin(z.transform.eulerAngles.y * Mathf.Deg2Rad)) > 0.7f;
                var taille = tourne ? new Vector3(z.taille.y + 2f, 6f, z.taille.x + 2f) : new Vector3(z.taille.x + 2f, 6f, z.taille.y + 2f);
                CreerSonde(sondesGo, "Sonde_" + z.name, z.transform.position + Vector3.up * 1.6f, taille, salle.distanceVue);
            }

        // --- light probes : celles de Blender, sinon une grille de 2,5 m dans chaque zone (3 hauteurs)
        var lpGo = new GameObject("Light_probes");
        lpGo.transform.SetParent(racine.transform, false);
        var pos = new List<Vector3>();
        var lp = d.light_probes ?? Array.Empty<float>();
        for (int i = 0; i + 2 < lp.Length; i += 3) pos.Add(B2U(lp[i], lp[i + 1], lp[i + 2]));
        if (pos.Count == 0)
            foreach (var z in zones)
                for (float x = -z.taille.x / 2f; x <= z.taille.x / 2f + 0.01f; x += 2.5f)
                    for (float y = -z.taille.y / 2f; y <= z.taille.y / 2f + 0.01f; y += 2.5f)
                        foreach (float h in new[] { 0.4f, 1.5f, 2.8f })
                            pos.Add(z.transform.TransformPoint(new Vector3(x, h, y)));
        lpGo.AddComponent<LightProbeGroup>().probePositions = pos.ToArray();

        // --- ciel, lumière ambiante, brouillard
        var ciel = Charger(def.dossier + "/Materiaux/_Ciel.mat", c.ciel);
        var arrets = d.monde != null && d.monde.ciel != null && d.monde.ciel.Length > 0
            ? d.monde.ciel.OrderBy(a => a.pos).Take(4).ToList()
            : new List<Arret> { new Arret { pos = 0.45f, couleur = new[] { 0.35f, 0.33f, 0.3f } },
                                new Arret { pos = 0.5f, couleur = new[] { 0.75f, 0.8f, 0.88f } },
                                new Arret { pos = 0.8f, couleur = new[] { 0.3f, 0.45f, 0.75f } } };
        while (arrets.Count < 4) arrets.Add(new Arret { pos = 1f, couleur = arrets[arrets.Count - 1].couleur });
        for (int i = 0; i < 4; i++) ciel.SetColor("_Couleur" + i, Gamma(Lin(arrets[i].couleur)));
        ciel.SetVector("_Positions", new Vector4(arrets[0].pos, arrets[1].pos, arrets[2].pos, arrets[3].pos));
        float force = d.monde != null && d.monde.force > 0f ? d.monde.force : 1f;
        ciel.SetFloat("_Force", force);
        ciel.SetFloat("_Etoiles", d.monde != null && d.monde.etoiles ? 1f : 0f);
        EditorUtility.SetDirty(ciel);
        RenderSettings.skybox = ciel;
        RenderSettings.ambientMode = AmbientMode.Skybox;
        RenderSettings.ambientIntensity = 1f;
        RenderSettings.defaultReflectionMode = DefaultReflectionMode.Skybox;
        RenderSettings.defaultReflectionResolution = 64;
        RenderSettings.reflectionBounces = 1;
        RenderSettings.fog = def.brouillard > 0f;
        RenderSettings.fogMode = FogMode.ExponentialSquared;
        RenderSettings.fogDensity = def.brouillard;
        RenderSettings.fogColor = Gamma(Horizon(arrets) * force);

        // --- précalcul : réglages de la salle (asset .lighting)
        var ls = AssetDatabase.LoadAssetAtPath<LightingSettings>($"{def.dossier}/Eclairage_{def.id}.lighting");
        if (ls == null) { ls = new LightingSettings { name = "Eclairage_" + def.id }; AssetDatabase.CreateAsset(ls, $"{def.dossier}/Eclairage_{def.id}.lighting"); }
        ls.bakedGI = true;
        ls.realtimeGI = false;
        ls.lightmapper = LightingSettings.Lightmapper.ProgressiveCPU;   // le GPU fait planter ce PC (voir rendu_cpu.py)
        ls.mixedBakeMode = MixedLightingMode.Subtractive;
        ls.lightmapResolution = texels;
        ls.lightmapPadding = 2;
        ls.lightmapMaxSize = 2048;
        ls.directionalityMode = LightmapsMode.NonDirectional;
        ls.lightmapCompression = LightmapCompression.NormalQuality;
        ls.ao = true; ls.aoMaxDistance = 1f; ls.aoExponentDirect = 0f; ls.aoExponentIndirect = 1f;
        ls.directSampleCount = 32; ls.indirectSampleCount = 256; ls.environmentSampleCount = 256;
        ls.maxBounces = 2;
        ls.filteringMode = LightingSettings.FilterMode.Auto;
        EditorUtility.SetDirty(ls);
        Lightmapping.lightingSettings = ls;

        // --- vérification du repère Blender -> Unity : sol mesuré au centre de chaque zone
        var mesures = MesurerSols(modele, zones);

        string chemin = $"{DossierScenes}/{def.id}.unity";
        EditorSceneManager.SaveScene(scene, chemin);

        // --- bilan
        var actifs = racine.GetComponentsInChildren<MeshRenderer>(true).Where(r => r.enabled && r.gameObject.activeInHierarchy).ToList();
        long tris = 0; int appels = 0;
        foreach (var r in actifs)
        {
            var mesh = MeshDe(r);
            if (mesh == null) continue;
            for (int s = 0; s < mesh.subMeshCount; s++) tris += mesh.GetIndexCount(s) / 3;
            appels += mesh.subMeshCount;
        }
        int nbMats = actifs.SelectMany(r => r.sharedMaterials).Where(m => m != null).Distinct().Count();
        bilan.AppendLine($"\n== {def.id}  ({chemin})");
        bilan.AppendLine($"  triangles affichés : {tris} {(tris <= BudgetTriangles ? "OK" : "DÉPASSE LE BUDGET")} (Blender : {d.triangles})");
        bilan.AppendLine($"  objets rendus : {actifs.Count}, appels de rendu avant regroupement statique : {appels}, matériaux : {nbMats}");
        bilan.AppendLine($"  lumières : {nbTempsReel} temps réel ({string.Join(", ", tempsReel.Select(l => l.nom))}), {nbPrecalc} précalculées");
        bilan.AppendLine($"  sondes de réflexion : {sondesGo.childCount}, light probes : {pos.Count}, lightmaps : {texels:0.##} texels/m ({plafonnes} très grands objets à résolution réduite), distance de vue {salle.distanceVue:0} m");
        bilan.AppendLine($"  zones de jeu : {string.Join(" -> ", zones.Select(z => z.name))}{(ignorees.Count > 0 ? "  | ignorées : " + string.Join(", ", ignorees) : "")}");
        bilan.AppendLine($"  sols mesurés : {mesures}");
        bilan.AppendLine($"  murs invisibles : {murs}, objets masqués : {retires}, matériaux réattribués : {corriges}{(nonRemappes > 0 ? $", emplacements de matériau non remplacés : {nonRemappes}" : "")}");
        return chemin;
    }

    static Vector3 Plat(Vector3 v) => new Vector3(v.x, 0f, v.z);
    static Mesh MeshDe(Component c) => c.TryGetComponent(out MeshFilter mf) ? mf.sharedMesh : null;

    static Color Horizon(List<Arret> a)
    {
        float t = 0.5f;
        Color c = Lin(a[0].couleur);
        for (int i = 0; i < 3; i++)
            c = Color.Lerp(c, Lin(a[i + 1].couleur), Mathf.Clamp01((t - a[i].pos) / Mathf.Max(a[i + 1].pos - a[i].pos, 1e-4f)));
        return c;
    }

    static double Aire(MeshRenderer r)
    {
        var mesh = MeshDe(r);
        if (mesh == null) return 0;
        var v = mesh.vertices; var t = mesh.triangles; var m = r.transform.localToWorldMatrix;
        for (int i = 0; i < v.Length; i++) v[i] = m.MultiplyPoint3x4(v[i]);
        double a = 0;
        for (int i = 0; i + 2 < t.Length; i += 3) a += Vector3.Cross(v[t[i + 1]] - v[t[i]], v[t[i + 2]] - v[t[i]]).magnitude * 0.5;
        return a;
    }

    static void Dalle(Communs c, Transform parent, string nom, Vector3 p, Quaternion rot, float rayon, Material mat, ActionDalle action, int zone)
    {
        var go = new GameObject(nom, typeof(MeshFilter), typeof(MeshRenderer));
        go.transform.SetParent(parent, false);
        go.transform.SetPositionAndRotation(p + Vector3.up * 0.015f, rot);
        go.transform.localScale = Vector3.one * (rayon / 0.75f);
        go.GetComponent<MeshFilter>().sharedMesh = c.dalle;
        var r = go.GetComponent<MeshRenderer>();
        r.sharedMaterial = mat;
        r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false;
        r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off;
        var dec = go.AddComponent<DeclencheurSol>();
        dec.action = action; dec.zoneCible = zone; dec.rayon = rayon; dec.visuel = r;
    }

    static void Lumiere(Lum l, Transform parent, bool tempsReel)
    {
        var go = new GameObject(l.nom);
        go.transform.SetParent(parent, false);
        go.transform.position = B2U(l.pos);
        Vector3 dir = B2U(l.dir), haut = B2U(l.haut);
        if (dir.sqrMagnitude > 1e-6f) go.transform.rotation = Quaternion.LookRotation(dir, haut.sqrMagnitude > 1e-6f ? haut : Vector3.up);
        var li = go.AddComponent<Light>();
        li.color = Gamma(Lin(l.couleur));
        li.bounceIntensity = 1f;
        // Conversion des puissances Blender (W, W/m²) vers Unity (Lambert sans 1/π, atténuation en 1/d²)
        float I = l.energie / (4f * Mathf.PI * Mathf.PI);
        switch (l.type)
        {
            case "SUN":
                li.type = LightType.Directional;
                li.intensity = l.energie / Mathf.PI * 0.8f;
                li.shadowAngle = Mathf.Clamp(l.angle, 0f, 20f);
                break;
            case "SPOT":
                li.type = LightType.Spot;
                li.intensity = I;
                li.spotAngle = Mathf.Clamp(l.cone, 1f, 179f);
                li.innerSpotAngle = li.spotAngle * (1f - Mathf.Clamp01(l.fondu));
                li.range = Mathf.Clamp(10f * Mathf.Sqrt(I), 3f, 200f);
                li.shadowRadius = l.rayon;
                break;
            case "AREA" when !tempsReel:          // les lumières de surface n'existent qu'en précalculé
                li.type = LightType.Rectangle;
                float sx = l.taille != null && l.taille.Length > 0 ? Mathf.Max(l.taille[0], 0.01f) : 1f;
                float sy = l.taille != null && l.taille.Length > 1 ? Mathf.Max(l.taille[1], 0.01f) : sx;
                li.areaSize = new Vector2(sx, sy);
                li.intensity = l.energie / (Mathf.PI * Mathf.PI * sx * sy);
                li.range = Mathf.Clamp(10f * Mathf.Sqrt(I), 3f, 200f);
                break;
            default:
                li.type = LightType.Point;
                li.intensity = I;
                li.range = Mathf.Clamp(10f * Mathf.Sqrt(I), 3f, 200f);
                li.shadowRadius = l.rayon;
                break;
        }
        if (tempsReel)
        {
            li.lightmapBakeType = LightmapBakeType.Realtime;
            li.shadows = LightShadows.None;                 // ombres temps réel : trop chères sur Quest
        }
        else
        {
            li.lightmapBakeType = LightmapBakeType.Baked;
            li.shadows = l.ombre ? LightShadows.Soft : LightShadows.None;
        }
    }

    static void CreerSonde(Transform parent, string nom, Vector3 p, Vector3 taille, float loin)
    {
        var go = new GameObject(nom);
        go.transform.SetParent(parent, false);
        go.transform.position = p;
        var rp = go.AddComponent<ReflectionProbe>();
        rp.mode = ReflectionProbeMode.Baked;
        rp.resolution = 128;
        rp.hdr = false;
        rp.boxProjection = true;
        rp.size = taille;
        rp.nearClipPlane = 0.3f;
        rp.farClipPlane = Mathf.Min(loin, 1000f);
        rp.clearFlags = ReflectionProbeClearFlags.Skybox;
    }

    static string MesurerSols(GameObject modele, List<ZoneJeu> zones)
    {
        var temp = new List<MeshCollider>();
        foreach (var mf in modele.GetComponentsInChildren<MeshFilter>(true))
            if (mf.sharedMesh != null && mf.GetComponent<MeshRenderer>() != null && mf.GetComponent<Collider>() == null)
                temp.Add(mf.gameObject.AddComponent<MeshCollider>());
        Physics.SyncTransforms();
        var res = new List<string>();
        foreach (var z in zones)
        {
            Vector3 c = z.transform.position;
            float ecartMax = 0f; int trouves = 0, total = 0;
            var gene = new HashSet<string>();
            // grille de 1 m sur l'aire physique de 10 x 12 m : sol plat (± 15 cm) et rien jusqu'à 2,2 m
            for (float x = -4.5f; x <= 4.51f; x += 1f)
                for (float y = -5.5f; y <= 5.51f; y += 1f)
                {
                    total++;
                    Vector3 p = z.transform.TransformPoint(new Vector3(x, 0f, y)) + Vector3.up * 2.2f;
                    if (!Physics.Raycast(p, Vector3.down, out var hit, 6f, ~0, QueryTriggerInteraction.Ignore) || !(hit.collider is MeshCollider)) continue;
                    trouves++;
                    float e = Mathf.Abs(hit.point.y - c.y);
                    ecartMax = Mathf.Max(ecartMax, e);
                    if (e > 0.15f) gene.Add($"{hit.collider.name} ({local(z, hit.point)})");
                }
            res.Add($"{z.name} {(trouves == total && gene.Count == 0 ? "OK" : "À VÉRIFIER")} ({trouves}/{total} points touchés, écart max {ecartMax:0.00} m" +
                    $"{(gene.Count > 0 ? ", gênent : " + string.Join(", ", gene.Take(6)) : "")})");
        }
        foreach (var mc in temp) Object.DestroyImmediate(mc);
        return string.Join(" ; ", res);

        static string local(ZoneJeu z, Vector3 p)
        {
            var l = z.transform.InverseTransformPoint(p);
            return $"x {l.x:0.#} m, z {l.z:0.#} m, h {l.y:0.##} m";
        }
    }

    // ------------------------------------------------------------------ scène « Jeu »
    static void ConstruireJeu(Communs c, List<string> scenes)
    {
        var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        RenderSettings.skybox = null;
        RenderSettings.ambientMode = AmbientMode.Flat;
        RenderSettings.ambientLight = Color.black;

        var gestion = new GameObject("GestionSalles").AddComponent<GestionSalles>();
        var rig = new GameObject("Rig_Joueur");          // origine du suivi = centre de l'aire de jeu, au sol
        var tete = new GameObject("Tete", typeof(Camera), typeof(AudioListener), typeof(CameraBureau));
        tete.tag = "MainCamera";
        tete.transform.SetParent(rig.transform, false);
        tete.transform.localPosition = new Vector3(0f, 1.7f, 0f);
        var cam = tete.GetComponent<Camera>();
        cam.nearClipPlane = 0.05f;
        cam.farClipPlane = 300f;
        cam.clearFlags = CameraClearFlags.Skybox;
        cam.allowHDR = false;
        cam.allowMSAA = true;
        var donnees = cam.GetUniversalAdditionalCameraData();
        donnees.renderPostProcessing = false;
        donnees.antialiasing = AntialiasingMode.None;
        donnees.renderShadows = false;
        donnees.requiresDepthOption = CameraOverrideOption.Off;
        donnees.requiresColorOption = CameraOverrideOption.Off;

        var fonduGo = new GameObject("Fondu", typeof(MeshFilter), typeof(MeshRenderer), typeof(FonduEcran));
        fonduGo.transform.SetParent(tete.transform, false);
        fonduGo.transform.localPosition = new Vector3(0f, 0f, 0.12f);
        var mr = fonduGo.GetComponent<MeshRenderer>();
        mr.sharedMaterial = c.matFondu;
        mr.shadowCastingMode = ShadowCastingMode.Off; mr.receiveShadows = false;
        mr.lightProbeUsage = LightProbeUsage.Off; mr.reflectionProbeUsage = ReflectionProbeUsage.Off;

        gestion.salles = scenes.Select(Path.GetFileNameWithoutExtension).ToArray();
        gestion.rig = rig.transform;
        gestion.tete = tete.transform;
        gestion.fondu = fonduGo.GetComponent<FonduEcran>();
        EditorSceneManager.SaveScene(scene, SceneJeu);

        // Build Settings : Jeu d'abord (scène de démarrage), puis les salles ; les autres scènes restent, désactivées
        var liste = new List<EditorBuildSettingsScene> { new EditorBuildSettingsScene(SceneJeu, true) };
        liste.AddRange(scenes.Select(s => new EditorBuildSettingsScene(s, true)));
        foreach (var s in EditorBuildSettings.scenes)
            if (!liste.Any(x => x.path == s.path) && !Anciens.Contains(s.path) && File.Exists(s.path))
                liste.Add(new EditorBuildSettingsScene(s.path, false));
        EditorBuildSettings.scenes = liste.ToArray();
    }

    // ------------------------------------------------------------------ précalcul de l'éclairage
    [MenuItem("VR/Salles VR/2. Bilan Quest de la scène ouverte", priority = 2)]
    public static void BilanSceneOuverte()
    {
        var rendus = Object.FindObjectsByType<MeshRenderer>(FindObjectsInactive.Exclude, FindObjectsSortMode.None).Where(r => r.enabled).ToList();
        long tris = 0; int appels = 0;
        foreach (var r in rendus)
        {
            var mesh = MeshDe(r);
            if (mesh == null) continue;
            for (int s = 0; s < mesh.subMeshCount; s++) tris += mesh.GetIndexCount(s) / 3;
            appels += mesh.subMeshCount;
        }
        var lights = Object.FindObjectsByType<Light>(FindObjectsSortMode.None);
        int tr = lights.Count(l => l.lightmapBakeType != LightmapBakeType.Baked);
        Debug.Log($"[SallesVR] {SceneManager.GetActiveScene().name} : {tris} triangles ({(tris <= BudgetTriangles ? "OK" : "DÉPASSE")} {BudgetTriangles}), " +
                  $"{rendus.Count} objets, {appels} appels de rendu avant regroupement, {tr} lumières temps réel / {lights.Length}, " +
                  $"lightmaps : {LightmapSettings.lightmaps.Length}");
    }

    [MenuItem("VR/Salles VR/3. Précalculer l'éclairage de toutes les salles", priority = 3)]
    public static void PrecalculerTout()
    {
        if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
        var file = Salles.Select(s => $"{DossierScenes}/{s.id}.unity").Where(File.Exists);
        SessionState.SetString(CleFile, string.Join("|", file));
        PrecalculSuivant();
    }

    [MenuItem("VR/Salles VR/Précalculer l'éclairage de la salle ouverte", priority = 4)]
    public static void PrecalculerOuverte()
    {
        if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
        SessionState.SetString(CleFile, SceneManager.GetActiveScene().path);
        PrecalculSuivant();
    }

    static void PrecalculSuivant()
    {
        var file = SessionState.GetString(CleFile, "").Split(new[] { '|' }, StringSplitOptions.RemoveEmptyEntries).ToList();
        if (file.Count == 0)
        {
            SessionState.EraseString(CleFile);
            Lightmapping.bakeCompleted -= PrecalculTermine;
            if (File.Exists(SceneJeu)) EditorSceneManager.OpenScene(SceneJeu, OpenSceneMode.Single);
            Debug.Log("[SallesVR] PRECALCUL_TERMINE (toutes les salles)");
            return;
        }
        var scene = EditorSceneManager.OpenScene(file[0], OpenSceneMode.Single);
        StaticOcclusionCulling.smallestOccluder = 2f;
        StaticOcclusionCulling.smallestHole = 0.25f;
        StaticOcclusionCulling.backfaceThreshold = 100f;
        StaticOcclusionCulling.Compute();
        Lightmapping.bakeCompleted -= PrecalculTermine;
        Lightmapping.bakeCompleted += PrecalculTermine;
        Debug.Log($"[SallesVR] Précalcul de {scene.name}…");
        if (!Lightmapping.BakeAsync())
        {
            Debug.LogError($"[SallesVR] Précalcul impossible pour {scene.name}");
            Lightmapping.bakeCompleted -= PrecalculTermine;
            SessionState.SetString(CleFile, string.Join("|", file.Skip(1)));
            EditorApplication.delayCall += PrecalculSuivant;
        }
    }

    static void PrecalculTermine()
    {
        Lightmapping.bakeCompleted -= PrecalculTermine;
        var scene = SceneManager.GetActiveScene();
        EditorSceneManager.SaveScene(scene);
        Debug.Log($"[SallesVR] {scene.name} précalculée : {LightmapSettings.lightmaps.Length} lightmaps");
        BilanSceneOuverte();
        var file = SessionState.GetString(CleFile, "").Split(new[] { '|' }, StringSplitOptions.RemoveEmptyEntries).ToList();
        file.Remove(scene.path);
        SessionState.SetString(CleFile, string.Join("|", file));
        EditorApplication.delayCall += PrecalculSuivant;
    }

    static void Dossier(string chemin)
    {
        if (AssetDatabase.IsValidFolder(chemin)) return;
        string parent = Path.GetDirectoryName(chemin).Replace('\\', '/');
        Dossier(parent);
        AssetDatabase.CreateFolder(parent, Path.GetFileName(chemin));
    }
}
