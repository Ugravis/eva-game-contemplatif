using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.XR;
using UnityEngine.Rendering;
using UnityEngine.SceneManagement;
using Unity.XR.CoreUtils;

namespace Eva.Outils
{
    /// <summary>
    /// Construit les scenes a partir des exports Blender (scenes/_commun/scripts/export_unity.py).
    /// Seule la racine « _Genere » est refaite : ce qui est ajoute a la main a cote est conserve.
    /// </summary>
    public static partial class ConstruireScenes
    {
        const string R = "Assets/EVA/", Racine = "_Genere";
        const string PrefabJoueur = R + "Prefabs/Joueur.prefab";

        // ------------------------------------------------------------ Donnees lues dans le JSON
        [Serializable] class Donnees { public string prefixe; public Repere[] reperes; public Cam[] cameras; public Lum[] lumieres; public Mat[] materiaux; public Obj[] objets; public Ciel ciel; public Pose porte; }
        [Serializable] class Repere { public string nom; public float[] pos, avant; }
        [Serializable] class Cam { public string nom; public float[] pos, avant, haut; public float fov, loin; }
        [Serializable] class Lum { public string nom, type; public float[] pos, avant, haut, couleur, taille; public float energie, angle, fondu; public int zone; }
        [Serializable] class Mat { public string nom, @base, normale, emission, alpha; public float rugosite, metal, relief, force; public float[] couleurBase, couleurEmission; public bool teinte, teinteEmission, rai; }
        [Serializable] class Obj { public string nom; public int zone, tris; public bool mobile; public float[] pivot, axe, avant, min, max; }
        [Serializable] class Ciel { public string image; public Fond[] fonds; }
        [Serializable] class Fond { public float[] couleur; public float force; public bool image; }
        [Serializable] class Pose { public float[] pos, avant, haut; }

        class Dalle { public string repere, scene; public int de, vers; public float rayon; }
        class Plan { public string pre, scene, retour; public Vector2 depart; public Dalle[] dalles; public float gainAppoint = 1; }

        public const string S1 = "S1_TempleTerre", S2 = "S2_Cite", S3 = "S3_Lune", S4 = "S4_TempleAir", FinRentrer = "S5_FinRentrer", FinRester = "S5_FinRester";
        public static readonly string[] Toutes = { S1, S2, S3, S4, FinRentrer, FinRester };
        const float Mineur = .7f, Majeur = .85f;

        static readonly Plan[] Plans =
        {
            new Plan { pre = "S1", scene = S1, gainAppoint = 1f, depart = new Vector2(0, -6.1f), dalles = new[] {
                new Dalle { repere = "S1_Declencheur_TP_Entree", de = 0, vers = 1, rayon = Mineur },
                new Dalle { repere = "S1_Arrivee_Interieur", de = 1, vers = 0, rayon = Mineur },
                new Dalle { repere = "S1_Declencheur_TP_Sortie_Scene2", de = 1, scene = S2, rayon = Majeur } } },
            new Plan { pre = "S2", scene = S2, depart = new Vector2(-2.4f, -4.9f), dalles = new[] {
                new Dalle { repere = "S2_Declencheur_TP_Balcon", de = 0, vers = 1, rayon = Mineur },
                new Dalle { repere = "S2_Arrivee_Place", de = 1, vers = 0, rayon = Mineur },
                new Dalle { repere = "S2_Declencheur_TP_Sortie_Scene3", de = 1, scene = S3, rayon = Majeur } } },
            new Plan { pre = "S3", scene = S3, depart = new Vector2(2.3f, -4.9f), dalles = new[] {
                new Dalle { repere = "S3_Declencheur_TP_Esplanade", de = 0, vers = 1, rayon = Mineur },
                new Dalle { repere = "S3_Arrivee_Salle", de = 1, vers = 0, rayon = Mineur },
                new Dalle { repere = "S3_Declencheur_TP_Sortie_Scene4", de = 1, scene = S4, rayon = Majeur } } },
            new Plan { pre = "S4", scene = S4, depart = new Vector2(2.4f, -4.9f), dalles = new[] {
                new Dalle { repere = "S4_Declencheur_TP_Promontoire", de = 0, vers = 1, rayon = Mineur },
                new Dalle { repere = "S4_Arrivee_Temple", de = 1, vers = 0, rayon = Mineur },
                new Dalle { repere = "S4_Declencheur_Fin_Rentrer", de = 1, scene = FinRentrer, rayon = Majeur },
                new Dalle { repere = "S4_Declencheur_Fin_Rester", de = 1, scene = FinRester, rayon = Majeur } } },
        };

        // ------------------------------------------------------------ Menus
        [MenuItem("EVA/Reconstruire toutes les scenes", false, 20)]
        public static void Tout()
        {
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            Construire(Toutes);
        }

        public static void Construire(params string[] noms)
        {
            foreach (var d in new[] { "Materiaux", "Prefabs", "Scenes", "Maillages" }) Directory.CreateDirectory(R + d);
            AssetDatabase.Refresh();
            CreerJoueur(); ConstruireNarration.Joueur_();
            foreach (var p in Plans) if (noms.Contains(p.scene)) Scene(p);
            if (noms.Contains(FinRentrer)) Retour(); if (noms.Contains(FinRester)) Aube();
            EditorBuildSettings.scenes = Toutes.Select(s => new EditorBuildSettingsScene(Chemin(s), true)).ToArray();
            AssetDatabase.SaveAssets();
        }

        public static string Chemin(string scene) => R + "Scenes/" + scene + ".unity";

        // ------------------------------------------------------------ Outils
        static Vector3 V(float[] a) => new Vector3(a[0], a[1], a[2]);
        static Color C(float[] a, float k = 1) => new Color(a[0] * k, a[1] * k, a[2] * k, 1);   // valeurs lineaires
        static Texture2D Tex(string f, string d = "Textures/") => string.IsNullOrEmpty(f) ? null : AssetDatabase.LoadAssetAtPath<Texture2D>(R + d + f);

        static T Actif<T>(string chemin, Func<T> creer) where T : UnityEngine.Object
        {
            var a = AssetDatabase.LoadAssetAtPath<T>(chemin);
            if (a) return a;
            a = creer(); AssetDatabase.CreateAsset(a, chemin); return a;
        }

