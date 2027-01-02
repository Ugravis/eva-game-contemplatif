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
            SessionState.SetBool(Cle, false); Introduction.sauter = true;      // l'introduction a son propre essai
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
                // Les fins n'ont pas de dalle : elles attendent le geste du joueur, puis le noir, l'ecran de fin, le bouton. Ici, l'introduction est sautee.
                yield return Geste(fin == ConstruireScenes.FinRentrer); var m = Menu.Instance; float t0 = Time.time; while (!m.FinPrete && Time.time - t0 < 90f) yield return null; float duree = Time.time - t0;
                Verifier(m.FinPrete && SceneManager.GetActiveScene().name == fin, $"{fin} : ecran de fin {duree:F0} s apres le geste"); Verifier(m.Prendre("Revenir au menu"), "bouton : revenir au menu");
                t0 = Time.time; while (SceneManager.GetActiveScene().name != ConstruireScenes.S1 && Time.time - t0 < 30f) yield return null; while (Menu.Instance.Actuelle != Menu.Page.Depart && Time.time - t0 < 60f) yield return null;
                Verifier(Menu.Instance.Actuelle == Menu.Page.Depart, "menu principal, en attente de « Jouer »"); Introduction.sauter = true; Verifier(Menu.Instance.Prendre("Jouer"), "bouton : jouer"); yield return Pret(); Verifier(SceneManager.GetActiveScene().name == ConstruireScenes.S1, $"{fin} : retour a la scene 1"); yield return new WaitForSeconds(1f);
                Aller(new Vector3(0, 0, -6.1f)); yield return null;      // en vrai, la consigne du lancement ramene le joueur au repere
            }
            Verifier(Object.FindObjectsByType<Joueur>(FindObjectsSortMode.None).Length == 1, "un seul joueur apres deux tours");
            Time.timeScale = 1f; Debug.Log("ESSAI termine, " + fautes + " echec(s)"); EditorApplication.isPlaying = false;
        }

        /// <summary>Le geste qui finit le jeu : prendre la radio, ou lever la main.</summary>
        static IEnumerator Geste(bool rentrer)
        {
            var j = Joueur.Instance; yield return new WaitForSeconds(3f); float t0 = Time.time; var main = j.mainDroite.GetComponent<Main>(); main.simulee = true;
            if (rentrer) { var re = Object.FindFirstObjectByType<RecitRetour>(); while (!re.Repond && Time.time - t0 < 10f) { main.transform.position += re.radio.transform.position - main.PoseTenue.position; yield return null; main.simulePrise = true; yield return null; yield return null; if (!re.Repond) { main.simulePrise = false; yield return null; } } Verifier(re.Repond, "radio prise"); main.simulePrise = false; yield return null; }
            else { var re = Object.FindFirstObjectByType<RecitAube>(); while (!re.reponse.ouvert && Time.time - t0 < 40f) yield return null; yield return new WaitForSeconds(.5f); t0 = Time.time; while (!re.Salue && Time.time - t0 < 6f) { float y = Time.time - t0 < 1f ? -.6f : .12f; main.transform.position += j.tete.position + j.tete.forward * .4f + j.tete.right * .25f + Vector3.up * y - main.PoseTenue.position; yield return null; } Verifier(re.Salue, "salut rendu"); }
            main.simulee = false;
        }

        static IEnumerator Pret() { float t = Time.realtimeSinceStartup; while (!Joueur.Instance.Pret && Time.realtimeSinceStartup - t < 40f) yield return null; if (!Joueur.Instance.Pret) Verifier(false, "joueur pret en moins de 40 s"); yield return null; }

        static IEnumerator Capsule()
        {
            var j = Joueur.Instance; var c = Object.FindFirstObjectByType<Capsule>();
            var p = j.PositionSalle;
            Verifier(new Vector2(p.x, p.z + 6.1f).magnitude < .9f, $"reveil dans la capsule {p:F2}"); Verifier(p.y > 1.2f && p.y < 2f, $"hauteur des yeux {p.y:F2} m");
            for (int k = 0; k < 60; k++) j.Deplacer(Vector3.forward * .1f);
            Verifier(j.PositionSalle.z < -4.5f, "porte fermee : le joystick ne fait pas sortir de la capsule");
            var rig = j.transform.position; Aller(new Vector3(0, 0, -4f)); var pose = j.transform.position; yield return null; yield return null; Verifier(j.transform.position == pose, "marche reelle : le decor ne recule jamais"); j.transform.position = rig;
            c.Ejecter(); float t0 = Time.time; while (!c.Libre && Time.time - t0 < 15f) yield return null; yield return null;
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
            float t0 = Time.time; Aller(cible.transform.position); yield return null; yield return null;      // chrono des l'arrivee : une image longue ne le fausse pas
            var avant = j.PositionSalle;
            while (!j.EnTransition && Time.time - t0 < 7f) yield return null;
            float attente = Time.time - t0, voulu = cible ? cible.duree : 2f;
            yield return Pret();
            var ecart = j.PositionSalle - avant; ecart.y = 0;
            bool ok = SceneManager.GetActiveScene().name == scene && j.ZoneActive == zone && ecart.magnitude < .05f && Mathf.Abs(attente - voulu - .2f) < .45f;
            Verifier(ok, $"{SceneManager.GetActiveScene().name} zone {j.ZoneActive + 1}, attendu {scene} zone {zone + 1}, ecart {ecart.magnitude * 100:F1} cm, charge {attente:F1} s, tete a {j.PositionSalle.y:F2} m");
            // Rester sur la dalle d'arrivee ne doit pas renvoyer.
            yield return new WaitForSeconds(2.6f);
            if (j.EnTransition || j.ZoneActive != zone) Verifier(false, "l'arrivee sur une dalle ne renvoie pas");
        }
    }
}
