using System.Collections;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace Eva.Outils
{
    /// <summary>
    /// Joue la scene 1 toute seule et verifie textes, gestes, points et sons. Les mains sont simulees. Environ une minute.
    /// Resultat dans la console, images dans Temp/essai_narration.
    /// </summary>
    public static class EssaiNarration
    {
        const string Cle = "Eva.EssaiNarration", Dossier = "Temp/essai_narration";

        [MenuItem("EVA/Tester les textes et les interactions", false, 2)]
        public static void Lancer()
        {
            if (EditorApplication.isPlaying || !EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            EditorSceneManager.OpenScene(ConstruireScenes.Chemin(ConstruireScenes.S1));
            SessionState.SetBool(Cle, true); EditorApplication.isPlaying = true;
        }

        /// <summary>Une image par objet et par main, tenu devant les yeux : pour juger les prises d'un coup d'oeil.</summary>
        [MenuItem("EVA/Planche des prises", false, 5)]
        static void Planche() { SessionState.SetBool(Cle + "Planche", true); Lancer(); }

        static IEnumerator Prises(Main droite, Main gauche)
        {
            foreach (var f in Directory.Exists(Dossier + "_prises") ? Directory.GetFiles(Dossier + "_prises", "*.jpg") : new string[0]) File.Delete(f);
            Object.FindFirstObjectByType<Capsule>().Ouvrir(); yield return new WaitForSeconds(.3f); yield return Tenir(0); J.Partir("", 1); yield return new WaitForSeconds(.2f); while (!J.Pret) yield return null; yield return Tenir(1);
            IEnumerator Tenir(int zone)
            {
                var place = zone == 0 ? new Vector3(0, 0, -.5f) : new Vector3(0, 0, 152f); J.limiteRayon = 0f;
                foreach (var o in Interactif.Tous.Where(i => i.geste == Geste.Saisir).OrderBy(i => i.name).ToArray()) foreach (var m in new[] { droite, gauche })
                {
                    T.ToutEffacer(); (m == droite ? gauche : droite).transform.position = Vector3.down * 5f; m.simulePrise = false; Placer(new Vector3(o.Centre.x, 0, o.Centre.z - .4f)); yield return null;
                    m.transform.rotation = Quaternion.identity; m.transform.rotation = Quaternion.LookRotation(Vector3.down, Vector3.forward) * Quaternion.Inverse(m.PoseTenue.rotation) * m.transform.rotation; m.transform.position += o.Centre + Vector3.up * (o.GetComponent<Livre>() ? .03f : o.taille.y * .5f) - m.PoseTenue.position; yield return null;
                    m.simulePrise = true; yield return null; yield return null; if (!o.Tenu) { Verifier(false, "planche, prise : " + o.name); continue; }
                    Placer(place); var but = Quaternion.LookRotation(new Vector3(m.gauche ? .3f : -.3f, .2f, .9f), new Vector3(0, .9f, .1f)); m.transform.rotation = but * Quaternion.Inverse(m.PoseTenue.rotation) * m.transform.rotation; m.transform.position += J.tete.position + new Vector3(0, -.12f, .42f) - m.PoseTenue.position; Regarder(J.tete.position + new Vector3(0, -.12f, .42f)); yield return new WaitForSeconds(.45f);
                    Image("../essai_narration_prises/" + o.name + (m.gauche ? "_G" : "_D") + "1", 45);
                    var oeil = new Pose(J.tete.position, J.tete.rotation); var cible = m.PoseTenue.position; J.tete.position = cible + new Vector3(m.gauche ? .42f : -.42f, .12f, -.05f); Regarder(cible); Image("../essai_narration_prises/" + o.name + (m.gauche ? "_G" : "_D") + "2", 45); J.tete.SetPositionAndRotation(oeil.position, oeil.rotation); m.simulePrise = false; yield return null; yield return null;
                }
            }
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Demarrer()
        {
            if (!SessionState.GetBool(Cle, false)) return;
            SessionState.SetBool(Cle, false); Introduction.sauter = true; Joueur.Instance.StartCoroutine(Essai());
        }

        static int fautes, controles;
        static void Verifier(bool ok, string quoi) { controles++; if (ok) Debug.Log("NARRATION ok : " + quoi); else { fautes++; Debug.LogError("NARRATION ECHEC : " + quoi); } }
        static Joueur J => Joueur.Instance;
        static Textes T => Textes.Instance;
        static Interactif I(string nom) => Object.FindObjectsByType<Interactif>(FindObjectsInactive.Include, FindObjectsSortMode.None).Single(i => i.name == nom);

        static IEnumerator Jusqua(System.Func<bool> c, float max) { float t = Time.time; while (!c() && Time.time - t < max) yield return null; }

        static void Regarder(Vector3 p) => J.tete.rotation = Quaternion.LookRotation(p - J.tete.position);
        static void Placer(Vector3 p) { var e = p - J.tete.position; e.y = 0; J.transform.position += e; }

        /// <summary>Enfonce une piece a fond, du bout de l'index.</summary>
        static void Presser(Main m, Interactif i) => Doigt(m, i.Centre - i.transform.up * (i.course + .002f));

        /// <summary>Met le bout de l'index sur un point.</summary>
        static void Doigt(Main m, Vector3 p) => m.transform.position += p - m.Bout;

        static void Image(string nom, float champ = 70f)
        {
            Directory.CreateDirectory(Dossier); var cam = J.tete.GetComponent<Camera>(); const int l = 1280, h = 960;
            var rt = new RenderTexture(l, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 };
            var g = new GameObject("Vue"); var c = g.AddComponent<Camera>(); c.CopyFrom(cam); c.stereoTargetEye = StereoTargetEyeMask.None; c.targetTexture = rt; c.fieldOfView = champ; g.transform.SetPositionAndRotation(J.tete.position, J.tete.rotation); c.Render();
            RenderTexture.active = rt; var t = new Texture2D(l, h, TextureFormat.RGB24, false); t.ReadPixels(new Rect(0, 0, l, h), 0, 0); t.Apply(); RenderTexture.active = null;
            File.WriteAllBytes($"{Dossier}/{nom}.jpg", t.EncodeToJPG(90)); c.targetTexture = null; Object.Destroy(g); Object.Destroy(rt); Object.Destroy(t);
        }

        static IEnumerator Essai()
        {
            fautes = controles = 0; float debut = Time.realtimeSinceStartup;
            while (!J.Pret) yield return null;
            // La tete et les mains sont placees par l'essai.
            foreach (var d in J.GetComponentsInChildren<UnityEngine.InputSystem.XR.TrackedPoseDriver>()) d.enabled = false;
            var main = J.mainDroite.GetComponent<Main>(); var autre = J.mainGauche.GetComponent<Main>(); main.simulee = autre.simulee = true;
            J.tete.position = new Vector3(J.tete.position.x, 1.65f, J.tete.position.z);
            var loin = new Vector3(0, .9f, -5.9f); main.transform.position = autre.transform.position = loin; yield return null; yield return null;

            if (SessionState.GetBool(Cle + "Planche", false)) { SessionState.SetBool(Cle + "Planche", false); Directory.CreateDirectory(Dossier + "_prises"); yield return Prises(main, autre); Debug.Log("NARRATION planche terminee"); EditorApplication.isPlaying = false; yield break; }
            Fichier();
            foreach (var x in Object.FindObjectsByType<Interactif>(FindObjectsInactive.Include, FindObjectsSortMode.None)) if (x.action == "" || x.action.Any(q => !T.seul.font.HasCharacter(q))) Verifier(false, "action absente ou illisible : " + x.name); Verifier(true, "chaque objet a son action");
            main.transform.position = autre.transform.position = loin; foreach (var x in new[] { "Bouton_Erreur_07", "Bouton_Atterrissage", "Photo", "S1_Prise_Tasse", "Bouton_Ejection" }) { var o = I(x); var e = o.Centre; Placer(new Vector3(e.x * .35f, 0, -6.2f + (e.z + 6.2f) * .3f)); yield return Bulle_(o, "0_bulle_" + x); }
            yield return Capsule(main, autre, loin);
            yield return Files();
            yield return Parvis(main, autre);
            yield return Temple(main, autre);
            yield return Nef(main, autre);
            Debug.Log($"NARRATION termine, {controles} controles, {fautes} echec(s), {Time.realtimeSinceStartup - debut:F0} s");
            EditorApplication.isPlaying = false;
        }

        static void Fichier()
        {
            var larges = 0f; string pire = ""; int trop = 0;
            foreach (var r in T.Toutes)
            {
                var v = T.voix.FirstOrDefault(x => x.nom == r.voix); if (v == null) { Verifier(false, "voix inconnue pour " + r.id); continue; }
                bool f = v.portrait; var s = Textes.Preparer(r.texte, f, null); var lignes = s.Split('\n');
                if (lignes.Length > Textes.LignesMax || lignes.Any(l => l.Length - l.Count(q => q == '\u00A0') / 2 > Textes.LettresParLigne)) { trop++; Debug.LogError(r.id + " : " + s); }
                var z = f ? T.figure : T.seul; float l1 = z.GetPreferredValues(s).x / z.rectTransform.sizeDelta.x; if (l1 > larges) { larges = l1; pire = r.id; }
                foreach (char c in s) if (c != '\n' && !z.font.HasCharacter(c)) Verifier(false, $"lettre absente de la police : {c} ({r.id})");
            }
            Verifier(trop == 0, T.Toutes.Count() + " repliques, trois lignes de 28 lettres au plus");
            Verifier(larges <= 1f, $"texte dans son cadre, au plus large {larges * 100:F0} % ({pire})");
        }

        static IEnumerator Capsule(Main main, Main autre, Vector3 loin)
        {
            Verifier(Sons.Instance.LieuActif == "Capsule", "ambiance de la capsule"); Verifier(!Sons.Instance.MusiqueJoue, "pas de musique dans la capsule");
            // Points : tous ceux de la capsule, et rien de l'exterieur.
            Regarder(I("Bouton_Erreur_07").Centre + Vector3.up * .1f); yield return new WaitForSeconds(.8f);
            bool Dedans(Interactif i) => Vector2.Distance(new Vector2(i.PointMonde.x, i.PointMonde.z), new Vector2(0, -6.1f)) < 2.7f; int n = Interactif.Tous.Count(i => i.visibilite > .5f); Verifier(n >= 13 && Interactif.Tous.All(i => i.visibilite > .5f == (Dedans(i) && i.Disponible)), n + " points visibles, tous ceux de la capsule"); Image("1_points_capsule"); for (int k = 0; k < 5; k++) yield return null;      // laisse passer la lenteur de la capture

            // Toucher : reponse immediate, puis replique, et trace.
            var ecran = I("Bouton_Erreur_07"); int fois = 0; ecran.Utilise += _ => fois++;
            Doigt(main, ecran.Centre + ecran.transform.up * .002f); yield return null; yield return null; Verifier(fois == 0 && ecran.Enfonce > 0f, "bouton effleure : il bouge sans declencher"); Image("1b_bouton", 30);
            Presser(main, ecran); float t0 = Time.time; yield return Jusqua(() => ecran.Eclat > .9f, 1f); Verifier(Time.time - t0 < .15f, $"ecran touche : lumiere en {(Time.time - t0) * 1000:F0} ms, image de {Time.smoothDeltaTime * 1000:F0} ms");
            yield return new WaitForSeconds(.3f); Verifier(fois == 1, "main posee : une seule reponse"); main.transform.position = loin;
            yield return Jusqua(() => T.Courante == "C-02", 3f); Verifier(T.Courante == "C-02", "replique C-02 apres l'ecran");
            yield return new WaitForSeconds(.5f); int a = T.seul.maxVisibleCharacters; Verifier(a > 3 && !T.Complet, $"ecriture lettre par lettre ({a} lettres apres 0,5 s)"); Image("2_ordinateur");
            T.ToutAfficher(); yield return null; Verifier(T.Complet, "gachette : tout le texte d'un coup");
            yield return Jusqua(() => !T.Parle, 5f); Verifier(!T.Parle, "le texte s'efface seul");
            yield return Appuyer(main, ecran); main.transform.position = loin; yield return Jusqua(() => T.Courante == "C-02", 3f); Verifier(fois == 2 && T.Courante == "C-02", "rejouable, et la replique revient");

            // Saisir : photo.
            var photo = I("Photo"); var place = photo.Centre; Placer(new Vector3(-.95f, 0, -6.75f)); Regarder(place); main.transform.position = loin; main.transform.rotation = Quaternion.Euler(-25, J.tete.eulerAngles.y, 0); yield return new WaitForSeconds(.5f); Image("3_photo_en_place");
            main.transform.position += photo.Centre - main.PoseTenue.position; yield return null; main.simulePrise = true; yield return null; yield return null; Verifier(photo.Tenu, "photo saisie"); yield return new WaitForSeconds(.3f); var prise = Relative(main, photo.transform);
            var tenue = J.tete.position + J.tete.forward * .36f - J.tete.up * .1f + J.tete.right * .05f;
            for (float t = 0; t < 1f; t += Time.deltaTime / .5f) { main.transform.position = Vector3.Lerp(main.transform.position, tenue, t); yield return null; }
            yield return new WaitForSeconds(.4f); main.transform.rotation = Quaternion.Euler(10, J.tete.eulerAngles.y + 50, 35); yield return null; yield return null; var suite = Relative(main, photo.transform);
            Verifier(Vector3.Distance(prise.position, suite.position) < .002f && Quaternion.Angle(prise.rotation, suite.rotation) < .5f, "la photo reste calee dans la main"); Verifier(Vector3.Distance(photo.Centre, main.PoseTenue.position) < .1f, "photo dans la main"); Image("4_photo_en_main");
            yield return Jusqua(() => T.Courante == "C-03", 3f); Verifier(T.Courante == "C-03", "replique C-03 pendant la prise"); yield return new WaitForSeconds(1.2f); Image("5_texte_joueur");
            main.simulePrise = false; yield return null; yield return null; Verifier(!photo.Tenu, "photo lachee"); yield return new WaitForSeconds(1.2f);
            Verifier(photo.Centre.y > -.3f && photo.Centre.y < .95f, $"photo arretee par le sol de la capsule, hauteur {photo.Centre.y:F2} m"); main.transform.position = loin;
            var pose = photo.Centre; yield return new WaitForSeconds(5.5f); Verifier(Vector3.Distance(photo.Centre, pose) < .05f && photo.Disponible, "photo posee : elle reste ou elle est");

            // Sur PC : regarder et appuyer sur Entree, sans les mains.
            T.ToutEffacer(); Regarder(photo.Centre); yield return null; var pc = Interactions.Instance; pc.Entree(J.tete); yield return new WaitForSeconds(.6f); Verifier(photo.Tenu, "Entree : photo prise"); Image("14_pc_recto");
            pc.Entree(J.tete); yield return new WaitForSeconds(.6f); Verifier(photo.Tenu, "Entree : photo retournee"); Image("15_pc_verso"); pc.Entree(J.tete); yield return null; Verifier(!photo.Tenu, "Entree : photo lachee");
            yield return new WaitForSeconds(1f); var autreEcran = I("Bouton_Coque"); Regarder(autreEcran.Centre); yield return null; pc.Entree(J.tete); Verifier(autreEcran.DejaUtilise, "Entree : ecran utilise");

            // Regarder ne sert plus dans la capsule : tout s'y prend ou s'y touche.
            Verifier(!Interactif.Tous.Any(x => x.geste == Geste.Regarder && !x.name.StartsWith("Fresque") && x.name != "Statue_Regard" && x.name != "Foyer_Regard"), "regard : seulement les fresques, la statue et le feu");
            T.ToutEffacer(); foreach (var nom in new[] { "S1_Prise_Tasse", "S1_Prise_Plante", "S1_Prise_Extincteur", "S1_Prise_Fiche" }) yield return Attraper(main, nom, loin, nom.EndsWith("Fiche") ? "6_fiche_en_main" : null);
            yield return Jusqua(() => T.Courante == "C-04", 8f); Verifier(T.Courante == "C-04", "replique C-04, fiche en main"); T.ToutEffacer();
            // Main fermee un peu trop tot : la prise se fait quand meme en arrivant.
            var tasse = I("S1_Prise_Tasse"); main.transform.position += tasse.Centre + Vector3.up * .3f - main.PoseTenue.position; yield return null; main.simulePrise = true; yield return null; main.transform.position += tasse.Centre - main.PoseTenue.position; yield return null; yield return null;
            Verifier(tasse.Tenu, "main fermee trop tot : objet pris quand meme"); main.simulePrise = false; yield return null; main.transform.position = loin; yield return null;

            // Tourner : objet d'essai, cale a 30 degres.
            var g = new GameObject("Essai_Tourner"); g.SetActive(false); g.transform.position = new Vector3(0, 1.2f, -6.4f); var tour = g.AddComponent<Interactif>(); tour.geste = Geste.Tourner; tour.taille = Vector3.one * .4f; tour.angleCible = 30f; g.SetActive(true); bool cale = false; tour.Cale += _ => cale = true;
            void Bord(float deg) => main.transform.position += g.transform.position + Quaternion.Euler(0, deg, 0) * Vector3.forward * .2f - main.PoseTenue.position;
            Bord(0); yield return null; main.simulePrise = true; yield return null; yield return null;
            for (int d = 0; d <= 27; d++) { Bord(d); yield return null; }
            yield return null; Verifier(cale && Mathf.Abs(Mathf.DeltaAngle(g.transform.eulerAngles.y, 30f)) < .1f, $"objet tourne, cale a {g.transform.eulerAngles.y:F1} degres"); main.simulePrise = false; yield return null; Object.Destroy(g); main.transform.position = loin;

            // Bouton, porte, ambiance du parvis.
            Placer(new Vector3(.5f, 0, -5.9f)); T.ToutEffacer(); var c = Object.FindFirstObjectByType<Capsule>(); var pup = Object.FindFirstObjectByType<Pupitre>();
            foreach (var (bp, id) in new[] { ("Bouton_Air", "C-09"), ("Bouton_Cap", "C-10"), ("Bouton_Temps", "C-11"), ("Bouton_Atterrissage", "C-08") })
            {
                var pb = I(bp); Placer(new Vector3(pb.Centre.x * .45f, 0, -6.1f)); Regarder(pb.Centre + Vector3.up * .15f); var q = pup.aiguilles.Select(z => z.localRotation).ToArray(); yield return Appuyer(main, pb); main.transform.position = loin; float ec = 0f; for (float t = 0f; t < .9f; t += Time.deltaTime) { ec = Mathf.Max(ec, pup.aiguilles.Select((z, k) => Quaternion.Angle(z.localRotation, q[k])).Max()); yield return null; } if (id != "C-08") Verifier(ec > 15f, "aiguille en mouvement : " + bp); Image("1e_" + bp);
                yield return Jusqua(() => T.Courante == id, 4f); Verifier(T.Courante == id, bp + " : " + id); yield return new WaitForSeconds(.5f); T.ToutEffacer();
            }
            Placer(new Vector3(-1.0f, 0, -6.6f)); Regarder(I("Bouton_Cap").Centre); yield return null; Image("1c_pupitre", 32);
            yield return Extincteur_(main, loin);
            Placer(new Vector3(.5f, 0, -5.9f)); yield return Appuyer(main, I("Bouton_Ejection")); Regarder(I("Bouton_Ejection").Centre); Image("1d_ejection"); Verifier(c.Ouverte, "bouton touche du doigt");
            main.transform.position = loin; yield return new WaitForSeconds(2f); Verifier(!c.Libre && J.limiteRayon > 0f, "porte encore fermee pendant les verrous"); yield return Jusqua(() => c.Libre, 12f); yield return null; Verifier(J.limiteRayon == 0f, "porte ejectee");
            var er = I("Bouton_Erreur_07"); Placer(new Vector3(er.Centre.x, 0, -5.9f)); int deja = 0; er.Utilise += _ => deja++; yield return null; yield return Appuyer(main, er); main.transform.position = loin; Regarder(er.Centre); yield return new WaitForSeconds(.4f); Image("29_ecrans_apres_ejection"); Verifier(deja == 1 && er.Disponible, "porte ejectee : les ecrans repondent encore"); Verifier(!Object.FindFirstObjectByType<RecitScene1>().bouton.Disponible, "porte ejectee : le bouton ne sert plus"); Verifier(!Sons.Instance.MusiqueJoue, "pas de musique juste apres la porte");
            // Bandeau, puis fil de l'histoire sans toucher a rien.
            T.ToutEffacer(); Placer(new Vector3(0, 0, -3f)); Regarder(new Vector3(0, 2.2f, 20)); var ba = Bandeau.Instance; ba.Oublier(); J.Noir(true); J.StartCoroutine(ba.Annoncer(ConstruireScenes.S1, 0)); yield return Jusqua(() => ba.Ouvert > .99f, 8f); float ouverte = Time.time; Verifier(ba.Ouvert > .99f && ba.numero.text == "Scène 1/4" && ba.texte.text == "Le temple ancien" && ba.zone.text == "Zone 1 : le parvis", "annonce : " + ba.numero.text + " / " + ba.texte.text + " / " + ba.zone.text); Image("35_bandeau"); yield return Jusqua(() => ba.Ouvert < .99f, 9f); Verifier(Time.time - ouverte > 2.7f, $"annonce lisible {Time.time - ouverte:F1} s"); yield return Jusqua(() => ba.Ouvert <= 0f, 3f); Verifier(ba.Ouvert <= 0f, "annonce refermee"); J.Noir(false);
            Time.timeScale = 4f; yield return Jusqua(() => T.Courante == "H-01", 40f); Verifier(T.Courante == "H-01", "Naem parle sans rien toucher"); yield return Jusqua(() => T.Courante == "H-02", 30f); Verifier(T.Courante == "H-02", "le joueur comprend que le lieu est habite"); Time.timeScale = 1f; T.ToutEffacer();
            yield return Menu_(main, loin);
        }

        /// <summary>Extincteur en main, gachette : la poudre sort. Lampe de poche : la gachette l'eteint.</summary>
        static IEnumerator Extincteur_(Main main, Vector3 loin)
        {
            T.ToutEffacer(); var o = I("S1_Prise_Extincteur"); var x = o.GetComponent<Extincteur>(); Placer(o.Centre + new Vector3(.5f, 0, -.1f)); main.transform.rotation = Quaternion.identity; main.transform.position += o.Centre + Vector3.up * .1f - main.PoseTenue.position; yield return null; main.simulePrise = true; yield return null; yield return null; Verifier(o.Tenu, "extincteur saisi");
            Placer(new Vector3(0, 0, -6.4f)); Regarder(new Vector3(-1.4f, 1.1f, -6.9f)); var vers = Quaternion.LookRotation(J.tete.forward, Vector3.up); main.transform.rotation = vers * Quaternion.Inverse(main.PoseTenue.rotation) * main.transform.rotation; main.transform.position += J.tete.position + J.tete.forward * .5f + J.tete.right * .14f - J.tete.up * .2f - main.PoseTenue.position; yield return new WaitForSeconds(.7f);
            var b = Interactions.Instance.bulle; Verifier(b.Objet == o && b.texte.text == "Gâchette : pulvériser", "bulle en main : " + b.texte.text); Image("36_extincteur"); yield return Jusqua(() => T.Courante == "C-12", 3f); Verifier(T.Courante == "C-12", "replique C-12");
            Verifier(!x.Crache, "sans gachette, rien ne sort"); main.simuleAction = true; yield return new WaitForSeconds(.7f); Verifier(x.Crache && x.jet.particleCount > 12, $"gachette : {x.jet.particleCount} bouffees"); Image("37_poudre"); main.simuleAction = false; yield return null; yield return null; Verifier(!x.Crache, "gachette relachee : le jet s'arrete");
            {   // Le feu de la console : il attend l'extincteur, et ne s'eteint que sous la poudre.
                var feu = Object.FindFirstObjectByType<Foyer>(); T.ToutEffacer(); Placer(new Vector3(.6f, 0, -6.4f)); Regarder(feu.transform.position + Vector3.up * .1f); yield return null; Image("37b_feu"); yield return new WaitForSeconds(1f); Verifier(feu.Force > .9f && !feu.Eteint, "le feu brule tant qu'on n'y touche pas"); Verifier(feu.flammes.All(q => q.enabled && Vector3.Distance(q.bounds.center, feu.transform.position) < .4f && Vector3.Distance(feu.fumee.transform.position, feu.transform.position) < .3f), "flammes et fumee devant la grille");
                void Braquer() { main.transform.position += J.tete.position + J.tete.forward * .45f + J.tete.right * .05f - J.tete.up * .15f - main.PoseTenue.position; var r = Quaternion.FromToRotation(x.jet.transform.forward, feu.transform.position - x.jet.transform.position); main.transform.rotation = r * main.transform.rotation; }
                main.simuleAction = true; for (float t = 0; t < 3.5f && !feu.Eteint; t += Time.deltaTime) { Braquer(); yield return null; if (t > 1f && t - Time.deltaTime <= 1f) Image("37c_feu_poudre"); } main.simuleAction = false; Verifier(feu.Eteint, $"la poudre eteint le feu ({feu.Force:F2})"); yield return Jusqua(() => T.Courante == "C-16", 4f); Verifier(T.Courante == "C-16", "replique C-16"); Image("37d_feu_eteint");
            }
            main.simulePrise = false; yield return null; main.transform.position = loin; T.ToutEffacer(); yield return new WaitForSeconds(.3f);
        }

        /// <summary>Menu en pleine partie : le temps s'arrete, le rayon vise, la gachette valide.</summary>
        static IEnumerator Menu_(Main main, Vector3 loin)
        {
            var m = Menu.Instance; Placer(new Vector3(0, 0, -2f)); Regarder(new Vector3(0, 1.65f, 20)); m.Ouvrir(); float t = Time.time; IEnumerator Images(int k) { for (; k > 0; k--) yield return null; }
            yield return Images(4); Verifier(m.Actuelle == Menu.Page.Jeu && Time.timeScale == 0f && AudioListener.pause && Time.time == t, "menu ouvert, jeu arrete"); string s = string.Join(", ", m.Choix.Select(c => c.texte)); Verifier(s == "Reprendre, Recommencer, Choisir une scène, Comment jouer, À propos, Quitter le jeu", "menu : " + s);
            void Viser(int k) { var o = Menu.Epaule(false); main.transform.position += o + (m.Milieu(k) - o).normalized * .45f - main.PoseTenue.position; } IEnumerator Clic(int k) { Viser(k); yield return Images(2); main.simuleClic = true; yield return null; main.simuleClic = false; yield return Images(2); }
            Viser(2); yield return Images(3); Image("38_menu"); yield return Clic(2); Verifier(m.Actuelle == Menu.Page.Scenes && m.Choix.Count == 5, "menu : liste des scenes"); Image("39_menu_scenes"); yield return Clic(4); Verifier(m.Actuelle == Menu.Page.Jeu, "menu : retour");
            yield return Clic(1); Verifier(m.Actuelle == Menu.Page.Confirmer, "menu : recommencer demande une confirmation"); Image("40_menu_confirmer"); yield return Clic(0); Verifier(m.Actuelle == Menu.Page.Jeu, "menu : non, continuer");
            yield return Clic(3); Verifier(m.Actuelle == Menu.Page.Message && m.titre.text == "Comment jouer", "menu : comment jouer"); Image("40a_menu_comment"); yield return Clic(0); Verifier(m.Actuelle == Menu.Page.Jeu, "menu : retour de comment jouer"); yield return Clic(5); Verifier(m.Actuelle == Menu.Page.Sortie, "menu : quitter demande une confirmation"); Image("40a_menu_quitter"); yield return Clic(0); Verifier(m.Actuelle == Menu.Page.Jeu, "menu : non, rester");
            // Annexes : l'histoire en pages, le site, les credits. Chaque texte tient dans le ciel, et le retour ramene a la pause.
            yield return Clic(4); Verifier(m.Actuelle == Menu.Page.APropos && m.Choix.Count == 4, "menu : a propos"); Image("40b_menu_apropos"); IEnumerator Lire(string nom) { yield return Images(2); var b = m.message.textBounds.size / Menu.U; Verifier(b.x < 760f && b.y < 400f, $"menu : {nom} tient dans le cadre ({b.x:F0} x {b.y:F0})"); Image("40_" + nom); }
            yield return Clic(0); yield return Lire("histoire_0"); int pages = 0; while (m.Choix.Any(c => c.texte == "Suivant" || c.texte == "Tout révéler") && pages < 20) { yield return Clic(m.Choix.ToList().FindIndex(c => c.texte == "Suivant" || c.texte == "Tout révéler")); yield return Lire("histoire_" + ++pages); } Verifier(pages == 10, $"menu : l'histoire en {pages} pages, apres l'avertissement"); yield return Clic(m.Choix.Count - 1); Verifier(m.Actuelle == Menu.Page.APropos, "menu : retour de l'histoire");
            yield return Clic(1); Verifier(m.message.text.Contains("outrevoix.ulysse.host"), "menu : adresse du site"); yield return Lire("site"); yield return Clic(0); yield return Clic(2); yield return Lire("credits"); yield return Clic(0); yield return Clic(3); Verifier(m.Actuelle == Menu.Page.Jeu, "menu : retour a la pause");
            // Plus de contact : toucher le panneau ne fait rien, seuls le rayon et la gachette comptent.
            Doigt(main, m.Milieu(0)); yield return Images(4); Verifier(m.Ouvert, "menu : toucher le panneau ne declenche rien"); Viser(0); yield return Images(3); Verifier(m.rayon.enabled && Vector3.Distance(m.rayon.GetPosition(1), m.Milieu(0)) < .03f, "menu : le rayon arrive sur la ligne visee"); yield return Clic(0);
            Verifier(!m.Ouvert && !m.rayon.enabled && Time.timeScale == 1f && !AudioListener.pause, "menu : « Reprendre » au pointeur, le jeu repart"); main.transform.position = loin; yield return null;
        }

        /// <summary>Regarde un objet sans main proche : sa bulle doit apparaitre, avec son action.</summary>
        static IEnumerator Bulle_(Interactif i, string image)
        {
            var b = Interactions.Instance.bulle; Regarder(i.PointMonde); yield return Jusqua(() => b.Objet == i && b.Opacite > .95f, 1.5f); Verifier(b.Objet == i && b.Opacite > .95f && b.texte.text == i.action, $"bulle : {i.name}, « {i.action} »{(b.Objet == i ? "" : ", montree : " + (b.Objet ? b.Objet.name : "aucune"))}"); if (image != null) Image(image);
        }

        /// <summary>Appui tenu du doigt, suivi image par image : la main se rouvre encore apres une prise, et une capture peut rendre une image tres longue.</summary>
        static IEnumerator Appuyer(Main main, Interactif i) { for (float t = 0; t < .15f; t += Mathf.Min(Time.deltaTime, .03f)) { Presser(main, i); yield return null; } }

        /// <summary>Prend un objet a 8 cm pres, le leve, puis le lache.</summary>
        static IEnumerator Attraper(Main main, string nom, Vector3 loin, string image)
        {
            var o = I(nom); Placer(o.Centre + (new Vector3(J.Origine.position.x, 0, o.Centre.z) - new Vector3(o.Centre.x, 0, o.Centre.z)).normalized * .5f); Regarder(o.Centre); main.transform.position = loin; yield return null; if (image != null) Image(image + "_avant");
            main.transform.position += o.Centre + new Vector3(0, o.taille.y / 2 + .06f, 0) - main.PoseTenue.position; yield return null; main.simulePrise = true; yield return null; yield return null; bool pris = o.Tenu; float y = o.Centre.y;
            for (int k = 0; k < 12; k++) { main.transform.position += Vector3.up * .02f; yield return null; }
            yield return new WaitForSeconds(.3f); Verifier(pris && o.Centre.y > y + .15f, "saisi et leve : " + nom); if (image != null) { Regarder(o.Centre); yield return new WaitForSeconds(.4f); Image(image); }
            main.simulePrise = false; yield return null; yield return null; Verifier(!o.Tenu, "lache : " + nom); main.transform.position = loin; yield return new WaitForSeconds(.3f);
        }

        /// <summary>Parvis : pierres, instrument, eclat flottant, table de sable, morceau d'anneau.</summary>
        static IEnumerator Parvis(Main main, Main autre)
        {
            var loin = new Vector3(0, .9f, 6f); main.transform.position = autre.transform.position = loin; T.ToutEffacer();
            foreach (var nom in new[] { "Prise_Instrument", "Parvis_Prise_Eclat" }) yield return Attraper(main, nom, loin, nom.Contains("Instrument") ? "16_instrument" : nom.Contains("Eclat") ? "17_eclat" : null);
            var ec = I("Parvis_Prise_Eclat"); yield return new WaitForSeconds(2f); Verifier(ec.Centre.y > .7f, $"eclat lache : il flotte, hauteur {ec.Centre.y:F2} m"); T.ToutEffacer();

            var ta = Object.FindFirstObjectByType<TableSable>(); Placer(new Vector3(1.75f, 0, .6f)); Regarder(ta.transform.position); yield return new WaitForSeconds(.4f); Image("18_table_sable");
            for (int l = 0; l < 7 && !ta.Finie; l++) for (float x = -.5f; x <= .5f && !ta.Finie; x += .05f) { Doigt(main, ta.transform.position + new Vector3(l % 2 == 0 ? x : -x, .03f, -.45f + l * .15f)); yield return null; if (l == 2 && Mathf.Abs(x) < .02f) { yield return new WaitForSeconds(.15f); Image("19_table_balayee"); } }
            Verifier(ta.Finie, $"table balayee a la main, {ta.Part * 100:F0} %"); main.transform.position = loin; yield return new WaitForSeconds(6.2f); Image("20_table_reliefs"); Verifier(T.Courante == "T-01", "Naem parle devant la table"); T.ToutEffacer();
            yield return Jusqua(() => ta.touche.ouvert, 20f); T.ToutEffacer(); Doigt(main, ta.transform.position + Vector3.up * .05f); yield return null; yield return null; main.transform.position = loin; yield return Jusqua(() => T.Courante == "T-01", 6f); Verifier(T.Courante == "T-01", "table touchee de nouveau : tout rejoue"); T.ToutEffacer();

            var fr = I("Fragment_Anneau"); Placer(new Vector3(2.6f, 0, 4f)); Regarder(fr.Centre); yield return null; Image("21_fragment"); yield return Appuyer(main, fr); Verifier(fr.DejaUtilise, "morceau d'anneau touche"); main.transform.position = loin;
            yield return new WaitForSeconds(3.6f); Regarder(new Vector3(0, 22, 20)); yield return null; Image("22_grand_anneau"); yield return Jusqua(() => T.Courante == "P-03", 5f); Verifier(T.Courante == "P-03", "replique P-03"); T.ToutEffacer();
            var ga = I("Gardien_Tete"); Placer(new Vector3(-2.2f, 0, 1.7f)); Regarder(ga.Centre); yield return null; Image("30_gardien"); yield return Bulle_(ga, "30b_gardien_bulle"); for (float t = 0; t < .25f; t += Mathf.Min(Time.deltaTime, .03f)) { main.transform.position += ga.Centre + ga.transform.up * .01f - main.Paume; yield return null; } Verifier(!ga.DejaUtilise, "gardien : un simple contact ne suffit pas"); for (float t = 0; t < .5f; t += Mathf.Min(Time.deltaTime, .03f)) { main.transform.position += ga.Centre + ga.transform.up * .01f - main.Paume; yield return null; } Verifier(ga.DejaUtilise, "gardien : main posee sur le front"); main.transform.position = loin; yield return Jusqua(() => T.Courante == "P-04", 3f); Verifier(T.Courante == "P-04", "replique P-04"); Image("31_gardien_repond"); T.ToutEffacer();
        }

        /// <summary>Miroirs, cristal, pupitre, offrandes.</summary>
        static IEnumerator Nef(Main main, Main autre)
        {
            var loin = new Vector3(0, .9f, 151f); main.transform.position = autre.transform.position = loin; T.ToutEffacer(); var mi = Object.FindFirstObjectByType<Miroirs>();
            float Sombre() => Shader.GetGlobalVector("_CapsuleReglage").x; Verifier(mi.Atteint && mi.Rebonds == 3, $"rayon au depart : {mi.Rebonds} troncons, cristal nourri"); Placer(new Vector3(0, 0, 146.5f)); Regarder(new Vector3(0, 1.4f, 155)); yield return new WaitForSeconds(.5f); Image("23_rayon_depart"); Verifier(Sombre() < .01f, "nef claire au depart");
            // Prendre une poignee du troisieme miroir, devier la lumiere sur deux axes, puis la rendre au cristal.
            var m = mi.miroirs[2]; var p = m.disque.position; var bord = Miroirs.Poignee(m, 1); Placer(p + m.normale * 1.1f); Regarder(p); void Main_(Vector3 x) => main.transform.position += x - main.PoseTenue.position;
            main.transform.position = loin; yield return Bulle_(m.poignee, "24b_poignee_bulle"); Main_(p + m.normale * .02f); yield return null; main.simulePrise = true; yield return null; yield return null; Verifier(!m.poignee.Tenu, "milieu du disque : pas de prise"); main.simulePrise = false; yield return null; yield return new WaitForSeconds(.5f); main.transform.rotation = Quaternion.LookRotation(-m.normale, Vector3.up) * Quaternion.Inverse(main.PoseTenue.rotation) * main.transform.rotation; Main_(bord); yield return null; main.simulePrise = true; yield return null; yield return null; Verifier(m.poignee.Tenu, "poignee du miroir saisie");
            Vector3 Reflet() => Vector3.Reflect((p - mi.miroirs[1].disque.position).normalized, m.normale); var r0 = Reflet(); var cote = Vector3.Cross(Vector3.up, r0).normalized; Vector3 g = Vector3.zero; float tourne = 0f, leve = 0f; var hr = main.transform.rotation; IEnumerator Poignet(float lacet, float haut, int n) { float a = tourne, b = leve; for (int k = 1; k <= n; k++) { tourne = Mathf.Lerp(a, lacet, k / (float)n); leve = Mathf.Lerp(b, haut, k / (float)n); main.transform.rotation = Quaternion.AngleAxis(tourne, Vector3.up) * Quaternion.AngleAxis(-leve, Vector3.Cross(Vector3.up, m.debut).normalized) * hr; Main_(bord + g); yield return null; } yield return new WaitForSeconds(.5f); } IEnumerator Geste_(Vector3 fin, int n) { var de = g; for (int k = 1; k <= n; k++) { g = Vector3.Lerp(de, fin, k / (float)n); Main_(bord + g); yield return null; } yield return new WaitForSeconds(.5f); }
            yield return Poignet(2f, 0f, 6); Verifier(mi.Atteint, "petit tremblement : le rayon reste cale"); var n0 = m.normale; yield return Poignet(16f, 0f, 20); var n1 = m.normale; float vrai = Vector3.SignedAngle(Vector3.ProjectOnPlane(m.debut, Vector3.up), Vector3.ProjectOnPlane(n1, Vector3.up), Vector3.up); Verifier(!mi.Atteint && Mathf.Abs(vrai - 16f) < 2f, $"poignet tourne de 16 degres : le miroir aussi ({vrai:F1})"); yield return Poignet(0f, 0f, 20); Verifier(mi.Atteint, "poignet revenu : le rayon retrouve le cristal"); var fond_ = -m.normale; yield return Geste_(fond_ * .12f, 20); Verifier(!mi.Atteint && Vector3.Angle(n0, m.normale) > 8f, $"poignee poussee : le miroir pivote de {Vector3.Angle(n0, m.normale):F0} degres"); var r1 = Reflet(); yield return Geste_(fond_ * .12f + Vector3.up * .14f, 20); var r2 = Reflet(); Verifier(r2.y - r1.y > .12f, $"main vers le haut : la lumiere monte ({r2.y - r1.y:F2})");
            Image("24_miroir_tourne"); { var oeil = J.tete.rotation; var lieu = J.tete.position; Regarder(Miroirs.Poignee(m, m.tenue)); Image("24c_main_poignee", 32); J.tete.rotation = oeil; J.tete.position = lieu; } yield return new WaitForSeconds(1.8f); yield return new WaitForEndOfFrame(); Verifier(Sombre() > .6f, $"lumiere deviee : la nef s'assombrit ({Sombre():F2})"); Verifier(Shader.GetGlobalVector("_LampePos").w > .1f, "le rai devie eclaire ce qu'il touche");
            { var oeil = J.tete.rotation; var lieu = J.tete.position; var tenue = main.transform.position; J.tete.position = new Vector3(0, J.tete.position.y, 146.5f); Regarder(new Vector3(0, 1.4f, 157)); Image("24e_nef_sombre"); J.tete.position = lieu; J.tete.rotation = oeil; main.transform.position = tenue; } yield return Geste_(Vector3.zero, 24); Verifier(m.poignee.Tenu, "toujours tenu apres un grand geste"); Verifier(mi.Atteint, "geste inverse : le rayon retrouve le cristal"); main.simulePrise = false; yield return null; yield return null; Verifier(mi.Atteint, "miroir lache : il reste en place"); main.transform.position = loin;
            Placer(new Vector3(0, 0, 146.5f)); Regarder(new Vector3(0, 1.4f, 157)); yield return new WaitForSeconds(2.5f); Image("25_rayon_cristal"); Placer(new Vector3(1.2f, 0, 156.6f)); Regarder(mi.cristal.position); yield return new WaitForSeconds(.3f); Image("26_cristal");
            yield return Jusqua(() => T.Courante == "N-05", 8f); Verifier(T.Courante == "N-05", "replique N-05 quand le cristal s'allume"); T.ToutEffacer();
            foreach (var nom in new[] { "S1_Prise_Coupe_1", "S1_Prise_Coupe_2" }) yield return Attraper(main, nom, loin, null); Verifier(!Object.FindObjectsByType<Transform>(FindObjectsInactive.Include, FindObjectsSortMode.None).Any(z => z.name.Contains("Offrande_")), "autel : seulement des coupes");
            var pu = I("Pupitre"); Placer(new Vector3(-.35f, 0, 156.2f)); Regarder(pu.Centre); yield return null; Image("28_pupitre"); yield return Appuyer(main, pu); main.transform.position = loin; yield return Jusqua(() => T.Courante == "N-02", 3f); Verifier(T.Courante == "N-02", "pupitre touche : Naem revele"); T.ToutEffacer(); yield return new WaitForSeconds(.3f); yield return Appuyer(main, pu); main.transform.position = loin; yield return Jusqua(() => T.Courante == "N-02", 3f); Verifier(T.Courante == "N-02", "pupitre : rejouable"); T.ToutEffacer();
            // Coupes : tapotees dans l'ordre, un choeur repond.
            var noms = new[] { "Prise_Coupe_3", "S1_Prise_Coupe_2", "S1_Prise_Coupe_1" }; Placer(new Vector3(2.6f, 0, 147.4f)); Regarder(new Vector3(3.5f, .95f, 147.4f)); yield return null; Image("32_autel"); int notes = 0;
            foreach (var n in noms) { var o = I(n); o.Tape += _ => notes++; var haut = o.Centre + new Vector3(o.taille.x * .45f, .16f, 0); for (int k = 0; k < 30 && notes < System.Array.IndexOf(noms, n) + 1; k++) { Doigt(main, haut + Vector3.down * (k * .008f)); yield return null; } main.transform.position = loin; yield return new WaitForSeconds(.3f); }
            Verifier(notes == 3, $"coupes tapotees : {notes} notes"); yield return new WaitForSeconds(1.8f); Verifier(I(noms[0]).Eclat > .5f, "motif joue dans l'ordre : un choeur repond"); yield return Jusqua(() => T.Courante == "N-08", 4f); Verifier(T.Courante == "N-08", "replique N-08"); T.ToutEffacer();
            {      // Carnet du passeur, sur l'autel : pris, ouvert, lu, repose.
                var li = I("Livre_Passeur"); var lv = li.GetComponent<Livre>(); Placer(new Vector3(2.75f, 0, 147.6f)); Regarder(li.Centre); yield return null; Image("32b_livre"); main.transform.position += li.Centre + Vector3.up * .05f - main.PoseTenue.position; yield return null; main.simulePrise = true; yield return null; yield return null; Verifier(li.Tenu, "livre pris"); main.transform.rotation = J.tete.rotation * Quaternion.Inverse(li.transform.rotation) * main.transform.rotation; yield return null; yield return null; main.transform.position += J.tete.position + J.tete.forward * .40f - li.transform.position; yield return null; yield return null; Regarder(li.transform.position); yield return Jusqua(() => lv.Ouvert, 2f); Verifier(lv.Ouvert && lv.droite.text != "" && Livre.EnLecture == lv, "livre ouvert"); T.Dire("N-07"); yield return new WaitForSeconds(.5f); Verifier(!T.Parle && T.EnAttente("N-07"), "pendant la lecture, les repliques attendent"); yield return new WaitForSeconds(.4f); Image("32c_livre_ouvert"); main.simulePrise = false; yield return null; yield return null; Verifier(!li.Tenu, "livre repose"); yield return Jusqua(() => !lv.SePose, 2f); Verifier(lv.Ouvert && li.transform.forward.y < -.9f, $"livre pose (avant {li.transform.forward.y:F2}, ouvert {lv.Ouvert}) a plat la ou on le laisse, toujours ouvert"); main.transform.position = loin; Image("32d_livre_pose"); foreach (var (mot, place, vu) in new[] { ("page suivante", lv.Suivante, 1), ("page precedente", lv.Precedente, 0) }) { Doigt(main, li.transform.TransformPoint(place) - li.transform.forward * .2f); yield return null; for (float t = 0; t < .15f; t += Mathf.Min(Time.deltaTime, .03f)) { Doigt(main, li.transform.TransformPoint(place)); yield return null; } if (vu == 1) Image("32e_page_tourne"); main.transform.position = loin; yield return new WaitForSeconds(.8f); Verifier(lv.Vue == vu, $"{mot}, du doigt : double page {lv.Vue + 1}"); } for (float t = 0; t < .15f; t += Mathf.Min(Time.deltaTime, .03f)) { Doigt(main, li.transform.TransformPoint(lv.Fermeture)); yield return null; } main.transform.position = loin; yield return new WaitForSeconds(.7f); Verifier(!lv.Ouvert, "livre ferme du doigt"); main.transform.position = loin; yield return new WaitForSeconds(.5f); T.ToutEffacer();
            }
            var ba = I("S1_Barque"); Placer(new Vector3(-.7f, 0, 149.6f)); Regarder(ba.PointMonde); yield return null; Image("33_barque"); main.transform.position += ba.PointMonde + new Vector3(-.04f, -.06f, 0) - main.Paume; yield return null; yield return null; Verifier(ba.DejaUtilise, "barque poussee"); main.transform.position = loin; yield return Jusqua(() => T.Courante == "N-06", 3f); Verifier(T.Courante == "N-06", "replique N-06"); var bq = ba.GetComponent<Barque>(); float roule = 0f; for (float t = 0f; t < 1.4f; t += Time.deltaTime) { roule = Mathf.Max(roule, Mathf.Abs(bq.Angle)); yield return null; } Verifier(bq.lueurs.particleCount > 8, $"barque : {bq.lueurs.particleCount} lueurs"); Regarder(new Vector3(-2f, 1f, 151.5f)); Image("33b_barque_lueurs"); yield return Jusqua(() => T.Courante == "N-09", 6f); Verifier(T.Courante == "N-09", "replique N-09"); T.ToutEffacer();
            yield return Statue(main, loin);
            var eau = Object.FindFirstObjectByType<Eau>(); Placer(new Vector3(.4f, 0, 146f)); int av = eau.Lances; Regarder(new Vector3(1.4f, 0, 146.6f)); for (int k = 0; k < 40; k++) { Doigt(main, new Vector3(-3.6f + k * .18f, -.08f, 146.2f)); yield return null; } Regarder(eau.ronds.Where(r => r.enabled).Select(r => r.transform.position).DefaultIfEmpty(Vector3.zero).OrderBy(q => Vector3.Distance(q, J.tete.position)).First()); yield return new WaitForSeconds(.25f); Image("34_eau", 40); Verifier(eau.Lances > av, $"main dans l'eau : {eau.Lances - av} ronds"); main.transform.position = loin;
        }

        /// <summary>La tete du colosse suit le joueur, et la regarder le fait parler.</summary>
        static IEnumerator Statue(Main main, Vector3 loin)
        {
            var s = Object.FindFirstObjectByType<RegardStatue>(); var i = I("Statue_Regard"); Time.timeScale = 4f; Vector3 Face() => s.transform.rotation * Vector3.back;
            Placer(new Vector3(-3.6f, 0, 157f)); yield return null; yield return null; yield return Jusqua(() => !s.Bouge && s.Ecart < 6f, 60f); var a = Face(); Placer(new Vector3(3.6f, 0, 157f)); yield return null; yield return null; bool part = s.Bouge; yield return Jusqua(() => !s.Bouge && s.Ecart < 6f, 60f); var b = Face(); Time.timeScale = 1f; Verifier(part && a.x < -.05f && b.x > .05f, $"tete du colosse : elle suit le joueur, {Vector3.Angle(a, b):F0} degres");
            T.ToutEffacer(); foreach (var (nom, x, z) in new[] { ("41_statue_droite", 3.4f, 148f), ("42_statue_gauche", -3.6f, 146f) }) { Time.timeScale = 4f; Placer(new Vector3(x, 0, z)); J.tete.rotation = Quaternion.identity; yield return new WaitForSeconds(1f); yield return Jusqua(() => !s.Bouge, 60f); Time.timeScale = 1f; Regarder(i.Centre); yield return null; Image(nom, 40); }
            Regarder(i.Centre); yield return Jusqua(() => T.Courante == "A-01", 5f); Verifier(T.Courante == "A-01", "regarder la statue : replique A-01"); yield return new WaitForSeconds(1.5f); Image("43_statue_replique"); T.ToutEffacer();
        }

        static Pose Relative(Main m, Transform o) { var p = m.PoseTenue; var i = Quaternion.Inverse(p.rotation); return new Pose(i * (o.position - p.position), i * o.rotation); }

        static bool TexteFixe()
        {
            var r = J.tete.rotation; var a = J.tete.InverseTransformPoint(T.racine.position); J.tete.rotation = Quaternion.Euler(20, 140, 8); var b = J.tete.InverseTransformPoint(T.racine.position);
            J.tete.rotation = r; return (a - b).magnitude < .0005f && Mathf.Abs(Vector3.Angle(Vector3.forward, a) - Textes.SousLeRegard) < .5f;
        }

        static IEnumerator Files()
        {
            string dites = ""; System.Action<string, bool> note = (id, fin) => dites += id + (fin ? "+ " : "- "); T.Finie += note;
            T.Dire("C-06"); yield return new WaitForSeconds(.3f); T.Dire("C-07"); yield return new WaitForSeconds(.1f); Verifier(T.Courante == "C-07" && dites == "C-06- ", "l'importante interrompt la facultative");
            T.Dire("C-01"); T.Dire("E-01"); yield return new WaitForSeconds(.2f); Verifier(T.Courante == "C-07", "la facultative attend");
            T.ToutAfficher(); yield return Jusqua(() => T.Courante == "E-01", 6f); Verifier(T.Courante == "E-01", "les importantes passent d'abord");
            Verifier(!T.Dire("P-01"), "pas de pensee spontanee pendant une replique"); T.ToutEffacer(); T.Finie -= note;
            yield return null; bool un = T.Dire("P-01"); T.ToutEffacer(); Verifier(un && !T.Dire("P-02"), "20 s entre deux pensees spontanees");
            Placer(Vector3.zero); Regarder(new Vector3(0, 2, 20)); Verifier(TexteFixe(), "texte fixe dans la vue, tete tournee"); T.Dire("P-05"); yield return new WaitForSeconds(1.6f); Image("13_texte_sur_parvis"); T.ToutEffacer();
            // Un obstacle tout proche : le texte ne bouge pas, il reste a la meme distance, dessine par-dessus.
            var mur = GameObject.CreatePrimitive(PrimitiveType.Cube); mur.transform.position = J.tete.position + J.tete.forward * .75f + J.tete.up * -.3f; mur.transform.localScale = new Vector3(1.4f, .6f, .1f); Physics.SyncTransforms(); float libre = T.Recul; T.Dire("P-05"); yield return new WaitForSeconds(1.2f); Image("13b_texte_devant"); Verifier(Mathf.Abs(T.Recul - libre) < .001f && TexteFixe() && T.Recul > 1.5f, $"obstacle proche : le texte reste a {T.Recul:F2} m"); Object.Destroy(mur); T.ToutEffacer();
            yield return new WaitForSeconds(2f); Verifier(Sons.Instance.LieuActif == "Parvis" && Sons.Instance.MusiqueJoue, "parvis : musique et ambiance");
        }

        static IEnumerator Temple(Main main, Main autre)
        {
            T.ToutEffacer(); T.Dire("T-01"); Placer(new Vector3(0, 0, 0)); Regarder(new Vector3(0, 6, 20)); yield return new WaitForSeconds(.9f); Image("7_naem_signes"); yield return new WaitForSeconds(1.8f); Image("8_naem_mots_manquants"); Verifier(T.PanneauOuvert, "panneau de Naem ouvert");
            float musique = Sons.Instance.NiveauMusique; T.ToutEffacer();
            J.Partir("", 1); yield return new WaitForSeconds(.2f); while (!J.Pret) yield return null;
            Placer(new Vector3(0, 0, 156)); main.transform.position = autre.transform.position = J.tete.position + new Vector3(.3f, -.7f, 0); yield return Jusqua(() => T.Courante == "N-01", 6f); Verifier(T.Courante == "N-01", "arrivee dans la nef : N-01"); Time.timeScale = 4f; foreach (var id in new[] { "H-03", "H-04" }) { yield return Jusqua(() => T.Courante == id, 40f); Verifier(T.Courante == id, "fil de l'histoire : " + id); } Time.timeScale = 1f; T.ToutEffacer(); yield return new WaitForSeconds(1f);
            Verifier(Sons.Instance.LieuActif == "Nef", "ambiance de la nef"); T.ToutEffacer();
            var f = I("Fresque_2"); Regarder(f.Centre); yield return new WaitForSeconds(.8f); Image("9_fresque_avant");
            yield return Jusqua(() => T.Courante == "F-2", 4f); Verifier(T.Courante == "F-2", "fresque regardee, Naem raconte"); float ligne = T.figure.textInfo.characterInfo[0].baseLine; yield return new WaitForSeconds(1.4f); Image("10_fresque_naem"); yield return new WaitForSeconds(2.2f); Image("11_fresque_lisible");
            Verifier(Sons.Instance.Actives <= 16, Sons.Instance.Actives + " sources sonores, 16 au plus"); var ti = T.figure.textInfo; Verifier(ti.lineCount >= 2 && ti.lineCount <= 3, $"deux ou trois lignes dans le panneau ({ti.lineCount})"); Verifier(Mathf.Abs(ti.characterInfo[0].baseLine - ligne) < .0005f, "le texte ne bouge pas quand la deuxieme ligne commence");
            T.ToutAfficher(); yield return Jusqua(() => !T.Parle && !T.PanneauOuvert, 6f); Verifier(!T.PanneauOuvert, "panneau referme");
            Verifier(f.Eclat > .1f, "la fresque garde une trace de lumiere"); Image("12_fresque_trace");
        }
    }
}