        static Material MatLueur(string nom, Color c, bool additif, bool sommet, int file = 3000, bool devant = false)
        {
            var m = Actif(R + "Materiaux/" + nom + ".mat", () => new Material(Shader.Find("EVA/Lueur")));
            m.shader = Shader.Find("EVA/Lueur");
            m.SetColor("_Couleur", c);      // propriete HDR : valeur lineaire, sans conversion
            m.SetFloat("_AlphaSommet", sommet ? 1 : 0);
            m.SetFloat("_Melange", additif ? 1 : 10); m.SetFloat("_ZTest", devant ? 8 : 4);
            m.renderQueue = file; EditorUtility.SetDirty(m); return m;
        }

        static GameObject Vide(string nom, Transform parent, Vector3 pos = default, Quaternion? rot = null)
        {
            var g = new GameObject(nom); g.transform.SetParent(parent, false);
            g.transform.SetPositionAndRotation(pos, rot ?? Quaternion.identity); return g;
        }

        // ------------------------------------------------------------ Materiaux
        static Dictionary<string, Material> Materiaux(Donnees d)
        {
            var r = new Dictionary<string, Material>();
            foreach (var x in d.materiaux)
            {
                if (x.rai) { r[x.nom] = MatLueur(x.nom, C(x.couleurEmission, x.force), false, true); continue; }
                var m = Actif(R + "Materiaux/" + x.nom + ".mat", () => new Material(Shader.Find("EVA/Decor")));
                m.shader = Shader.Find("EVA/Decor");
                bool plats = x.nom.Contains("Immeubles_Plats"), eau = x.nom.EndsWith("_Eau");
                m.SetTexture("_BaseMap", Tex(x.@base));
                bool noir = plats || (string.IsNullOrEmpty(x.@base) && !x.teinte);
                m.SetColor("_BaseColor", !noir ? Color.white : plats ? Color.black : C(x.couleurBase).gamma);
                m.SetFloat("_Teinte", x.teinte && !plats ? 1 : 0);
                Cle(m, "_NORMALMAP", "_Relief", !string.IsNullOrEmpty(x.normale));
                m.SetTexture("_BumpMap", Tex(x.normale)); m.SetFloat("_BumpScale", x.relief);
                // Reflets reserves aux surfaces ou ils se voient : ils coutent cher sur casque.
                Cle(m, "_REFLETS", "_Reflets", x.metal > .05f || x.rugosite < .3f || x.nom.EndsWith("_Coque"));
                m.SetFloat("_Rugosite", Mathf.Max(.08f, x.rugosite)); m.SetFloat("_Metal", x.metal);
                bool emet = x.force > 0;
                Cle(m, "_EMISSION", "_Emet", emet);
                m.SetTexture("_EmissionMap", Tex(x.emission));
                m.SetColor("_EmissionColor", !emet ? Color.black : (x.teinteEmission || !string.IsNullOrEmpty(x.emission) ? Color.white : C(x.couleurEmission)) * x.force);
                m.SetFloat("_TeinteEmission", x.teinteEmission ? 1 : 0);
                m.globalIlluminationFlags = emet && !plats ? MaterialGlobalIlluminationFlags.BakedEmissive : MaterialGlobalIlluminationFlags.EmissiveIsBlack;
                bool decoupe = !string.IsNullOrEmpty(x.alpha);
                Cle(m, "_ALPHATEST_ON", "_Decoupe", decoupe); m.renderQueue = decoupe ? 2450 : -1;
                bool deuxFaces = decoupe || x.nom.EndsWith("_Coque") || x.nom.EndsWith("_Cascade") || x.nom.EndsWith("_Nuage") || x.nom.EndsWith("_Tech_Violet") || x.nom.EndsWith("_Lampe");
                m.SetFloat("_Cull", deuxFaces ? 0 : 2); m.doubleSidedGI = deuxFaces;
                m.SetVector("_Defilement", x.nom.EndsWith("_Cascade") ? new Vector4(0, .35f) : eau ? new Vector4(.008f, .012f) : Vector4.zero);
                m.enableInstancing = true;
                EditorUtility.SetDirty(m); r[x.nom] = m;
            }
            return r;
        }

        static void Cle(Material m, string cle, string prop, bool v)
        {
            m.SetFloat(prop, v ? 1 : 0);
            if (v) m.EnableKeyword(cle); else m.DisableKeyword(cle);
        }

        // ------------------------------------------------------------ Une scene
        internal static UnityEngine.SceneManagement.Scene Ouvrir(string nom, out Transform racine)
        {
            var chemin = Chemin(nom);
            var s = File.Exists(chemin) ? EditorSceneManager.OpenScene(chemin) : EditorSceneManager.NewScene(NewSceneSetup.EmptyScene);
            foreach (var g in s.GetRootGameObjects()) if (g.name == Racine) UnityEngine.Object.DestroyImmediate(g);
            racine = new GameObject(Racine).transform;
            return s;
        }

