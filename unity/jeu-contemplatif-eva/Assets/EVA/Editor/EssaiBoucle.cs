using System.Collections;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace Eva.Outils
{
    /// <summary>
    /// Joue la boucle complete toute seule, en marchant d'une dalle a l'autre, et verifie qu'a chaque
    /// passage le joueur garde la meme place dans la salle reelle. Resultat dans la console.
    /// </summary>
    public static class EssaiBoucle
    {
        const string Cle = "Eva.Essai";

        [MenuItem("EVA/Tester la boucle de jeu", false, 1)]
        public static void Lancer()
        {
            if (EditorApplication.isPlaying || !EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            EditorSceneManager.OpenScene(ConstruireScenes.Chemin(ConstruireScenes.S1));
            SessionState.SetBool(Cle, true);
            EditorApplication.isPlaying = true;
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Demarrer()
        {
            if (!SessionState.GetBool(Cle, false)) return;
            SessionState.SetBool(Cle, false);
            Joueur.Instance.StartCoroutine(Boucle());
        }

        static int fautes;
        static void Verifier(bool ok, string quoi) { if (ok) Debug.Log("ESSAI ok : " + quoi); else { fautes++; Debug.LogError("ESSAI ECHEC : " + quoi); } }

        static IEnumerator Boucle()
        {
            fautes = 0; Time.timeScale = 3f;     // essai accelere
            var j = Joueur.Instance;
            yield return Pret();
            foreach (var fin in new[] { ConstruireScenes.FinRentrer, ConstruireScenes.FinRester })
            {
                yield return Capsule();
                Dalle(0, "", 1); yield return Passer(ConstruireScenes.S1, 1, 0);
                Dalle(1, "", 0); yield return Passer(ConstruireScenes.S1, 0, 1);
                Dalle(0, "", 1); yield return Passer(ConstruireScenes.S1, 1, 0);
                foreach (var (ici, apres) in new[] { (ConstruireScenes.S1, ConstruireScenes.S2), (ConstruireScenes.S2, ConstruireScenes.S3), (ConstruireScenes.S3, ConstruireScenes.S4), (ConstruireScenes.S4, fin) })
                {
                    if (ici != ConstruireScenes.S1) { Dalle(0, "", 1); yield return Passer(ici, 1, 0); }
                    Dalle(1, apres, 0); yield return Passer(apres, 0, 1);
                }
                Dalle(0, ConstruireScenes.S1, 0); yield return Passer(ConstruireScenes.S1, 0, 0);
            }
            Verifier(Object.FindObjectsByType<Joueur>(FindObjectsSortMode.None).Length == 1, "un seul joueur apres deux tours");
            Time.timeScale = 1f; Debug.Log("ESSAI termine, " + fautes + " echec(s)");
        }

        static IEnumerator Pret() { while (!Joueur.Instance.Pret) yield return null; yield return null; }

        static IEnumerator Capsule()
        {
            var j = Joueur.Instance; var c = Object.FindFirstObjectByType<Capsule>();
            var p = j.PositionSalle;
            Verifier(new Vector2(p.x, p.z + 6.1f).magnitude < .9f, $"reveil dans la capsule {p:F2}"); Verifier(p.y > 1.2f && p.y < 2f, $"hauteur des yeux {p.y:F2} m");
            Aller(new Vector3(0, 0, 2)); yield return null; yield return null;
            Verifier(j.PositionSalle.z < -4.5f, "porte fermee : le joueur reste dans la capsule");
            c.Ejecter(); yield return new WaitForSeconds(2f);
            Verifier(j.limiteRayon == 0 && Vector3.Distance(c.porte.position, c.poseEjectee) < .01f, "porte ejectee, sortie libre");
        }

        static Teleporteur cible;
        static void Dalle(int zone, string scene, int vers) =>
            cible = Object.FindObjectsByType<Teleporteur>(FindObjectsSortMode.None).Single(t => t.zoneDepart == zone && t.scene == scene && (scene != "" || t.zoneArrivee == vers));

        static void Aller(Vector3 monde) { var j = Joueur.Instance; var e = monde - j.tete.position; e.y = 0; j.transform.position += e; }

        static IEnumerator Passer(string scene, int zone, int depuis)
        {
            var j = Joueur.Instance;
            // Sortir d'abord de toute dalle, puis passage bref : il ne doit rien declencher.
            Aller(j.Origine.position); yield return null; yield return null;
            Aller(cible.transform.position); yield return new WaitForSeconds(.8f);
            Aller(j.Origine.position); yield return new WaitForSeconds(1.6f);
            if (j.EnTransition || cible.Charge > 0) Verifier(false, "sortir de la dalle annule");
            Aller(cible.transform.position); yield return null; yield return null;
            var avant = j.PositionSalle; float t0 = Time.time;
            while (!j.EnTransition && Time.time - t0 < 4) yield return null;
            float attente = Time.time - t0;
            yield return Pret();
            var ecart = j.PositionSalle - avant; ecart.y = 0;
            bool ok = SceneManager.GetActiveScene().name == scene && j.ZoneActive == zone && ecart.magnitude < .05f && attente > 1.8f && attente < 2.6f;
            Verifier(ok, $"{SceneManager.GetActiveScene().name} zone {j.ZoneActive + 1}, attendu {scene} zone {zone + 1}, ecart {ecart.magnitude * 100:F1} cm, charge {attente:F1} s, tete a {j.PositionSalle.y:F2} m");
            // Rester sur la dalle d'arrivee ne doit pas renvoyer.
            yield return new WaitForSeconds(2.6f);
            if (j.EnTransition || j.ZoneActive != zone) Verifier(false, "l'arrivee sur une dalle ne renvoie pas");
        }
    }
}
