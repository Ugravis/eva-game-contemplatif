#if UNITY_EDITOR
using UnityEditor;
using UnityEngine;

namespace Eva
{
    /// <summary>Dans l'editeur seulement : simule casque et manettes au clavier et a la souris.</summary>
    static class SimulateurPC
    {
        const string Menu = "EVA/Simulateur clavier et souris", Cle = "Eva.Simulateur";
        const string Nom = "XR Interaction Simulator";

        [MenuItem(Menu, false, 0)]
        static void Basculer() => EditorPrefs.SetBool(Cle, !EditorPrefs.GetBool(Cle, true));

        [MenuItem(Menu, true)]
        static bool Cocher() { UnityEditor.Menu.SetChecked(Menu, EditorPrefs.GetBool(Cle, true)); return true; }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Lancer()
        {
            if (!EditorPrefs.GetBool(Cle, true)) return;
            foreach (var g in AssetDatabase.FindAssets(Nom + " t:Prefab", new[] { "Assets/Samples" }))
            {
                var chemin = AssetDatabase.GUIDToAssetPath(g);
                if (System.IO.Path.GetFileNameWithoutExtension(chemin) != Nom) continue;      // la recherche remonte aussi son interface
                var o = Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>(chemin));
                o.name = "Simulateur VR (editeur)";
                Object.DontDestroyOnLoad(o);
                return;
            }
            Debug.LogWarning("Simulateur VR introuvable : importer l'exemple « XR Interaction Simulator » du XR Interaction Toolkit.");
        }
    }
}
#endif
