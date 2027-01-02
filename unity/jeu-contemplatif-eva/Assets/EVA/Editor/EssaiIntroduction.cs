using System.Collections;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace Eva.Outils
{
    /// <summary>
    /// Joue l'introduction, de l'attente au devoilement, et verifie chaque etape ; puis recommence deux fois. Environ une minute et demie :
    /// le film est raccourci, les attentes accelerees. Images dans Temp/essai_introduction. Le menu lance aussi une etape seule.
    /// </summary>
    public static class EssaiIntroduction
    {
        const string Cle = "Eva.EssaiIntroduction", CleEtape = "Eva.EtapeIntroduction", Dossier = "Temp/essai_introduction";

        [MenuItem("EVA/Tester l'introduction", false, 3)] public static void Lancer() => Jouer(true, -1);
        [MenuItem("EVA/Jouer l'introduction depuis/L'attente", false, 4)] static void E0() => Jouer(false, 0);
        [MenuItem("EVA/Jouer l'introduction depuis/Le film", false, 4)] static void E1() => Jouer(false, 1);
        [MenuItem("EVA/Jouer l'introduction depuis/L'impact", false, 4)] static void E2() => Jouer(false, 2);
        [MenuItem("EVA/Jouer l'introduction depuis/Le reveil", false, 4)] static void E3() => Jouer(false, 3);
        [MenuItem("EVA/Jouer l'introduction depuis/La capsule", false, 4)] static void E4() => Jouer(false, 4);
        [MenuItem("EVA/Jouer l'introduction depuis/L'ejection", false, 4)] static void E5() => Jouer(false, 5);
        [MenuItem("EVA/Jouer l'introduction depuis/Le devoilement", false, 4)] static void E6() => Jouer(false, 6);

        static void Jouer(bool essai, int etape)
        {
            if (EditorApplication.isPlaying || !EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            EditorSceneManager.OpenScene(ConstruireScenes.Chemin(ConstruireScenes.S1));
            SessionState.SetBool(Cle, essai); SessionState.SetInt(CleEtape, etape); EditorApplication.isPlaying = true;
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Demarrer()
        {
            int e = SessionState.GetInt(CleEtape, -1); SessionState.SetInt(CleEtape, -1); if (e >= 0) Introduction.debut = (Introduction.Etape)e;
            if (!SessionState.GetBool(Cle, false)) return;
            SessionState.SetBool(Cle, false); Joueur.Instance.StartCoroutine(Essai());
        }

        static int fautes, controles;
        static void Verifier(bool ok, string quoi) { controles++; if (ok) Debug.Log("INTRO ok : " + quoi); else { fautes++; Debug.LogError("INTRO ECHEC : " + quoi); } }
        static Joueur J => Joueur.Instance;
        static Textes T => Textes.Instance;
        static Introduction I => Introduction.Instance;
        static IEnumerator Jusqua(System.Func<bool> c, float max) { float t = Time.realtimeSinceStartup; while (!c() && Time.realtimeSinceStartup - t < max) yield return null; }
        static void Placer(Vector3 p) { var e = p - J.tete.position; e.y = 0; J.transform.position += e; }
        static void Regarder(Vector3 p) => J.tete.rotation = Quaternion.LookRotation(p - J.tete.position);
        static void Libre() { foreach (var d in J.GetComponentsInChildren<UnityEngine.InputSystem.XR.TrackedPoseDriver>()) d.enabled = false; }

        static float Image(string nom)
        {
            Directory.CreateDirectory(Dossier); const int l = 960, h = 900; var rt = new RenderTexture(l, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 };
            var g = new GameObject("Vue"); var c = g.AddComponent<Camera>(); c.CopyFrom(J.tete.GetComponent<Camera>()); c.stereoTargetEye = StereoTargetEyeMask.None; c.targetTexture = rt; c.fieldOfView = 84; g.transform.SetPositionAndRotation(J.tete.position, J.tete.rotation); c.Render();
            RenderTexture.active = rt; var t = new Texture2D(l, h, TextureFormat.RGB24, false); t.ReadPixels(new Rect(0, 0, l, h), 0, 0); t.Apply(); RenderTexture.active = null; if (nom != "") File.WriteAllBytes($"{Dossier}/{nom}.jpg", t.EncodeToJPG(88));
            float m = (float)t.GetPixels32().Average(p => (p.r + p.g + p.b) / 765.0); c.targetTexture = null; Object.Destroy(g); Object.Destroy(rt); Object.Destroy(t); return m;
        }

        static IEnumerator Clic(Main m) { m.simuleClic = true; yield return null; m.simuleClic = false; yield return null; }
        static IEnumerator Scene(string nom, int zone) { yield return Jusqua(() => UnityEngine.SceneManagement.SceneManager.GetActiveScene().name == nom && J.Pret, 25f); Verifier(UnityEngine.SceneManagement.SceneManager.GetActiveScene().name == nom && J.Pret && J.ZoneActive == zone, "menu : " + nom); }

        static IEnumerator Essai()
        {
            fautes = controles = 0; float debut = Time.realtimeSinceStartup;
            // 0. Attente
            yield return Jusqua(() => Menu.Instance.Actuelle == Menu.Page.Titre, 30f); Libre(); J.tete.position = J.transform.position + new Vector3(.4f, 1.65f, .3f); J.tete.localRotation = Quaternion.Euler(0, 25, 0); float tt = Time.time; Verifier(Menu.Instance.Actuelle == Menu.Page.Titre && Menu.Instance.titre.text == "Outrevoix" && !Menu.Instance.fond.enabled, "ouverture : le nom du jeu, sans panneau"); yield return new WaitForSeconds(1.9f); Image("00_titre"); yield return Jusqua(() => T.ConsigneVisible, 6f); Verifier(Menu.Instance.Actuelle == Menu.Page.Message && Time.time - tt > 2.5f, $"chargement de {Time.time - tt:F1} s, puis le message");
            yield return new WaitForSeconds(1f);
            Verifier(T.ConsigneVisible && !J.Pret && I.Actuelle == Introduction.Etape.Attente, "attente : consigne affichee, partie arretee"); Verifier(Menu.Instance.Actuelle == Menu.Page.Message && Menu.Instance.message.text.Contains("téléporteurs"), "message : un jeu contemplatif"); Image("00_message"); Menu.Instance.Prendre("Compris"); yield return null; Verifier(Menu.Instance.Actuelle == Menu.Page.Depart && string.Join(", ", Menu.Instance.Choix.Select(c => c.texte)) == "Jouer, Choisir une scène, Comment jouer, L'histoire, Site internet, Crédits, Quitter le jeu", "menu de lancement"); Verifier(Menu.Instance.titre.text == "Outrevoix", "nom du jeu au menu principal"); Image("00_attente"); Verifier(Sons.Instance.Actives == 0 && Menu.Instance.MusiqueJoue, "attente : seulement la musique du menu"); foreach (var (b, n) in new[] { ("Crédits", "00_credits"), ("Site internet", "00_site") }) { Menu.Instance.Prendre(b); yield return null; yield return null; Image(n); if (b == "Crédits") { Menu.Instance.Prendre("Suite"); yield return null; yield return null; Image(n + "_2"); Menu.Instance.Prendre("Précédent"); } Menu.Instance.Prendre("Retour"); } Menu.Instance.Prendre("L'histoire"); Menu.Instance.Prendre("Tout révéler"); while (Menu.Instance.Prendre("Suivant")) { } yield return null; Verifier(Menu.Instance.message.text.Contains("outrevoix.ulysse.host"), "histoire, derniere page : adresse du site"); Image("00_histoire_fin"); Menu.Instance.Prendre("Fermer"); yield return null;

            // 1. Film
            Menu.Instance.Prendre("Jouer"); yield return Jusqua(() => I.Lancee, 2f); Verifier(!Menu.Instance.Ouvert, "menu ferme au lancement"); yield return null; var p = J.PositionSalle; Verifier(new Vector2(p.x, p.z + 6.1f).magnitude < .02f && Vector3.Angle(Vector3.ProjectOnPlane(J.tete.forward, Vector3.up), Vector3.forward) < .5f, $"calibrage au lancement {p:F2}");
            yield return Jusqua(() => I.TempsFilm > .4, 8f); Verifier(I.film.isPlaying && I.ecranFilm.enabled, "film lance"); var centre = I.ecranFilm.transform.position;
            yield return Jusqua(() => T.Courante == "I-01", 4f); Verifier(T.Courante == "I-01", $"I-01 dite a {I.TempsFilm:F1} s"); yield return new WaitForSeconds(1.2f); Image("01_film"); J.tete.rotation = Quaternion.Euler(5, 20, 0); yield return null; Verifier(I.ecranFilm.transform.position == centre, "ecran fixe quand la tete tourne"); J.tete.rotation = Quaternion.identity;
            I.film.time = 33; yield return Jusqua(() => T.Courante == "I-05", 5f); Verifier(T.Courante == "I-05", $"I-05 dite a {I.TempsFilm:F1} s"); yield return new WaitForSeconds(1f); Image("02_film_rupture");
            var md = J.mainDroite.GetComponent<Main>(); md.simulee = true; md.transform.position = J.tete.position + new Vector3(.2f, -.5f, .2f); yield return new WaitForSeconds(.2f); md.simuleAction = true; yield return null; yield return null; md.simuleAction = false; yield return null; yield return null; Verifier(T.Invite.Contains("Maintenir") && I.Actuelle == Introduction.Etape.Film, "film, une pression : « " + T.Invite + " »"); Image("02b_film_passer"); md.simuleAction = true; yield return new WaitForSeconds(1.2f); md.simuleAction = false; yield return null; yield return null; Verifier(I.Actuelle == Introduction.Etape.Film, "pression trop courte : le film continue"); yield return Jusqua(() => T.Invite == "", 8f); Verifier(T.Invite == "" && I.Actuelle == Introduction.Etape.Film, "sans maintenir, le film continue");
            double tf = I.TempsFilm; Menu.Instance.Ouvrir(); for (float r = Time.realtimeSinceStartup; Time.realtimeSinceStartup - r < 1f;) yield return null; double arret = I.TempsFilm; for (float r = Time.realtimeSinceStartup; Time.realtimeSinceStartup - r < 1f;) yield return null; Verifier(System.Math.Abs(I.TempsFilm - arret) < .1 && Menu.Instance.Choix.Any(c => c.texte == "Passer l'introduction"), "menu pendant le film : il est en pause"); Image("02c_film_menu"); Menu.Instance.Prendre("Reprendre"); yield return new WaitForSeconds(1f); Verifier(I.film.isPlaying && I.TempsFilm > arret, "le film reprend");
            I.film.time = 48; yield return Jusqua(() => I.Actuelle == Introduction.Etape.Impact, 6f); Verifier(I.Actuelle == Introduction.Etape.Impact && !I.ecranFilm.enabled, "fin du film, noir");

            // 2. Impact
            yield return new WaitForSeconds(1f); Verifier(Image("") < .02f && Sons.Instance.Actives == 1, "impact dans le noir complet, un seul son"); float t0 = Time.time; yield return Jusqua(() => I.Actuelle == Introduction.Etape.Reveil, 10f); Verifier(Time.time - t0 > 6f, $"impact de {Time.time - t0 + 1:F1} s");

            // 3. Reveil
            t0 = Time.time; J.tete.rotation = Quaternion.Euler(-4, 0, 0); yield return Jusqua(() => Bandeau.Instance.Ouvert > .99f, 6f); yield return null; Verifier(Bandeau.Instance.Ouvert > .99f && Bandeau.Instance.zone.text == "Zone 1 : le parvis", "annonce avant le reveil"); Image("02d_annonce"); yield return Jusqua(() => Bandeau.Instance.Ouvert <= 0f, 6f); yield return Jusqua(() => J.Obscurite < .87f, 8f); yield return new WaitForSeconds(.7f); Image("03_paupieres_1"); yield return Jusqua(() => J.Obscurite > .99f, 3f); Verifier(Image("") < .02f, "paupieres fermees : noir");
            yield return Jusqua(() => J.Obscurite < .62f, 6f); yield return new WaitForSeconds(.8f); Image("04_paupieres_2"); yield return Jusqua(() => J.Obscurite > .99f, 4f); yield return Jusqua(() => J.Obscurite < .01f, 6f); Image("05_paupieres_3"); Verifier(I.bouton && !I.bouton.ouvert, "bouton pas encore actif");
            foreach (var id in new[] { "I-06", "I-07", "I-08", "I-09" }) { yield return Jusqua(() => T.Courante == id, 8f); Verifier(T.Courante == id, id + " dite"); if (id == "I-08") { yield return Jusqua(() => T.Complet, 4f); Image("06_appel"); } if (id != "I-08") T.ToutAfficher(); }
            yield return Jusqua(() => I.Actuelle == Introduction.Etape.Capsule, 8f); Verifier(I.Actuelle == Introduction.Etape.Capsule && I.bouton.ouvert, $"capsule libre apres {Time.time - t0:F0} s de reveil");

            // 4. Capsule
            Verifier(I.exterieur.All(r => r.forceRenderingOff), "decor exterieur masque"); yield return new WaitForSeconds(.5f); float clair = Image("07_capsule_porte");
            var ecran = Object.FindObjectsByType<Interactif>(FindObjectsSortMode.None).ToDictionary(x => x.name); Regarder(ecran["Bouton_Erreur_07"].Centre + Vector3.up * .15f); ecran["Bouton_Erreur_07"].Utiliser(); yield return new WaitForSeconds(.6f); Verifier(I.recit.annee.activeSelf, "l'annee defile"); Image("08_annee"); yield return new WaitForSeconds(2.2f); Verifier(!I.recit.annee.activeSelf, "l'annee revient a ----");
            Regarder(ecran["Bouton_Coque"].Centre + Vector3.up * .15f); ecran["Bouton_Coque"].Utiliser(); yield return new WaitForSeconds(.8f); Verifier(I.recit.breche.activeSelf, "breche ajoutee"); Image("09_breche"); T.ToutEffacer();
            foreach (var (q, noir) in new[] { (new Vector3(0, 0, -6.1f), false), (new Vector3(1.5f, 0, -5.2f), false), (new Vector3(1.8f, 0, -6.6f), false), (new Vector3(0, 0, -3.6f), true), (new Vector3(2.8f, 0, -6.1f), true) }) Verifier(I.HorsCapsule(q) > .9f == noir && (noir || I.HorsCapsule(q) == 0f), $"tete en {q:F1} : {(noir ? "noir" : "visible")}");
            Regarder(new Vector3(.2f, 1.5f, -4.5f)); Time.timeScale = 6f; yield return Jusqua(() => T.Courante == "C-07", 14f); Verifier(T.Courante == "C-07", "aide a 45 s : C-07"); yield return new WaitForSeconds(36f); Time.timeScale = 1f; Image("10_aide_bouton"); Verifier(!I.capsule.Ouverte, "jamais d'ejection automatique");

            // 5. Ejection
            T.ToutEffacer(); Regarder(new Vector3(.1f, 1.7f, -4.7f)); ecran["Bouton_Ejection"].Utiliser(); t0 = Time.time; yield return null; yield return null; Verifier(I.Actuelle == Introduction.Etape.Ejection && I.exterieur.All(r => !r.forceRenderingOff), "ejection : exterieur pret");
            yield return new WaitForSeconds(1.6f); Verifier(T.Courante == "E-01", "E-01 dite"); yield return new WaitForSeconds(2.15f); Image("11_verrous"); yield return new WaitForSeconds(3.2f); Image("12_trait"); Verifier(!I.capsule.Libre && J.limiteRayon > 0, "passage ferme avant la chute de la porte");
            yield return Jusqua(() => Time.time - t0 > 9.4f, 6f); Image("13_porte_vole"); yield return Jusqua(() => I.capsule.Libre, 4f); Verifier(Mathf.Abs(Time.time - t0 - 10.1f) < .5f, $"porte au sol a {Time.time - t0:F1} s"); Image("14_lumiere"); yield return new WaitForSeconds(2.4f); Image("15_calme");
            Verifier(I.Actuelle == Introduction.Etape.Devoilement && Shader.GetGlobalVector("_CapsuleReglage").sqrMagnitude < 1e-4f, "lumiere normale retablie"); Verifier(!Sons.Instance.MusiqueJoue, "pas de musique avant le seuil");

            // 6. Devoilement
            Placer(new Vector3(0, 0, -3.8f)); yield return new WaitForSeconds(.4f); Verifier(Sons.Instance.MusiqueJoue, "musique d'ouverture au seuil");
            Placer(new Vector3(0, 0, -2.5f)); Regarder(I.recit.anneau.position); yield return new WaitForSeconds(2.6f); Verifier(T.Courante == "P-01", "P-01 en regardant l'anneau"); Image("16_anneau");
            Time.timeScale = 6f; foreach (var id in new[] { "H-01", "H-02" }) { yield return Jusqua(() => T.Courante == id, 10f); Verifier(T.Courante == id, id + " dite sans rien toucher"); } yield return Jusqua(() => !T.Parle, 6f); Time.timeScale = 1f; Regarder(new Vector3(0, 1.6f, -6.1f)); yield return Jusqua(() => T.Courante == "P-02", 8f); Verifier(T.Courante == "P-02", "P-02 en se retournant"); yield return new WaitForSeconds(.8f); Image("17_capsule_derriere");
            Time.timeScale = 6f; yield return new WaitForSeconds(32f); Time.timeScale = 1f; Verifier(Sons.Instance.MusiqueJoue, "la boucle du parvis prend la suite");

            // Rejouer
            for (int k = 0; k < 2; k++)
            {
                float tr = Time.realtimeSinceStartup; J.Recommencer(); yield return Jusqua(() => T.ConsigneVisible, 25f); Debug.Log($"INTRO attente apres {Time.realtimeSinceStartup - tr:F1} s, consigne {T.ConsigneVisible}, page {Menu.Instance.Actuelle}"); Verifier(T.ConsigneVisible && I && !I.capsule.Ouverte && I.Actuelle == Introduction.Etape.Attente, "nouvelle partie " + (k + 2)); yield return new WaitForSeconds(1f); { float cl = Image(""); Verifier(J.Obscurite > .99f && Menu.Instance.Ouvert && cl < .12f, $"noir a l'attente, sauf le menu ({cl:F2})"); }
                I.Lancer(); yield return Jusqua(() => I.TempsFilm > .3 && I.ecranFilm.enabled, 8f); Verifier(I.ecranFilm.enabled, "film relance"); if (k == 0) I.Suivante(); else { var md2 = J.mainDroite.GetComponent<Main>(); md2.simulee = true; md2.simuleAction = false; yield return new WaitForSeconds(2.5f); md2.simuleAction = true; yield return Jusqua(() => I.Actuelle == Introduction.Etape.Impact, 4f); md2.simuleAction = false; } yield return new WaitForSeconds(.3f); Verifier(I.Actuelle == Introduction.Etape.Impact, k == 0 ? "operateur : etape suivante" : "gachette maintenue deux secondes : film passe"); I.AllerCapsule(); yield return new WaitForSeconds(1f);
                Verifier(I.Actuelle == Introduction.Etape.Capsule && J.Obscurite < .01f && I.bouton.ouvert && J.limiteRayon > 0f, "operateur : aller a la capsule"); if (k == 0) { float c2 = Image("18_rejouee"); Verifier(Mathf.Abs(c2 - clair) < .06f, $"meme lumiere qu'a la premiere partie ({clair:F2}, {c2:F2})"); I.bouton.Utiliser(); yield return new WaitForSeconds(3f); }
            }
            // Choisir une scene, en cours de partie puis au lancement.
            Menu.Instance.Ouvrir(); yield return null; Menu.Instance.Prendre("Choisir une scène"); Menu.Instance.Prendre("2. La cité"); yield return Jusqua(() => Bandeau.Instance.Ouvert > .99f && Bandeau.Instance.numero.text == "Scène 2/4", 20f); Verifier(Bandeau.Instance.Ouvert > .99f && Bandeau.Instance.numero.text == "Scène 2/4" && J.Obscurite > .99f, "annonce de la cite, sur le noir"); yield return Scene("S2_Cite", 0); Verifier(!T.Parle, "scene choisie : pas de replique de depart"); Image("19_cite");
            Menu.Instance.Ouvrir(); yield return null; Menu.Instance.Prendre("Choisir une scène"); Menu.Instance.Prendre("1. Le temple ancien"); yield return Scene("S1_TempleTerre", 0); Verifier(I && I.Actuelle == Introduction.Etape.Capsule && J.Obscurite < .01f && !Menu.Instance.Ouvert, "scene 1 choisie : reveil dans la capsule");
            J.Recommencer(); yield return Jusqua(() => T.ConsigneVisible, 25f); yield return null; Menu.Instance.Prendre("Compris"); Menu.Instance.Prendre("Choisir une scène"); Menu.Instance.Prendre("3. La lune"); yield return Scene("S3_Lune", 0); Verifier(J.Obscurite < .01f && !T.ConsigneVisible, "scene choisie des le lancement");
            Debug.Log($"INTRO termine, {controles} controles, {fautes} echec(s), {Time.realtimeSinceStartup - debut:F0} s"); EditorApplication.isPlaying = false;
        }
    }
}
