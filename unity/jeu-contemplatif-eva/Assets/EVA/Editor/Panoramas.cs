using System.Collections;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace Eva.Outils
{
    /// <summary>
    /// Vues a 360 degres de chaque lieu, prises dans le jeu en marche, habitants compris, sans texte ni bulle. Six faces par lieu dans Temp/panoramas ;
    /// site/outils/panoramas.py les assemble pour la page « Les lieux ».
    /// </summary>
    public static class Panoramas
    {
        const string Cle = "Eva.Panoramas", Dossier = "Temp/panoramas"; const int Cote = 1280;

        [MenuItem("EVA/Panoramas pour le site", false, 42)]
        static void Lancer()
        {
            if (EditorApplication.isPlaying || !EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            EditorSceneManager.OpenScene(ConstruireScenes.Chemin(ConstruireScenes.S1)); SessionState.SetBool(Cle, true); EditorApplication.isPlaying = true;
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Demarrer() { if (!SessionState.GetBool(Cle, false)) return; SessionState.EraseBool(Cle); Introduction.debut = Introduction.Etape.Devoilement; Joueur.Instance.StartCoroutine(Tout()); }

        static Joueur J => Joueur.Instance;
        static IEnumerator Pret(string scene) { float t = Time.realtimeSinceStartup; while ((UnityEngine.SceneManagement.SceneManager.GetActiveScene().name != scene || !J.Pret) && Time.realtimeSinceStartup - t < 30f) yield return null; }
        static void Placer(Vector3 p, float yeux = 1.65f) { var e = p - J.tete.position; e.y = 0; J.transform.position += e; J.tete.position = new Vector3(J.tete.position.x, J.Origine.position.y + yeux, J.tete.position.z); J.tete.rotation = J.Origine.rotation; }

        static IEnumerator Tout()
        {
            Directory.CreateDirectory(Dossier); yield return Pret(ConstruireScenes.S1); foreach (var d in J.GetComponentsInChildren<UnityEngine.InputSystem.XR.TrackedPoseDriver>()) d.enabled = false;
            yield return Vue("parvis", new Vector3(0, 0, .4f)); yield return Zone(1); yield return Vue("nef", J.Origine.position);
            foreach (var (scene, a, pa, b, pb) in new[] { (ConstruireScenes.S2, "balcon", new Vector3(0, 0, 4.9f), "place", new Vector3(0, 0, 150f)), (ConstruireScenes.S3, "esplanade", new Vector3(0, 0, 1f), "commandes", new Vector3(0, 0, 151.5f)), (ConstruireScenes.S4, "promontoire", new Vector3(0, 0, 1.2f), "temple", new Vector3(0, 0, 139.5f)) })
            {
                J.Choisir(scene); yield return null; yield return Pret(scene); yield return Vue(a, pa); if (scene == ConstruireScenes.S2) yield return Vue("atelier", new Vector3(-.4f, 0, -4.6f)); yield return Zone(1); yield return Vue(b, pb);
            }
            J.Choisir(ConstruireScenes.FinRentrer); yield return null; yield return Pret(ConstruireScenes.FinRentrer); yield return Vue("rentrer", new Vector3(0, 1.62f, -6.1f));
            J.Choisir(ConstruireScenes.FinRester); yield return null; yield return Pret(ConstruireScenes.FinRester); yield return new WaitForSeconds(3f); yield return Vue("rester", J.tete.position);
            Debug.Log("PANORAMAS termine"); EditorApplication.isPlaying = false;
        }
        static IEnumerator Zone(int z) { J.Partir("", z, false); yield return new WaitForSeconds(.2f); while (!J.Pret) yield return null; }

        static IEnumerator Vue(string nom, Vector3 ou)
        {
            Placer(ou); foreach (var h in new[] { J.mainGauche, J.mainDroite }) h.gameObject.SetActive(false); yield return new WaitForSeconds(2.2f);
            var rt = new RenderTexture(Cote, Cote, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 }; var g = new GameObject("Pano"); var c = g.AddComponent<Camera>(); c.CopyFrom(J.tete.GetComponent<Camera>()); c.stereoTargetEye = StereoTargetEyeMask.None; c.cullingMask &= ~(1 << LongueVue.CoucheInterface | 1 << LongueVue.CoucheEcran | 1 << LongueVue.Couche); c.targetTexture = rt; c.fieldOfView = 90f; c.aspect = 1f;
            var t = new Texture2D(Cote, Cote, TextureFormat.RGB24, false); int k = 0;
            foreach (var q in new[] { Quaternion.identity, Quaternion.Euler(0, 90, 0), Quaternion.Euler(0, 180, 0), Quaternion.Euler(0, 270, 0), Quaternion.Euler(-90, 0, 0), Quaternion.Euler(90, 0, 0) })
            { g.transform.SetPositionAndRotation(J.tete.position, J.Origine.rotation * q); c.Render(); RenderTexture.active = rt; t.ReadPixels(new Rect(0, 0, Cote, Cote), 0, 0); t.Apply(); File.WriteAllBytes($"{Dossier}/{nom}_{k++}.png", t.EncodeToPNG()); }
            RenderTexture.active = null; c.targetTexture = null; Object.Destroy(g); Object.Destroy(rt); Object.Destroy(t); foreach (var h in new[] { J.mainGauche, J.mainDroite }) h.gameObject.SetActive(true); Debug.Log("PANORAMAS " + nom);
        }
    }
}