        static void Scene(Plan plan)
        {
            var d = JsonUtility.FromJson<Donnees>(File.ReadAllText($"{R}Modeles/{plan.pre}/{plan.pre}.json"));
            var mats = Materiaux(d);
            var s = Ouvrir(plan.scene, out var racine);
            var rep = d.reperes.ToDictionary(r => r.nom);

            // Zones
            var eva = Vide("Scene", racine).AddComponent<SceneEva>();
            eva.prefabJoueur = AssetDatabase.LoadAssetAtPath<GameObject>(PrefabJoueur);
            eva.depart = plan.depart;
            var zones = new Zone[2]; var sondes = new Transform[2]; var contenus = new Transform[3];
            for (int i = 0; i < 2; i++)
            {
                var o = rep[$"{plan.pre}_Origine_Salle_Reelle_Z{i + 1}"];
                zones[i] = new Zone { nom = $"Zone {i + 1}", origine = Vide($"Origine_Salle_Z{i + 1}", eva.transform, V(o.pos), Quaternion.LookRotation(V(o.avant))).transform };
            }
            contenus[0] = Vide("Decor_Commun", racine).transform;
            for (int i = 1; i < 3; i++) { contenus[i] = Vide("Decor_Zone_" + i, racine).transform; zones[i - 1].objets = new[] { contenus[i].gameObject }; }
            eva.zones = zones;

            // Sondes : reflets et lumiere des objets mobiles
            var eclairage = Vide("Eclairage", racine).transform;
            for (int i = 0; i < 2; i++)
            {
                var g = Vide($"Sonde_Reflets_Z{i + 1}", eclairage, V(rep[$"{plan.pre}_SondeReflexion_Z{i + 1}"].pos));
                var p = g.AddComponent<ReflectionProbe>();
                p.mode = ReflectionProbeMode.Baked; p.resolution = 128; p.hdr = true; p.size = Vector3.one * 60; p.farClipPlane = 1500; p.nearClipPlane = .3f; p.boxProjection = false;
                sondes[i] = g.transform;
            }
            var lp = Vide("Sondes_Lumiere", eclairage).AddComponent<LightProbeGroup>();
            var pts = d.reperes.Where(r => r.nom.Contains("_LP_Z")).Select(r => V(r.pos)).ToList();

            // Objets
            var modele = AssetDatabase.LoadAssetAtPath<GameObject>($"{R}Modeles/{plan.pre}/{plan.pre}.fbx");
            var source = modele.GetComponentsInChildren<MeshFilter>().ToDictionary(m => m.name);
            var poses = new Dictionary<string, Transform>();
            foreach (var o in d.objets)
            {
                if (Habitant(o.nom)) { pts.Add(V(o.pivot) + Vector3.up); continue; }      // dessines ensemble par le composant Habitants
                if (!source.TryGetValue(o.nom, out var mf)) { Debug.LogError("Maillage absent : " + o.nom); continue; }
                var g = Vide(o.nom, contenus[o.zone], V(o.pivot));
                g.AddComponent<MeshFilter>().sharedMesh = mf.sharedMesh;
                var r = g.AddComponent<MeshRenderer>();
                r.sharedMaterials = mf.GetComponent<MeshRenderer>().sharedMaterials.Select(m => mats[m.name]).ToArray();
                r.shadowCastingMode = ShadowCastingMode.On; r.receiveShadows = true;      // sans quoi le precalcul ignore aussi les ombres portees
                r.motionVectorGenerationMode = MotionVectorGenerationMode.ForceNoMotion;
                r.reflectionProbeUsage = ReflectionProbeUsage.Simple; r.probeAnchor = sondes[Mathf.Max(0, o.zone - 1)];
                bool sansLumiere = r.sharedMaterials.All(m => m.shader.name == "EVA/Lueur" || m.name.Contains("Immeubles_Plats"));
                if (sansLumiere) { r.shadowCastingMode = ShadowCastingMode.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; r.lightProbeUsage = LightProbeUsage.Off; GameObjectUtility.SetStaticEditorFlags(g, StaticEditorFlags.ReflectionProbeStatic); }
                else if (!o.mobile)
                {
                    GameObjectUtility.SetStaticEditorFlags(g, StaticEditorFlags.ContributeGI | StaticEditorFlags.ReflectionProbeStatic);
                    r.receiveGI = ReceiveGI.Lightmaps;
                    r.scaleInLightmap = Densite(mf.sharedMesh, o.zone) / TexelsParMetre;
                }
                else r.probeAnchor = null;
                poses[o.nom] = g.transform;
                var b = r.bounds; var att = new Bounds((V(o.min) + V(o.max)) / 2, V(o.max) - V(o.min));
                if (!o.mobile && (b.center - att.center).magnitude > .1f + att.size.magnitude * .01f) Debug.LogError($"Position fausse : {o.nom} {b} attendu {att}");
                if (o.mobile && o.zone == 0) pts.Add(V(o.pivot));
            }
            if (plan.pre == "S1") foreach (float x in new[] { -2.4f, 2.4f }) foreach (float y in new[] { 18.6f, 22.8f }) pts.Add(new Vector3(x, y, 171.6f));      // la tete du colosse tourne : elle est eclairee par ces points
            lp.probePositions = pts.Distinct().ToArray();

            Lumieres(d, eclairage, plan.gainAppoint);
            foreach (var x in plan.dalles) CreerDalle(racine, rep[x.repere], x, zones);
            if (plan.pre == "S1") Capsule(d, poses, contenus[1]);
            if (plan.pre != "S1") foreach (var x in d.reperes.Where(x => x.nom.Contains("_Arrivee_Scene")))      // arrivee depuis la scene precedente
            {
                var a = Vide("Arrivee_Scene_Precedente", racine, V(x.pos)); Teleporteur(a, 0, null, -1, Majeur); a.GetComponent<Teleporteur>().arriveeSeule = true;
            }
            Animer(d, poses, racine, mats, sondes[1], contenus);
            Ambiance(d.ciel, plan.scene);
            ConstruireNarration.Scene(plan.pre);
            // Reperes de vue de Blender, pour comparer les images.
            File.WriteAllLines($"Temp/{plan.pre}_vues.txt", d.cameras.Select(c => $"{c.nom};{string.Join(",", c.pos)};{string.Join(",", c.avant)};{c.fov}"));
            Reglages(plan.scene);
            EditorSceneManager.MarkSceneDirty(s);
            EditorSceneManager.SaveScene(s, Chemin(plan.scene));
            Debug.Log($"EVA : {plan.scene} construite, {d.objets.Sum(o => o.tris)} triangles, {poses.Values.Sum(t => t.GetComponent<MeshRenderer>().sharedMaterials.Length)} lots au total.");
        }

        // ------------------------------------------------------------ Lumieres
        const float TexelsParMetre = 20f;

        /// <summary>Densite de lumiere precalculee : fine de pres, plafonnee pour tenir dans une texture de 2048.</summary>
        static float Densite(Mesh m, int zone)
        {
            var copie = UnityEngine.Object.Instantiate(m); var v = copie.vertices; var t = copie.triangles; double a = 0;
            for (int i = 0; i < t.Length; i += 3) a += Vector3.Cross(v[t[i + 1]] - v[t[i]], v[t[i + 2]] - v[t[i]]).magnitude * .5;
            UnityEngine.Object.DestroyImmediate(copie);
            return Mathf.Min(TexelsParMetre, Mathf.Sqrt((zone == 0 ? 600000f : 1200000f) / Mathf.Max(1f, (float)a)));
        }

