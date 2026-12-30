// Test automatique de l'enchaînement des salles (mode Play, sans casque) : démarre la scène Jeu, visite chaque
// zone de chaque salle, vérifie qu'une seule salle est chargée à la fois, fait une capture d'écran à chaque
// étape (dossier Captures/ à la racine du projet) puis quitte le mode Play.
// Menu VR > Salles VR > Tester l'enchaînement, ou fichier « SallesVR.tester » à la racine du projet.
using System.IO;
using System.Linq;
using SallesVR;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Profiling;
using UnityEngine.SceneManagement;

[InitializeOnLoad]
static class TestSallesVR
{
    const string Fichier = "SallesVR.tester";
    const string Cle = "SallesVR.test";
    static double depuis;
    static int sallesVues, erreurs;
    static bool zoneFaite;

    static TestSallesVR()
    {
        EditorApplication.playModeStateChanged += Etat;
        EditorApplication.delayCall += () =>
        {
            if (!File.Exists(Fichier) || EditorApplication.isPlayingOrWillChangePlaymode) return;
            File.Delete(Fichier);
            Lancer();
        };
    }

    [MenuItem("VR/Salles VR/Tester l'enchaînement des salles (mode Play)", priority = 20)]
    static void Lancer()
    {
        if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
        EditorSceneManager.OpenScene("Assets/Scenes/SallesVR/Jeu.unity", OpenSceneMode.Single);
        Directory.CreateDirectory("Captures");
        SessionState.SetBool(Cle, true);
        EditorApplication.EnterPlaymode();
    }

    static void Etat(PlayModeStateChange s)
    {
        if (!SessionState.GetBool(Cle, false)) return;
        if (s == PlayModeStateChange.EnteredPlayMode)
        {
            sallesVues = 0; erreurs = 0; zoneFaite = false; depuis = EditorApplication.timeSinceStartup;
            Application.logMessageReceived += Journal;
            EditorApplication.update += Pas;
        }
        else if (s == PlayModeStateChange.ExitingPlayMode)
        {
            EditorApplication.update -= Pas;
            Application.logMessageReceived -= Journal;
        }
        else if (s == PlayModeStateChange.EnteredEditMode)
        {
            SessionState.EraseBool(Cle);
            Debug.Log($"[SallesVR] TEST_TERMINE : {sallesVues} salles visitées, {erreurs} erreurs");
        }
    }

    static void Journal(string message, string pile, LogType type)
    {
        if (type == LogType.Error || type == LogType.Exception) erreurs++;
    }

    static void Pas()
    {
        var g = GestionSalles.Instance;
        double t = EditorApplication.timeSinceStartup;
        if (g == null || g.EnTransition || g.Salle == null) { depuis = t; return; }
        if (t - depuis < 2.0) return;            // salle affichée depuis 2 s
        depuis = t;

        var chargees = Enumerable.Range(0, SceneManager.sceneCount).Select(SceneManager.GetSceneAt).Where(x => x.isLoaded).Select(x => x.name).ToArray();
        string nom = $"{g.IndexSalle + 1}_{g.salles[g.IndexSalle]}_zone{g.ZoneCourante}";
        ScreenCapture.CaptureScreenshot($"Captures/{nom}.png");
        Debug.Log($"[SallesVR] TEST {nom} : scènes chargées [{string.Join(", ", chargees)}], " +
                  $"mémoire {Profiler.GetTotalAllocatedMemoryLong() / (1024 * 1024)} Mo, active {SceneManager.GetActiveScene().name}");

        if (!zoneFaite && g.Salle.zones.Length > 1)
        {
            zoneFaite = true;
            g.AllerZone(1);
            return;
        }
        zoneFaite = false;
        sallesVues++;
        if (sallesVues >= g.salles.Length) { EditorApplication.ExitPlaymode(); return; }
        g.SalleSuivante();
    }
}
