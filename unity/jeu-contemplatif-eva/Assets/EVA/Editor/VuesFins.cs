using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace Eva.Outils
{
    /// <summary>Images des deux fins, prises dans l'editeur, a hauteur d'yeux. Dans Temp/vues_fins, avec le compte des facettes.</summary>
    public static class VuesFins
    {
        [MenuItem("EVA/Images des deux fins", false, 22)]
        public static void Tout()
        {
            Directory.CreateDirectory("Temp/vues_fins");
            foreach (var scene in new[] { ConstruireScenes.FinRentrer, ConstruireScenes.FinRester })
            {
                EditorSceneManager.OpenScene(ConstruireScenes.Chemin(scene)); var eva = Object.FindFirstObjectByType<SceneEva>(); var o = eva.zones[0].origine; var oeil = o.TransformPoint(new Vector3(eva.depart.x, 1.65f, eva.depart.y)); if (scene == ConstruireScenes.FinRentrer) oeil = new Vector3(0, 1.62f, -6.5f);
                var g = new GameObject("Vue"); var c = g.AddComponent<Camera>(); c.fieldOfView = 78f; c.nearClipPlane = .05f; c.farClipPlane = 2500f; var rt = new RenderTexture(1000, 750, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 }; c.targetTexture = rt;
                for (int k = 0; k < 6; k++)
                {
                    g.transform.SetPositionAndRotation(oeil, Quaternion.Euler(k == 4 ? 35f : k == 5 ? -20f : 6f, k < 4 ? k * 90f : 0f, 0f)); c.Render(); RenderTexture.active = rt; var t = new Texture2D(1000, 750, TextureFormat.RGB24, false); t.ReadPixels(new Rect(0, 0, 1000, 750), 0, 0); t.Apply(); RenderTexture.active = null; File.WriteAllBytes($"Temp/vues_fins/{scene}_{k}.jpg", t.EncodeToJPG(88)); Object.DestroyImmediate(t);
                }
                c.targetTexture = null; Object.DestroyImmediate(rt); Object.DestroyImmediate(g);
                Debug.Log($"VUES {scene} : {Object.FindObjectsByType<MeshFilter>(FindObjectsSortMode.None).Where(m => m.sharedMesh && m.GetComponent<Renderer>() && m.GetComponent<Renderer>().enabled).Sum(m => (long)Enumerable.Range(0, m.sharedMesh.subMeshCount).Sum(s => m.sharedMesh.GetIndexCount(s)) / 3)} facettes, {Object.FindObjectsByType<Light>(FindObjectsSortMode.None).Count(l => l.lightmapBakeType != LightmapBakeType.Baked)} lumieres temps reel, {LightmapSettings.lightmaps.Length} textures de lumiere");
            }
            Debug.Log("VUES termine");
        }
    }
}