        // Les lumieres de surface de Blender remplacent les rebonds, que Unity calcule deja : « gainAppoint » les reduit.
        static void Lumieres(Donnees d, Transform parent, float gainAppoint)
        {
            foreach (var x in d.lumieres)
            {
                var g = Vide(x.nom, parent, V(x.pos), Quaternion.LookRotation(V(x.avant), V(x.haut)));
                var l = g.AddComponent<Light>();
                l.color = C(x.couleur).gamma; l.useColorTemperature = false;
                l.lightmapBakeType = LightmapBakeType.Baked; l.shadows = LightShadows.Soft; l.bounceIntensity = 1;
                // Watts Blender -> intensite Unity, a eclairement egal.
                switch (x.type)
                {
                    case "SUN":
                        l.type = LightType.Directional; l.intensity = x.energie / Mathf.PI;
                        l.lightmapBakeType = LightmapBakeType.Mixed; RenderSettings.sun = l; break;
                    case "SPOT":
                        l.type = LightType.Spot; l.intensity = x.energie / (4 * Mathf.PI * Mathf.PI);
                        l.spotAngle = x.angle; l.innerSpotAngle = x.angle * (1 - x.fondu); break;
                    case "AREA":
                        l.type = LightType.Rectangle; l.areaSize = new Vector2(x.taille[0], x.taille[1]);
                        l.intensity = gainAppoint * x.energie / (Mathf.PI * x.taille[0] * x.taille[1]); break;
                    default:
                        l.type = LightType.Point; l.intensity = x.energie / (4 * Mathf.PI * Mathf.PI); break;
                }
                if (x.type != "SUN") l.range = x.type == "AREA" ? 150 : Mathf.Clamp(Mathf.Sqrt(l.intensity / .004f), 4, 400);
            }
        }

        static void Ambiance(Ciel c, string scene)
        {
            var m = Actif(R + "Materiaux/Ciel_" + scene + ".mat", () => new Material(Shader.Find("Skybox/Panoramic")));
            var fi = c.fonds.First(f => f.image); var fa = c.fonds.First(f => !f.image);
            m.SetTexture("_MainTex", Tex(c.image, "Ciels/")); m.SetFloat("_Exposure", fi.force); m.SetColor("_Tint", new Color(.5f, .5f, .5f, .5f));
            EditorUtility.SetDirty(m);
            RenderSettings.skybox = m; RenderSettings.ambientMode = AmbientMode.Flat; RenderSettings.ambientLight = C(fa.couleur, fa.force).gamma;
            RenderSettings.fog = false; RenderSettings.defaultReflectionMode = DefaultReflectionMode.Skybox; RenderSettings.defaultReflectionResolution = 128;
        }

        internal static void Reglages(string scene)
        {
            var r = Actif(R + "Scenes/" + scene + "_Lumiere.lighting", () => new LightingSettings());
            r.bakedGI = true; r.realtimeGI = false; r.mixedBakeMode = MixedLightingMode.Shadowmask;
            r.lightmapper = LightingSettings.Lightmapper.ProgressiveGPU; r.directionalityMode = LightmapsMode.NonDirectional;
            r.lightmapResolution = TexelsParMetre; r.lightmapMaxSize = 2048; r.lightmapPadding = 4; r.lightmapCompression = LightmapCompression.NormalQuality;
            r.directSampleCount = 16; r.indirectSampleCount = 128; r.environmentSampleCount = 64; r.maxBounces = 2;
            r.ao = true; r.aoMaxDistance = .8f; r.aoExponentIndirect = 1; r.aoExponentDirect = 0; r.filteringMode = LightingSettings.FilterMode.Auto;
            EditorUtility.SetDirty(r); Lightmapping.lightingSettings = r;
        }

        // ------------------------------------------------------------ Teleporteurs
        static void CreerDalle(Transform racine, Repere r, Dalle x, Zone[] zones)
        {
            var g = Vide((x.scene == null ? "Teleporteur_Mineur_" : "Teleporteur_Majeur_") + (x.scene ?? "Vers_Zone_" + (x.vers + 1)), racine, V(r.pos));
            Teleporteur(g, x.de, x.scene, x.vers, x.rayon);
            // La place dans la salle reelle doit etre la meme des deux cotes : on la note pour controle.
            Debug.Log($"EVA : {r.nom} dans la salle : {zones[x.de].origine.InverseTransformPoint(V(r.pos)):F2}");
        }

        static void Teleporteur(GameObject g, int de, string scene, int vers, float rayon)
        {
            var t = g.AddComponent<Teleporteur>(); t.zoneDepart = de; t.zoneArrivee = vers; t.scene = scene ?? ""; t.rayon = rayon;
            var c = Vide("Lueur", g.transform, g.transform.position); c.AddComponent<MeshFilter>().sharedMesh = Passage();
            var r = c.AddComponent<MeshRenderer>(); r.sharedMaterial = MatPassage();
            r.shadowCastingMode = ShadowCastingMode.Off; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; r.enabled = false;
            t.lueur = r;
        }

        static Material MatPassage()
        {
            var m = Actif(R + "Materiaux/Teleporteur_Lueur.mat", () => new Material(Shader.Find("EVA/Teleporteur")));
            m.shader = Shader.Find("EVA/Teleporteur"); m.renderQueue = 3000; EditorUtility.SetDirty(m); return m;
        }

