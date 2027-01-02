using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;

namespace Eva.Outils
{
    /// <summary>Decors des deux fins, recycles : la capsule de la scene 1 et la place de la scene 2, sous une autre lumiere. Recits : ConstruireNarrationFins.</summary>
    public static partial class ConstruireScenes
    {
        [MenuItem("EVA/Reconstruire les deux fins", false, 21)]
        public static void Fins()
        {
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            Retour(); Aube(); AssetDatabase.SaveAssets(); Debug.Log("EVA : les deux fins sont reconstruites, lumieres a precalculer");
        }

        static void Retour() => ConstruireNarration.DecorRetour();

        internal static SceneEva Zone_(Transform racine, Vector2 depart, Vector3 origine, float lacet, GameObject decor)
        {
            var eva = Vide("Scene", racine).AddComponent<SceneEva>(); eva.prefabJoueur = AssetDatabase.LoadAssetAtPath<GameObject>(PrefabJoueur); eva.depart = depart;
            eva.zones = new[] { new Zone { nom = "Fin", origine = Vide("Origine_Salle", eva.transform, origine, Quaternion.Euler(0, lacet, 0)).transform, objets = new[] { decor } } }; return eva;
        }

        internal static Material Panorama(string scene, string image, float force, Color teinte, Color ambiance)
        {
            var m = Actif(R + "Materiaux/Ciel_" + scene + ".mat", () => new Material(Shader.Find("Skybox/Panoramic"))); m.shader = Shader.Find("Skybox/Panoramic"); m.SetTexture("_MainTex", Tex(image, "Ciels/")); m.SetFloat("_Exposure", force); m.SetColor("_Tint", teinte); EditorUtility.SetDirty(m);
            RenderSettings.skybox = m; RenderSettings.ambientMode = AmbientMode.Flat; RenderSettings.ambientLight = ambiance; RenderSettings.fog = false; RenderSettings.defaultReflectionMode = DefaultReflectionMode.Skybox; RenderSettings.defaultReflectionResolution = 128; return m;
        }

        internal static ReflectionProbe Reflets(Transform p, Vector3 pos, float taille, int definition)
        {
            var r = Vide("Sonde_Reflets", p, pos).AddComponent<ReflectionProbe>(); r.mode = ReflectionProbeMode.Baked; r.resolution = definition; r.hdr = true; r.size = Vector3.one * taille; r.farClipPlane = 1500; r.nearClipPlane = .1f; return r;
        }

        internal static Vector3 Pivot(string pre, string objet) => V(JsonUtility.FromJson<Donnees>(File.ReadAllText($"{R}Modeles/{pre}/{pre}.json")).objets.First(o => o.nom == objet).pivot);

        /// <summary>La place avant le jour : memes murs, soleil encore sous les toits, ciel froid, lampes allumees. Ni vaisseaux ni passants : tous ceux qui sont la regardent le joueur.</summary>
        static void Aube()
        {
            var d = JsonUtility.FromJson<Donnees>(File.ReadAllText($"{R}Modeles/S2/S2.json")); var s = Ouvrir(FinRester, out var racine); var decor = Vide("Decor", racine).transform; var centre = new Vector3(0, -60f, 150f);
            Zone_(racine, new Vector2(-2.9f, 1.2f), new Vector3(-2.9f, -60f, 151.2f), 180f, decor.gameObject);      // le joueur arrive au milieu du medaillon
            var eclairage = Vide("Eclairage", racine).transform; var sonde = Reflets(eclairage, V(d.reperes.First(r => r.nom == "S2_SondeReflexion_Z2").pos), 60, 128).transform;
            var source = AssetDatabase.LoadAssetAtPath<GameObject>($"{R}Modeles/S2/S2.fbx").GetComponentsInChildren<MeshFilter>().ToDictionary(m => m.name);
            foreach (var o in d.objets.Where(o => o.zone != 1 && !o.mobile && !Habitant(o.nom)))
            {
                var mf = source[o.nom]; var g = Vide(o.nom, decor, V(o.pivot)); g.AddComponent<MeshFilter>().sharedMesh = mf.sharedMesh; var r = g.AddComponent<MeshRenderer>(); r.sharedMaterials = mf.GetComponent<MeshRenderer>().sharedMaterials.Select(m => AssetDatabase.LoadAssetAtPath<Material>(R + "Materiaux/" + m.name + ".mat")).ToArray();
                r.shadowCastingMode = ShadowCastingMode.On; r.motionVectorGenerationMode = MotionVectorGenerationMode.ForceNoMotion; r.probeAnchor = sonde; r.reflectionProbeUsage = ReflectionProbeUsage.Simple;
                if (r.sharedMaterials.All(m => m.shader.name == "EVA/Lueur" || m.name.Contains("Immeubles_Plats"))) { r.shadowCastingMode = ShadowCastingMode.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; r.lightProbeUsage = LightProbeUsage.Off; GameObjectUtility.SetStaticEditorFlags(g, StaticEditorFlags.ReflectionProbeStatic); continue; }
                GameObjectUtility.SetStaticEditorFlags(g, StaticEditorFlags.ContributeGI | StaticEditorFlags.ReflectionProbeStatic); r.receiveGI = ReceiveGI.Lightmaps; r.scaleInLightmap = Densite(mf.sharedMesh, o.zone) / TexelsParMetre;
            }
            var lp = Vide("Sondes_Lumiere", eclairage).AddComponent<LightProbeGroup>(); lp.probePositions = d.reperes.Where(r => r.nom.Contains("_LP_Z") && V(r.pos).y < -30f).Select(r => V(r.pos)).Distinct().ToArray();
            Lumieres(d, eclairage, 1f);
            foreach (var l in eclairage.GetComponentsInChildren<Light>()) if (l.type == LightType.Directional) { l.color = new Color(.62f, .68f, 1f); l.intensity *= .34f; } else if (l.transform.position.y > -40f) UnityEngine.Object.DestroyImmediate(l.gameObject);
            Panorama(FinRester, d.ciel.image, .42f, new Color(.42f, .46f, .62f, .5f), new Color(.30f, .31f, .46f));
            ConstruireNarration.Scene("S5_Aube"); Reglages(FinRester); EditorSceneManager.MarkSceneDirty(s); EditorSceneManager.SaveScene(s, Chemin(FinRester));
        }

        internal static Habitants.Planche Accueil() => Planche(Personnes("S5_Salut", 1.12f), 16, 8);
    }
}
