using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.SceneManagement;
using UnityEditor.XR.Management;
using UnityEditor.XR.Management.Metadata;
using UnityEditor.XR.OpenXR.Features;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.XR.Hands.OpenXR;
using UnityEngine.XR.Management;
using UnityEngine.XR.OpenXR;
using UnityEngine.XR.OpenXR.Features;
using UnityEngine.XR.OpenXR.Features.Interactions;
using UnityEngine.XR.OpenXR.Features.MetaQuestSupport;

namespace Eva.Outils
{
    /// <summary>Reglages du projet pour Quest 2, precalcul des lumieres et construction de l'APK.</summary>
    public static class ReglagesProjet
    {
        [MenuItem("EVA/Appliquer les reglages Quest", false, 40)]
        public static void Appliquer()
        {
            // Rendu : le meme sur PC et sur casque, pour que l'apercu soit fidele.
            var urp = AssetDatabase.LoadAssetAtPath<RenderPipelineAsset>("Assets/Settings/Mobile_RPAsset.asset");
            var o = new SerializedObject(urp);
            void Bool(string p, bool v) => o.FindProperty(p).boolValue = v;
            Bool("m_SupportsHDR", false); Bool("m_RequireDepthTexture", false); Bool("m_RequireOpaqueTexture", false);
            Bool("m_MainLightShadowsSupported", false); Bool("m_AdditionalLightShadowsSupported", false); Bool("m_AnyShadowsSupported", false); Bool("m_MixedLightingSupported", true);
            Bool("m_ReflectionProbeBlending", false); Bool("m_ReflectionProbeBoxProjection", false); Bool("m_UseSRPBatcher", true); Bool("m_UseAdaptivePerformance", false);
            Bool("m_SupportsLightCookies", false); Bool("m_SupportsLightLayers", false);
            o.FindProperty("m_MSAA").intValue = 4; o.FindProperty("m_RenderScale").floatValue = 1.2f; o.FindProperty("m_AdditionalLightsRenderingMode").intValue = 0;
            o.ApplyModifiedPropertiesWithoutUndo();
            GraphicsSettings.defaultRenderPipeline = urp;
            int actuel = QualitySettings.GetQualityLevel();
            for (int i = 0; i < QualitySettings.names.Length; i++)
            {
                QualitySettings.SetQualityLevel(i, false);
                QualitySettings.renderPipeline = urp; QualitySettings.shadowmaskMode = ShadowmaskMode.Shadowmask; QualitySettings.lodBias = 1; QualitySettings.vSyncCount = 0;
                QualitySettings.anisotropicFiltering = AnisotropicFiltering.Enable;
            }
            QualitySettings.SetQualityLevel(actuel, false);

            // Son : 16 voix au plus, delai court pour que la reponse a un geste soit immediate.
            var son = new SerializedObject(AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/AudioManager.asset")[0]);
            son.FindProperty("m_RealVoiceCount").intValue = 16; son.FindProperty("m_VirtualVoiceCount").intValue = 32; son.FindProperty("m_DSPBufferSize").intValue = 512; son.ApplyModifiedPropertiesWithoutUndo();

            // Android
            var a = NamedBuildTarget.Android;
            PlayerSettings.colorSpace = ColorSpace.Linear;
            PlayerSettings.productName = "Outrevoix"; var icone = AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/EVA/Textures/Icone_Jeu.png");
            if (icone) { PlayerSettings.SetIcons(UnityEditor.Build.NamedBuildTarget.Unknown, new[] { icone }, IconKind.Any); PlayerSettings.SetIcons(a, Enumerable.Repeat(icone, PlayerSettings.GetIconSizes(a, IconKind.Any).Length).ToArray(), IconKind.Any); }
            PlayerSettings.SetScriptingBackend(a, ScriptingImplementation.IL2CPP);
            PlayerSettings.Android.targetArchitectures = AndroidArchitecture.ARM64;
            PlayerSettings.Android.minSdkVersion = (AndroidSdkVersions)32;
            PlayerSettings.SetUseDefaultGraphicsAPIs(BuildTarget.Android, false);
            PlayerSettings.SetGraphicsAPIs(BuildTarget.Android, new[] { GraphicsDeviceType.Vulkan });
            PlayerSettings.SetApplicationIdentifier(a, "com.eva.jeucontemplatif");
            PlayerSettings.SetMobileMTRendering(a, true);
            PlayerSettings.defaultInterfaceOrientation = UIOrientation.LandscapeLeft;
            PlayerSettings.runInBackground = true; PlayerSettings.Android.forceInternetPermission = true;      // panneau en direct, sur le reseau local (Direct.cs)
            EditorUserBuildSettings.androidBuildSubtarget = MobileTextureSubtarget.ASTC;

            // OpenXR
            Directory.CreateDirectory("Assets/XR");
            if (!EditorBuildSettings.TryGetConfigObject(XRGeneralSettings.k_SettingsKey, out XRGeneralSettingsPerBuildTarget xr))
            {
                xr = ScriptableObject.CreateInstance<XRGeneralSettingsPerBuildTarget>();
                AssetDatabase.CreateAsset(xr, "Assets/XR/XRGeneralSettingsPerBuildTarget.asset");
                EditorBuildSettings.AddConfigObject(XRGeneralSettings.k_SettingsKey, xr, true);
            }
            if (!xr.HasManagerSettingsForBuildTarget(BuildTargetGroup.Android)) xr.CreateDefaultManagerSettingsForBuildTarget(BuildTargetGroup.Android);
            var g = xr.SettingsForBuildTarget(BuildTargetGroup.Android); g.InitManagerOnStart = true;
            if (!XRPackageMetadataStore.AssignLoader(g.Manager, typeof(OpenXRLoader).FullName, BuildTargetGroup.Android)) Debug.LogError("EVA : OpenXR n'a pas pu etre active pour Android.");
            FeatureHelpers.RefreshFeatures(BuildTargetGroup.Android);
            var r = OpenXRSettings.GetSettingsForBuildTargetGroup(BuildTargetGroup.Android);
            r.renderMode = OpenXRSettings.RenderMode.SinglePassInstanced;      // multiview sur Quest
            r.depthSubmissionMode = OpenXRSettings.DepthSubmissionMode.None;
            foreach (var f in r.GetFeatures<OpenXRFeature>())
                if (f is MetaQuestFeature || f is OculusTouchControllerProfile || f is MetaQuestTouchPlusControllerProfile || f is FoveatedRenderingFeature || f is HandTracking) { f.enabled = true; EditorUtility.SetDirty(f); }
            // Casques vises : Quest 2 et suivants. Quest Pro est exclu, car le rendu fovee ferait alors
            // du suivi du regard un materiel obligatoire, absent du Quest 2.
            var quest = r.GetFeature<MetaQuestFeature>();
            var q = new SerializedObject(quest);
            var casques = q.FindProperty("targetDevices");
            for (int i = 0; i < casques.arraySize; i++)
            {
                var c = casques.GetArrayElementAtIndex(i);
                string nom = c.FindPropertyRelative("manifestName").stringValue;
                c.FindPropertyRelative("enabled").boolValue = nom != "quest" && nom != "cambria";
            }
            q.ApplyModifiedPropertiesWithoutUndo(); EditorUtility.SetDirty(quest);
            EditorUtility.SetDirty(r); EditorUtility.SetDirty(xr);
            AssetDatabase.SaveAssets();
            Debug.Log("EVA : reglages Quest appliques. Actifs : " + string.Join(", ", r.GetFeatures<OpenXRFeature>().Where(f => f.enabled).Select(f => f.GetType().Name)));
        }

        // ------------------------------------------------------------ Lumieres
        static string[] file = new string[0];

        [MenuItem("EVA/Precalculer les lumieres/Scene ouverte", false, 21)]
        static void UneScene() => Lightmapping.BakeAsync();

        [MenuItem("EVA/Precalculer les lumieres/Toutes les scenes", false, 22)]
        public static void ToutesLumieres() { if (EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) Precalculer(ConstruireScenes.Toutes); }

        public static void Precalculer(params string[] scenes)
        {
            file = scenes; Lightmapping.bakeCompleted -= Suivante; Lightmapping.bakeCompleted += Suivante;
            EditorSceneManager.OpenScene(ConstruireScenes.Chemin(file[0])); Lightmapping.BakeAsync();
        }

        static void Suivante()
        {
            if (file.Length == 0) return;
            EditorSceneManager.SaveOpenScenes(); Debug.Log("EVA : lumieres faites pour " + file[0] + ", " + LightmapSettings.lightmaps.Length + " textures");
            file = file.Skip(1).ToArray();
            if (file.Length == 0) { Lightmapping.bakeCompleted -= Suivante; Debug.Log("EVA : precalcul termine"); return; }
            EditorApplication.delayCall += () => { EditorSceneManager.OpenScene(ConstruireScenes.Chemin(file[0])); Lightmapping.BakeAsync(); };
        }

        // ------------------------------------------------------------ APK
        [MenuItem("EVA/Construire l'APK Quest", false, 41)]
        public static void Apk()
        {
            Directory.CreateDirectory("Builds");
            // Une verification du paquet OpenXR lit la plateforme selectionnee et echoue si ce n'est pas Android.
            EditorUserBuildSettings.selectedBuildTargetGroup = BuildTargetGroup.Android;
            var r = BuildPipeline.BuildPlayer(new BuildPlayerOptions { scenes = EditorBuildSettings.scenes.Where(s => s.enabled).Select(s => s.path).ToArray(), locationPathName = "Builds/eva.apk", target = BuildTarget.Android, targetGroup = BuildTargetGroup.Android, options = BuildOptions.CompressWithLz4HC });
            Debug.Log($"EVA : APK {r.summary.result}, {r.summary.totalSize / 1048576} Mo, {r.summary.totalErrors} erreurs, {r.summary.totalTime}");
        }
    }