        /// <summary>Maillage unique de l'effet : sol, colonne, trois anneaux, poussieres. Voir EVA/Teleporteur.</summary>
        static Mesh Passage() => Actif(R + "Maillages/Passage.asset", () =>
        {
            var v = new List<Vector3>(); var uv = new List<Vector2>(); var u2 = new List<Vector2>(); var t = new List<int>();
            void S(Vector3 p, float x, float y, float sorte, float g) { v.Add(p); uv.Add(new Vector2(x, y)); u2.Add(new Vector2(sorte, g)); }
            void Quad(int k) => t.AddRange(new[] { k, k + 1, k + 2, k + 2, k + 1, k + 3 });
            void Bande(int n, float sorte, float g)
            {
                for (int i = 0; i <= n; i++)
                {
                    float a = i * Mathf.PI * 2 / n; var p = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)); int k = v.Count;
                    S(p, (float)i / n, 0, sorte, g); S(p + Vector3.up, (float)i / n, 1, sorte, g); if (i < n) Quad(k);
                }
            }
            int b = v.Count; foreach (var (x, z) in new[] { (-1, -1), (-1, 1), (1, -1), (1, 1) }) S(new Vector3(x, .07f, z), x, z, 0, 0); Quad(b);
            Bande(28, 1, 0); for (int i = 0; i < 3; i++) Bande(24, 2, i / 3f);
            for (int i = 0; i < 26; i++) { b = v.Count; foreach (var (x, y) in new[] { (-1, -1), (-1, 1), (1, -1), (1, 1) }) S(new Vector3(x, y, 0), x, y, 3, (i + .5f) / 26); Quad(b); }
            var m = new Mesh { name = "Passage" }; m.SetVertices(v); m.SetUVs(0, uv); m.SetUVs(1, u2); m.SetTriangles(t, 0); m.bounds = new Bounds(Vector3.up * 1.3f, new Vector3(4, 3, 4)); return m;
        });

        // ------------------------------------------------------------ Scene 1 : capsule
        static void Capsule(Donnees d, Dictionary<string, Transform> o, Transform parent)
        {
            var c = Vide("Capsule_Interaction", parent).AddComponent<Capsule>();
            c.ecrans = o.Where(k => k.Key.Contains("_Ecran_")).OrderBy(k => k.Key).Select(k => k.Value.GetComponent<Renderer>()).ToArray();
            c.bouton = o["S1_Capsule_Bouton_Ejection"]; c.rendBouton = c.bouton.GetComponent<Renderer>();
            c.enfoncement = -V(d.objets.First(x => x.nom == "S1_Capsule_Bouton_Ejection").axe);
            c.porte = o["S1_Capsule_Porte_FERMEE"];
            c.poseEjectee = V(d.porte.pos); c.rotationEjectee = Quaternion.LookRotation(V(d.porte.avant), V(d.porte.haut));
        }

        // ------------------------------------------------------------ Mouvements
        static bool Habitant(string nom) => nom.Contains("_Passant_") || nom.Contains("_Geste_");

        static void Animer(Donnees d, Dictionary<string, Transform> o, Transform racine, Dictionary<string, Material> mats, Transform sonde, Transform[] zones)
        {
            var rot = new List<Animations.Rotation>(); var lue = new List<Animations.Lueur>();
            var infos = d.objets.ToDictionary(x => x.nom);
            foreach (var (nom, t) in o.OrderBy(k => k.Key).Select(k => (k.Key, k.Value)))
            {
                if (nom.Contains("Planetaire_Orbite_")) rot.Add(new Animations.Rotation { objet = t, axe = V(infos[nom].axe), degresParSeconde = 14f / (nom[nom.Length - 1] - '0') });
                else if (nom.Contains("_Flottant_")) rot.Add(new Animations.Rotation { objet = t, axe = Vector3.up, degresParSeconde = 10, flottement = .04f });
                else if (nom.Contains("_Anneau_Passage_")) lue.Add(new Animations.Lueur { rendu = t.GetComponent<Renderer>(), dephasage = (nom[nom.Length - 1] - '0') * .9f, minimum = .55f, vitesse = 1.1f });
                else if (nom.Contains("_Ames_")) lue.Add(new Animations.Lueur { rendu = t.GetComponent<Renderer>(), dephasage = (nom[nom.Length - 1] - '0') * 2.1f, minimum = .5f, vitesse = .7f });
            }
            if (rot.Count + lue.Count > 0)
            {
                var a = Vide("Animations", racine).AddComponent<Animations>(); a.rotations = rot.ToArray(); a.lueurs = lue.ToArray();
            }
            if (d.prefixe == "S3") { Figes(d, zones); return; }
            if (d.prefixe == "S4") { Cortege(d, racine, zones, sonde); return; }
            if (!d.reperes.Any(r => r.nom.Contains("_Trajet_"))) return;

            var ci = Vide("Circulation", racine).AddComponent<Circulation>();
            var tr = d.reperes.Where(r => r.nom.Contains("_Trajet_")).OrderBy(r => r.nom).GroupBy(r => r.nom.Substring(0, r.nom.Length - 3))
                .Select(g => new Circulation.Trajet { nom = g.Key, points = g.Select(r => V(r.pos)).ToArray(), boucle = !g.Key.Contains("Avenue") }).ToList();
            ci.trajets = tr.ToArray();
            var mob = new List<Circulation.Mobile>(); var marche = new List<Habitants.Marcheur>(); var gestes = new List<Habitants.Installe>();
            var regards = d.reperes.Where(r => r.nom.Contains("_Regard_")).ToDictionary(r => r.nom.Substring(r.nom.Length - 2), r => V(r.pos));
            foreach (var x in d.objets.Where(x => Habitant(x.nom) || x.nom.Contains("_Vaisseau_")))
            {
                int genre = x.nom[x.nom.Length - 1] - '0';
                if (x.nom.Contains("_Geste_")) { gestes.Add(new Habitants.Installe { planche = 2, debut = genre * 16, images = 16, cadence = 5f, taille = 1f, position = V(x.pivot), regard = regards[x.nom.Split('_')[2]] }); continue; }
                bool plat = Habitant(x.nom);
                // Trajet le plus proche de la position posee dans Blender.
                float mieux = float.MaxValue, depart = 0, ecart = 0; int trajet = 0; var p = V(x.pivot);
                for (int k = 0; k < tr.Count; k++)
                {
                    if (tr[k].nom.Contains("Passants") != plat) continue;
                    float cumul = 0; int n = tr[k].points.Length;
                    for (int i = 0; i < (tr[k].boucle ? n : n - 1); i++)
                    {
                        Vector3 a = tr[k].points[i], b = tr[k].points[(i + 1) % n], ab = b - a; float l = ab.magnitude;
                        float f = Mathf.Clamp01(Vector3.Dot(p - a, ab) / (l * l)); var q = a + ab * f;
                        if ((p - q).magnitude < mieux) { mieux = (p - q).magnitude; trajet = k; depart = cumul + f * l; ecart = Vector3.Dot(p - q, Vector3.Cross(Vector3.up, ab / l)); }
                        cumul += l;
                    }
                }
                if (plat) { marche.Add(new Habitants.Marcheur { planche = genre / 4, debut = genre % 2 * 10 + genre % 4 / 2 * 100, trajet = trajet, depart = depart, ecart = ecart, vitesse = .82f + marche.Count * 7 % 5 * .09f }); continue; }
                var avant = V(x.avant); avant.y = 0; bool nacelle = x.nom.Contains("Nacelle"), barge = x.nom.Contains("Barge");
                mob.Add(new Circulation.Mobile { objet = o[x.nom], trajet = trajet, depart = depart, ecart = ecart, rotation = Quaternion.Inverse(Quaternion.LookRotation(-avant)),
                    vitesse = nacelle ? 11 : barge ? 6 : 4, longueur = nacelle ? 5 : barge ? 16 : 54, roulis = nacelle ? 24 : barge ? 9 : 4 });
            }
            ci.mobiles = mob.ToArray();
            var h = Vide("Habitants", racine).AddComponent<Habitants>();
            h.circulation = ci; h.marcheurs = marche.ToArray(); h.installes = gestes.ToArray(); h.sonde = sonde;
            h.planches = new[] { Planche(mats["S2_Marche_A"], 20, 10), Planche(mats["S2_Marche_B"], 20, 10), Planche(mats["S2_Gestes"], 16, 8) };
        }

        static Habitants.Planche Planche(Material m, int colonnes, int lignes, float largeur = .97f) => Preparer(new Habitants.Planche { materiau = m, colonnes = colonnes, lignes = lignes, largeur = largeur });

        /// <summary>Donne a une planche le shader des reflets, et mesure le sommet du crane dans chaque case : le visage doit rester net, debout, assis ou prosterne.</summary>
        public static Habitants.Planche Preparer(Habitants.Planche p)
        {
            var m = p.materiau; m.shader = Shader.Find("EVA/Habitant"); m.renderQueue = -1; m.SetFloat("_Vif", 1.06f); EditorUtility.SetDirty(m);
            var t = new Texture2D(2, 2, TextureFormat.RGBA32, false); t.LoadImage(System.IO.File.ReadAllBytes(AssetDatabase.GetAssetPath(m.GetTexture("_BaseMap")))); var px = t.GetPixels32(); int W = t.width, H = t.height; UnityEngine.Object.DestroyImmediate(t);
            p.sommets = new float[p.colonnes * p.lignes];
            for (int i = 0; i < p.sommets.Length; i++)
            {
                int x0 = i % p.colonnes * W / p.colonnes, x1 = (i % p.colonnes + 1) * W / p.colonnes, haut = H - i / p.colonnes * H / p.lignes, bas = H - (i / p.colonnes + 1) * H / p.lignes, y = haut - 1; bool vu = false;
                for (; y > bas && !vu; y--) for (int x = x0 + 2; x < x1 - 2 && !vu; x += 2) vu = px[y * W + x].a > 128;
                p.sommets[i] = vu ? (y + 1f - bas) / (haut - bas) : .9f;
            }
            // Planche du salut : la main levee depasse la tete. Le crane est celui de la premiere image, bras baisses.
            if (m.GetTexture("_BaseMap").name == "S5_Salut") for (int i = 0; i < p.sommets.Length; i++) p.sommets[i] = Mathf.Min(p.sommets[i], p.sommets[i / p.colonnes * p.colonnes]);
            return p;
        }

        /// <summary>Applique les reflets aux scenes deja construites, sans refaire leurs lumieres.</summary>
        [MenuItem("EVA/Habitants : appliquer les reflets")]
        public static void Reflets()
        {
            foreach (var s in new[] { S2, S3, S4, FinRentrer, FinRester })
            {
                string f = R + "Scenes/" + s + ".unity"; if (!System.IO.File.Exists(f)) continue; var sc = UnityEditor.SceneManagement.EditorSceneManager.OpenScene(f); int n = 0;
                foreach (var h in UnityEngine.Object.FindObjectsByType<Habitants>(FindObjectsInactive.Include, FindObjectsSortMode.None)) { foreach (var p in h.planches) { Preparer(p); n++; } EditorUtility.SetDirty(h); }
                if (n > 0) { UnityEditor.SceneManagement.EditorSceneManager.MarkSceneDirty(sc); UnityEditor.SceneManagement.EditorSceneManager.SaveScene(sc); } Debug.Log("REFLETS " + s + " : " + n + " planches");
            }
            AssetDatabase.SaveAssets();
        }

        /// <summary>Materiau d'une planche de personnes : decoupe, effacement, lumiere des sondes.</summary>
        static Material Personnes(string planche, float clair = 1f)
        {
            var m = Actif(R + "Materiaux/Personnes_" + planche + ".mat", () => new Material(Shader.Find("EVA/Decor"))); m.shader = Shader.Find("EVA/Decor"); m.SetTexture("_BaseMap", Tex(planche + ".png")); m.SetColor("_BaseColor", Color.white); m.SetFloat("_Teinte", 0); m.SetFloat("_Fondu", 1);
            Cle(m, "_ALPHATEST_ON", "_Decoupe", true); m.renderQueue = 2450; m.SetFloat("_Cull", 0); m.SetFloat("_Rugosite", 1);
            Cle(m, "_EMISSION", "_Emet", clair > 1f); m.SetTexture("_EmissionMap", clair > 1f ? Tex(planche + ".png") : null); m.SetColor("_EmissionColor", Color.white * (clair - 1f)); EditorUtility.SetDirty(m); return m;
        }

        /// <summary>Une silhouette de cendre et son geste. rang : voir FIGES dans passants.py.</summary>
        public static Habitants.Installe Silhouette(Habitants.Installe i, int rang) { i.planche = rang / 4; i.debut = rang % 4 * 32; i.pasVue = 6; i.images = 6; i.cadence = 2.7f; i.jeu = Habitants.Jeu.AllerRetour; return i; }
        public static Habitants.Planche[] PlanchesSilhouettes() => new[] { Planche(Personnes("S3_Figes_A", 1.10f), 16, 8), Planche(Personnes("S3_Figes_B", 1.10f), 16, 8) };

        /// <summary>Scene 3 : silhouettes de cendre, qui refont sans fin leur dernier geste. Repere S3_Figure_numero_rangee ; avant : le regard.</summary>
        static void Figes(Donnees d, Transform[] zones)
        {
            for (int z = 1; z < 3; z++)
            {
                var l = d.reperes.Where(r => r.nom.Contains("_Figure_") && (r.pos[2] > 75f) == (z == 2)).Select((r, i) => Silhouette(new Habitants.Installe { taille = 1f, position = V(r.pos), regard = V(r.pos) + V(r.avant) * 10f }, r.nom[r.nom.Length - 1] - '0')).ToArray();
                var h = Vide("Silhouettes", zones[z]).AddComponent<Habitants>(); h.installes = l; h.planches = PlanchesSilhouettes();
                h.sonde = Vide("Sonde_Silhouettes", h.transform, l.Aggregate(Vector3.zero, (a, q) => a + q.position) / l.Length + Vector3.up).transform;
            }
        }

        /// <summary>Scene 4 : le cortege marche toujours vers l'anneau ; d'autres se recueillent ; trois figures n'apparaissent que pour le joueur.</summary>
        static void Cortege(Donnees d, Transform racine, Transform[] zones, Transform sonde)
        {
            var ci = Vide("Circulation", racine).AddComponent<Circulation>(); ci.mobiles = new Circulation.Mobile[0]; var planche = Planche(Personnes("S4_Cortege", 1.12f), 20, 10); var recueil = Planche(Personnes("S4_Recueil", 1.12f), 8, 8, 1.94f);
            ci.trajets = d.reperes.Where(r => r.nom.Contains("_Trajet_")).OrderBy(r => r.nom).GroupBy(r => r.nom.Substring(0, r.nom.Length - 3)).Select(g => new Circulation.Trajet { nom = g.Key, points = g.Select(r => V(r.pos)).ToArray(), sensUnique = true }).ToArray();
            var halo = Actif(R + "Materiaux/Lueur_Lanternes.mat", () => new Material(Shader.Find("EVA/Interface"))); halo.shader = Shader.Find("EVA/Interface"); halo.SetTexture("_Image", Tex("Interface_Nuage.png")); halo.SetColor("_Couleur", new Color(.62f, .36f, .12f, .55f)); halo.SetFloat("_ZTest", 4); halo.SetFloat("_Melange", 1); halo.renderQueue = 3020; EditorUtility.SetDirty(halo);
            int Ame(int k) => k % 2 * 10 + k / 2 * 100; var marche = new List<Habitants.Marcheur>(); var g0 = new System.Random(11);
            for (int t = 0; t < ci.trajets.Length; t++)
            {
                var p = ci.trajets[t].points; float l = 0; for (int i = 1; i < p.Length; i++) l += Vector3.Distance(p[i - 1], p[i]); int n = Mathf.Min(56, Mathf.RoundToInt(l / 2.9f));
                for (int i = 0; i < n; i++) { int q = new[] { 0, 1, 2, 3, 0, 2, 1 }[g0.Next(7)]; marche.Add(new Habitants.Marcheur { planche = 0, debut = Ame(q), trajet = t, depart = (i + .6f * (float)g0.NextDouble()) * l / n, vitesse = .55f, ecart = (float)(g0.NextDouble() - .5) * .9f, lanterne = q == 0 || q == 2 }); }
            }
            var c = Vide("Cortege", racine).AddComponent<Habitants>(); c.circulation = ci; c.marcheurs = marche.ToArray(); c.planches = new[] { planche }; c.sonde = sonde; c.lueur = halo;
            for (int z = 1; z < 3; z++)
            {
                var l = d.reperes.Where(r => r.nom.Contains("_Figure_") && (r.pos[2] > 75f) == (z == 2)).Select(r =>
                {
                    int k = r.nom[r.nom.Length - 1] - '0'; var i = new Habitants.Installe { position = V(r.pos), regard = V(r.pos) + V(r.avant) * 10f, taille = 1f, images = 1, cadence = 1f };
                    if (k == 0) { i.planche = 1; i.pasVue = 6; i.images = 6; i.jeu = Habitants.Jeu.Prosternation; }
                    else if (k < 5) { i.planche = 0; i.debut = Ame(k - 1) + 3; i.pasVue = 20; i.lanterne = k == 1 || k == 3; }
                    else { i.planche = 1; i.debut = 30 + (k - 5) * 10; i.pasVue = 2; i.images = 2; i.cadence = .6f; i.jeu = Habitants.Jeu.AllerRetour; i.figure = true; i.lanterne = k == 7; }
                    return i;
                }).ToArray();
                var h = Vide("Recueillis", zones[z]).AddComponent<Habitants>(); h.installes = l; h.planches = new[] { planche, recueil }; h.lueur = halo; h.sonde = z == 2 ? sonde : Vide("Sonde_Recueillis", h.transform, l.Aggregate(Vector3.zero, (a, q) => a + q.position) / l.Length + Vector3.up).transform;
            }
            Debug.Log($"EVA : cortege de {marche.Count} ames");
        }

        // ------------------------------------------------------------ Matieres simples
        public static Material Uni(string nom, Color c, Color emission = default)
        {
            var m = Actif(R + "Materiaux/" + nom + ".mat", () => new Material(Shader.Find("EVA/Decor")));
            m.SetColor("_BaseColor", c); m.SetFloat("_Teinte", 0); Cle(m, "_EMISSION", "_Emet", emission.maxColorComponent > 0); m.SetColor("_EmissionColor", emission); EditorUtility.SetDirty(m); return m;
        }

        static void Cube(Transform p, string nom, Vector3 pos, Vector3 taille, Material m)
        {
            var g = GameObject.CreatePrimitive(PrimitiveType.Cube); UnityEngine.Object.DestroyImmediate(g.GetComponent<Collider>());
            g.name = nom; g.transform.SetParent(p); g.transform.position = pos; g.transform.localScale = taille; g.GetComponent<Renderer>().sharedMaterial = m;
        }

        static void Texte(Transform p, string t, Vector3 pos, Quaternion rot, float taille)
        {
            var g = Vide("Texte", p, pos, rot); var x = g.AddComponent<TextMesh>(); x.font = Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf"); g.GetComponent<MeshRenderer>().sharedMaterial = x.font.material;
            x.text = t; x.fontSize = 64; x.characterSize = taille; x.anchor = TextAnchor.MiddleCenter; x.alignment = TextAlignment.Center; x.color = new Color(.92f, .88f, 1f);
        }

        // ------------------------------------------------------------ Joueur
        static void CreerJoueur()
        {
            MatFondu();
            if (File.Exists(PrefabJoueur))      // reglages faits a la main conserves : seules des mains manquantes sont ajoutees
            {
                var p = PrefabUtility.LoadPrefabContents(PrefabJoueur); var jp = p.GetComponent<Joueur>();
                if (!jp.mainGauche.GetComponent<Main>()) { Mains(jp); PrefabUtility.SaveAsPrefabAsset(p, PrefabJoueur); }
                PrefabUtility.UnloadPrefabContents(p); return;
            }
            var g = new GameObject("Joueur"); var xr = g.AddComponent<XROrigin>(); var j = g.AddComponent<Joueur>(); g.AddComponent<ReglagesCasque>();
            var decalage = Vide("Decalage_Hauteur", g.transform);
            var tete = Vide("Tete", decalage.transform); tete.tag = "MainCamera";
            var cam = tete.AddComponent<Camera>(); cam.nearClipPlane = .05f; cam.farClipPlane = 4000; cam.clearFlags = CameraClearFlags.Skybox; cam.fieldOfView = 70; cam.allowHDR = false; tete.AddComponent<AudioListener>();
            Suivi(tete, "<XRHMD>/centerEyePosition", "<XRHMD>/centerEyeRotation");
            xr.Camera = cam; xr.CameraFloorOffsetObject = decalage; xr.RequestedTrackingOriginMode = XROrigin.TrackingOriginMode.Floor; xr.CameraYOffset = 1.7f;

            Transform Main(string nom, string usage)
            {
                var m = Vide(nom, decalage.transform); Suivi(m, $"<XRController>{{{usage}}}/devicePosition", $"<XRController>{{{usage}}}/deviceRotation"); return m.transform;
            }
            j.tete = tete.transform; j.mainGauche = Main("Main_Gauche", "LeftHand"); j.mainDroite = Main("Main_Droite", "RightHand");

            var q = GameObject.CreatePrimitive(PrimitiveType.Quad); UnityEngine.Object.DestroyImmediate(q.GetComponent<Collider>());
            q.name = "Fondu"; q.transform.SetParent(tete.transform, false); q.transform.localPosition = new Vector3(0, 0, .12f); q.transform.localScale = Vector3.one * 1.2f;
            j.ecranFondu = q.GetComponent<Renderer>(); j.ecranFondu.sharedMaterial = MatFondu(); j.ecranFondu.shadowCastingMode = ShadowCastingMode.Off;

            j.deplacer = Action("Deplacer", InputActionType.Value, "<XRController>{LeftHand}/{Primary2DAxis}"); j.tourner = Action("Tourner", InputActionType.Value, "<XRController>{RightHand}/{Primary2DAxis}");
            j.calibrerGauche = Action("Calibrer gauche", InputActionType.Button, "<XRController>{LeftHand}/{Primary2DAxisClick}"); j.calibrerDroite = Action("Calibrer droite", InputActionType.Button, "<XRController>{RightHand}/{Primary2DAxisClick}");
            j.interagir = Action("Interagir", InputActionType.Button, "<Keyboard>/enter");
            Mains(j); PrefabUtility.SaveAsPrefabAsset(g, PrefabJoueur); UnityEngine.Object.DestroyImmediate(g);
        }

        public static Material MatFondu()
        {
            var m = Actif(R + "Materiaux/Fondu.mat", () => new Material(Shader.Find("EVA/Paupieres"))); m.shader = Shader.Find("EVA/Paupieres");
            m.SetColor("_Couleur", new Color(.012f, .003f, .03f)); m.renderQueue = 4000; EditorUtility.SetDirty(m); return m;
        }

        /// <summary>Mains articulees : modeles standard du paquet Unity XR Hands, blanches et un peu transparentes.</summary>
        static void Mains(Joueur j)
        {
            var mat = MatMains();
            foreach (var (t, gauche) in new[] { (j.mainGauche, true), (j.mainDroite, false) })
            {
                while (t.childCount > 0) UnityEngine.Object.DestroyImmediate(t.GetChild(0).gameObject);
                var g = UnityEngine.Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>(R + "Mains/" + (gauche ? "LeftHand" : "RightHand") + ".fbx"), t, false); g.name = "Modele";
                var r = g.GetComponentInChildren<SkinnedMeshRenderer>(); r.sharedMaterial = mat; r.shadowCastingMode = ShadowCastingMode.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off;
                r.quality = SkinQuality.Bone2; r.updateWhenOffscreen = true; r.forceMeshLod = (short)Mathf.Min(1, r.sharedMesh.lodCount - 1);
                var m = t.gameObject.AddComponent<Main>(); m.gauche = gauche; m.modele = g.transform; m.rendu = r;
            }
        }

        public static Material MatMains()
        {
            var m = Actif(R + "Materiaux/Mains.mat", () => new Material(Shader.Find("EVA/Main"))); m.shader = Shader.Find("EVA/Main"); m.shaderKeywords = new string[0];
            m.renderQueue = 3500; EditorUtility.SetDirty(m); return m;      // apres les autres transparents : elles passent devant
        }

        static InputAction Action(string nom, InputActionType t, string chemin)
        {
            var a = new InputAction(nom, t); a.AddBinding(chemin); return a;
        }

        static void Suivi(GameObject g, string pos, string rot)
        {
            var t = g.AddComponent<TrackedPoseDriver>();
            t.positionInput = new InputActionProperty(Action("Position", InputActionType.Value, pos)); t.rotationInput = new InputActionProperty(Action("Rotation", InputActionType.Value, rot));
            t.trackingStateInput = new InputActionProperty(new InputAction("Suivi", InputActionType.Value)); t.ignoreTrackingState = true;
        }
    }
}