    /// <summary>Images prises depuis les cameras posees dans Blender, pour comparer les deux rendus.</summary>
    public static class Vues
    {
        public static void Prendre(string pre, string dossier, int largeur = 960)
        {
            Directory.CreateDirectory(dossier);
            var inv = System.Globalization.CultureInfo.InvariantCulture;
            var eva = Object.FindFirstObjectByType<SceneEva>();
            var g = new GameObject("Vue"); var cam = g.AddComponent<Camera>(); cam.nearClipPlane = .05f; cam.farClipPlane = 4000; cam.allowHDR = false;
            int h = largeur * 9 / 16; var rt = new RenderTexture(largeur, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 }; cam.targetTexture = rt;
            foreach (var l in File.ReadAllLines($"Temp/{pre}_vues.txt"))
            {
                var c = l.Split(';'); Vector3 V(string s) { var x = s.Split(',').Select(k => float.Parse(k, inv)).ToArray(); return new Vector3(x[0], x[1], x[2]); }
                var p = V(c[1]);
                int z = Vector3.Distance(p, eva.zones[0].origine.position) < Vector3.Distance(p, eva.zones[1].origine.position) ? 0 : 1; eva.Afficher(z);
                g.transform.SetPositionAndRotation(p, Quaternion.LookRotation(V(c[2]))); cam.fieldOfView = float.Parse(c[3], inv); cam.Render();
                RenderTexture.active = rt; var t = new Texture2D(largeur, h, TextureFormat.RGB24, false); t.ReadPixels(new Rect(0, 0, largeur, h), 0, 0); t.Apply();
                File.WriteAllBytes($"{dossier}/{c[0]}.jpg", t.EncodeToJPG(88)); Object.DestroyImmediate(t);
            }
            foreach (var z in eva.zones) foreach (var o in z.objets) o.SetActive(true);
            RenderTexture.active = null; cam.targetTexture = null; Object.DestroyImmediate(g); rt.Release();
        }
    }
}
