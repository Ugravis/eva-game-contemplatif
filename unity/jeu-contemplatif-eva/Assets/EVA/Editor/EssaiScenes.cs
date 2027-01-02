using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace Eva.Outils
{
    /// <summary>
    /// Joue les scenes 2, 3 et 4 toutes seules : fil de l'histoire sans rien toucher, puis chaque interaction, a la main ou au regard.
    /// Images dans Temp/essai_scenes, resultat dans la console (« SCENES termine »). Environ une minute et demie par scene.
    /// </summary>
    public static class EssaiScenes
    {
        const string Cle = "Eva.EssaiScenes", Dossier = "Temp/essai_scenes";

        [MenuItem("EVA/Tester la scene 2", false, 3)] static void S2() => Lancer(ConstruireScenes.S2);
        [MenuItem("EVA/Tester la scene 3", false, 3)] static void S3() => Lancer(ConstruireScenes.S3);
        [MenuItem("EVA/Tester la scene 4", false, 3)] static void S4() => Lancer(ConstruireScenes.S4);
        [MenuItem("EVA/Tester la fin Rentrer", false, 3)] static void S5R() => Lancer(ConstruireScenes.FinRentrer);
        [MenuItem("EVA/Tester la fin Rester", false, 3)] static void S5A() => Lancer(ConstruireScenes.FinRester);

        static void Lancer(string scene)
        {
            if (EditorApplication.isPlaying || !EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            EditorSceneManager.OpenScene(ConstruireScenes.Chemin(scene)); SessionState.SetString(Cle, scene); EditorApplication.isPlaying = true;
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Demarrer() { var s = SessionState.GetString(Cle, ""); if (s == "") return; SessionState.EraseString(Cle); Joueur.Instance.StartCoroutine(Essai(s)); }

        static int fautes, controles; static string pre; static Main main, autre; static Vector3 loin;
        static void Verifier(bool ok, string quoi) { controles++; if (ok) Debug.Log("SCENES ok : " + quoi); else { fautes++; Debug.LogError("SCENES ECHEC : " + quoi); } }
        static Joueur J => Joueur.Instance; static Textes T => Textes.Instance;
        static Interactif I(string nom) => Object.FindObjectsByType<Interactif>(FindObjectsInactive.Include, FindObjectsSortMode.None).Single(i => i.name == nom);
        static IEnumerator Jusqua(System.Func<bool> c, float max) { float t = Time.time; while (!c() && Time.time - t < max) yield return null; }
        static void Regarder(Vector3 p) => J.tete.rotation = Quaternion.LookRotation(p - J.tete.position);
        static void Placer(Vector3 p) { var e = p - J.tete.position; e.y = 0; J.transform.position += e; }
        static void Ranger() { main.simulePrise = false; loin = J.Origine.position + Vector3.up * 1f + J.Origine.forward * 7.4f; main.transform.position = autre.transform.position = loin; }

        static void Image(string nom, float champ = 75f)
        {
            Directory.CreateDirectory(Dossier); var cam = J.tete.GetComponent<Camera>(); const int l = 1100, h = 825; var rt = new RenderTexture(l, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 };
            var g = new GameObject("Vue"); var c = g.AddComponent<Camera>(); c.CopyFrom(cam); c.stereoTargetEye = StereoTargetEyeMask.None; c.targetTexture = rt; c.fieldOfView = champ; g.transform.SetPositionAndRotation(J.tete.position, J.tete.rotation); c.Render();
            RenderTexture.active = rt; var t = new Texture2D(l, h, TextureFormat.RGB24, false); t.ReadPixels(new Rect(0, 0, l, h), 0, 0); t.Apply(); RenderTexture.active = null; File.WriteAllBytes($"{Dossier}/{pre}_{nom}.jpg", t.EncodeToJPG(88)); c.targetTexture = null; Object.Destroy(g); Object.Destroy(rt); Object.Destroy(t);
        }

        static IEnumerator Essai(string scene)
        {
            fautes = controles = 0; pre = scene == ConstruireScenes.FinRentrer ? "S5R" : scene == ConstruireScenes.FinRester ? "S5A" : scene.Substring(0, 2); float debut = Time.realtimeSinceStartup; while (!J.Pret) yield return null;
            foreach (var d in J.GetComponentsInChildren<UnityEngine.InputSystem.XR.TrackedPoseDriver>()) d.enabled = false;
            main = J.mainDroite.GetComponent<Main>(); autre = J.mainGauche.GetComponent<Main>(); main.simulee = autre.simulee = true; J.tete.position = new Vector3(J.tete.position.x, J.Origine.position.y + 1.65f, J.tete.position.z); Ranger(); yield return null;
            foreach (var x in Object.FindObjectsByType<Interactif>(FindObjectsInactive.Include, FindObjectsSortMode.None)) if (x.action == "" || x.action.Any(q => !T.seul.font.HasCharacter(q)) || x.replique != "" && !T.Toutes.Any(r => r.id == x.replique)) Verifier(false, "action ou replique absente : " + x.name);
            Regarder(J.tete.position + J.Origine.forward * 5f); yield return new WaitForSeconds(.3f); Image("00_arrivee"); Sol_(); yield return pre == "S2" ? Cite() : pre == "S3" ? Lune() : pre == "S4" ? Air() : pre == "S5R" ? Rentrer() : Rester();
            Verifier(Sons.Instance.Actives <= 16, Sons.Instance.Actives + " sources au plus"); Debug.Log($"SCENES termine, {pre}, {controles} controles, {fautes} echec(s), {Time.realtimeSinceStartup - debut:F0} s"); EditorApplication.isPlaying = false;
        }

        // ---------------------------------------------------------------- Fins
        static string Ici => UnityEngine.SceneManagement.SceneManager.GetActiveScene().name;
        /// <summary>Le noir tombe, le nom du jeu apparait, les noms, puis le bouton ; il ramene au menu de lancement, sans repasser par le message.</summary>
        static IEnumerator Menu_(float max)
        {
            yield return Jusqua(() => J.Obscurite > .98f, max); Verifier(J.Obscurite > .98f && Ici.StartsWith("S5"), "fondu au noir dans la scene"); Regarder(J.tete.position + J.Origine.forward * 5f); yield return null; yield return null; var m = Menu.Instance; Verifier(!Interactions.Instance.bulle.Objet, "pas de bulle sur le noir"); yield return Jusqua(() => m.Actuelle == Menu.Page.Fin, 5f); yield return new WaitForSeconds(5f); Image("80_titre"); Verifier(!m.FinPrete, "le titre d'abord, le bouton ensuite"); for (int k = 1; k < 5; k++) { yield return new WaitForSeconds(k == 1 ? 2.5f : 4.5f); Image("80_page_" + k); }
            yield return Jusqua(() => m.FinPrete, 12f); yield return new WaitForSeconds(.5f); Image("81_generique"); yield return new WaitForSeconds(4f); Verifier(m.FinPrete && Ici.StartsWith("S5"), "l'ecran de fin attend le joueur"); Verifier(m.Prendre("Continuer"), "bouton : continuer");
            yield return Jusqua(() => Ici == ConstruireScenes.S1 && J.Pret, 25f); yield return new WaitForSeconds(1.5f); Verifier(Ici == ConstruireScenes.S1 && Introduction.Instance && Introduction.debut == Introduction.Etape.Attente && Menu.Instance.Actuelle == Menu.Page.Depart, "retour au menu du debut, page " + Menu.Instance.Actuelle); J.tete.position = new Vector3(J.tete.position.x, J.Origine.position.y + 1.65f, J.tete.position.z); yield return new WaitForSeconds(1f); Image("90_menu");
        }
        static IEnumerator Revenir(string scene) { J.Choisir(scene); yield return Jusqua(() => J.EnTransition, 3f); yield return Jusqua(() => Ici == scene && J.Pret, 25f); J.tete.position = new Vector3(J.tete.position.x, J.Origine.position.y + 1.65f, J.tete.position.z); Ranger(); Verifier(Ici == scene && J.Obscurite < .02f, "fin rejouee, image revenue"); }

        static IEnumerator Rentrer()
        {
            var p = J.PositionSalle; Regarder(J.tete.position + Vector3.forward * 3f); yield return new WaitForSeconds(.2f); Image("01_porte"); Regarder(new Vector3(.12f, 1.6f, -4.4f)); Image("02_hublot", 30f); foreach (var k in new[] { -1, 1 }) { Regarder(J.tete.position + new Vector3(k, -.3f, -.1f)); Image("03_ecrans_" + (k < 0 ? "a" : "b")); }
            for (int k = 0; k < 60; k++) J.Deplacer(Vector3.forward * .1f); Verifier(J.Origine.InverseTransformPoint(J.tete.position).x < 4.3f, "le joystick ne sort pas de la capsule");
            yield return Dit("E5-01", 6f); yield return new WaitForSeconds(1.2f); Image("04_dialogue"); yield return Jusqua(() => !T.Parle, 9f); var re = Object.FindFirstObjectByType<RecitRetour>(); Verifier(!re.Repond, "la radio attend le joueur");
            yield return Lire("Retour", "05_livre"); yield return Dit("E5-02", 12f); yield return Prendre(re.radio, null, "06_radio"); Verifier(re.Repond, "radio prise : elle repond"); yield return Dit("E5-03", 8f); Image("07_appel"); yield return Dit("E5-04", 14f); yield return Lacher(re.radio); yield return Menu_(20f);
            yield return Revenir(ConstruireScenes.FinRentrer); yield return Recit("E5-01"); re = Object.FindFirstObjectByType<RecitRetour>(); Time.timeScale = 6f; yield return new WaitForSeconds(150f); Time.timeScale = 1f; Verifier(!re.Repond && J.Obscurite < .02f && Ici == ConstruireScenes.FinRentrer, "sans la radio, rien ne finit");
        }

        static IEnumerator Rester()
        {
            var re = Object.FindFirstObjectByType<RecitAube>(); foreach (var h in re.foule.installes) { var d = J.tete.position - h.position; d.y = 0; if (d.magnitude < 1.6f) Verifier(false, "quelqu'un est trop pres du joueur : " + d.magnitude); } for (int k = 0; k < 4; k++) { J.tete.rotation = J.Origine.rotation * Quaternion.Euler(4f, k * 90f, 0); yield return null; Image("01_foule_" + k); } Regarder(J.tete.position + J.Origine.forward * 5f);
            yield return Jusqua(() => re.foule.salut > .99f, 9f); Verifier(re.foule.salut > .99f, "la foule salue"); Image("02_salut"); Image("03_salut_pres", 32f); yield return Dit("E6-01", 8f); yield return new WaitForSeconds(1f); Image("04_dialogue"); yield return Dit("E6-02", 12f); yield return Dit("E6-03", 12f);
            yield return Jusqua(() => re.reponse.ouvert, 25f); yield return Jusqua(() => Interactions.Instance.bulle.Objet == re.reponse && Interactions.Instance.bulle.Opacite > .95f, 4f); Verifier(Interactions.Instance.bulle.Objet == re.reponse, "bulle : lever la main"); Image("05_bulle"); Verifier(!re.Salue, "le jeu attend le geste");
            for (float t = 0; t < 1.2f; t += Time.deltaTime) { main.transform.position += J.tete.position + J.tete.forward * .4f + J.tete.right * .25f + Vector3.up * .12f - main.PoseTenue.position; yield return null; if (t > .3f && t - Time.deltaTime <= .3f) Image("06_main"); } Verifier(re.Salue, "main levee : le joueur a salue"); Ranger(); yield return Dit("E6-04", 8f); yield return new WaitForSeconds(1f); Image("07_reponse"); yield return Menu_(20f);
            yield return Revenir(ConstruireScenes.FinRester); yield return Recit("E6-01", "E6-02", "E6-03"); re = Object.FindFirstObjectByType<RecitAube>(); Time.timeScale = 6f; yield return new WaitForSeconds(150f); Time.timeScale = 1f; Verifier(!re.Salue && J.Obscurite < .02f && Ici == ConstruireScenes.FinRester, "sans le salut, rien ne finit");
        }

        // ---------------------------------------------------------------- Gestes
        static IEnumerator Dit(string id, float max, string quoi = "") { yield return Jusqua(() => T.Courante == id, max); Verifier(T.Courante == id, $"replique {id} {quoi}{(T.Courante == id ? "" : ", dite : " + T.Courante)}"); }
        /// <summary>Repliques attendues dans l'ordre, sans rien toucher, en accelere.</summary>
        static IEnumerator Recit(params string[] ids) { Time.timeScale = 5f; foreach (var id in ids) yield return Dit(id, 60f, "sans rien toucher"); Time.timeScale = 1f; }

        /// <summary>Se place a distance d d'un point, du cote du centre de la zone, et le regarde.</summary>
        static void Devant(Vector3 p, float d) { var c = J.Origine.position; var v = new Vector3(c.x - p.x, 0, 0); if (Mathf.Abs(v.x) < .5f) v = -J.Origine.forward * Mathf.Sign(Vector3.Dot(p - c, J.Origine.forward) + 3f); Placer(p + v.normalized * d); Regarder(p); }

        static IEnumerator Bulle_(Interactif i, string image, float max = 2f)
        {
            var b = Interactions.Instance.bulle; if (!i.Disponible) { Verifier(false, "indisponible : " + i.name); yield break; } var q = i.PointMonde - J.Origine.position; Verifier(i.geste == Geste.Regarder || Mathf.Abs(J.Origine.InverseTransformPoint(i.Centre).x) < 4.65f && Mathf.Abs(J.Origine.InverseTransformPoint(i.Centre).z) < 8f, "a portee de la zone : " + i.name);
            Regarder(i.PointMonde); yield return Jusqua(() => b.Objet == i && b.Opacite > .95f, max); Verifier(b.Objet == i && b.texte.text == i.action, $"bulle : {i.name}, « {i.action} »{(b.Objet == i ? "" : ", montree : " + (b.Objet ? b.Objet.name : "aucune"))}"); if (image != null) Image(image);
        }

        static IEnumerator Presser(Interactif i, string id, string image, float delai = 1f)
        {
            T.ToutEffacer(); Devant(i.Centre, .55f); yield return Bulle_(i, image + "_a"); int n = 0; void Un(Interactif _) => n++; i.Utilise += Un;
            for (float t = 0; t < (i.tenir > 0f ? i.tenir + .25f : .2f); t += Mathf.Min(Time.deltaTime, .03f)) { if (i.capuchon) main.transform.position += i.Centre - i.transform.up * (i.course + .002f) - main.Bout; else main.transform.position += i.Centre - main.Paume; yield return null; }
            Ranger(); i.Utilise -= Un; Verifier(n == 1, $"{i.name} : une reponse ({n})"); yield return new WaitForSeconds(delai); Image(image + "_b"); if (id != null) yield return Dit(id, 9f);
        }

        static IEnumerator Voir(Interactif i, string id, string image, float delai = 1.2f)
        {
            Ranger(); Regarder(J.tete.position + Vector3.down * 3f + J.Origine.forward * .2f); yield return Jusqua(() => i.ouvert && i.Eclat < .3f && !i.dejaDedans && i.regard <= 0f, 12f); T.ToutEffacer(); int n = 0; void Un(Interactif _) => n++; i.Utilise += Un; yield return Bulle_(i, null); Regarder(i.Centre); yield return Jusqua(() => n > 0, 4f); i.Utilise -= Un; Verifier(n == 1, "regard : " + i.name); yield return new WaitForSeconds(delai); Image(image); if (id != null) yield return Dit(id, 11f);
        }

        static IEnumerator Prendre(Interactif o, string id, string image)
        {
            T.ToutEffacer(); Ranger(); Devant(o.Centre, .55f); yield return Bulle_(o, image + "_a"); Regarder(o.Centre); main.transform.rotation = Quaternion.Euler(0, J.tete.eulerAngles.y, 0); yield return null; main.transform.position += o.Centre + Vector3.up * .05f - main.PoseTenue.position; yield return null; main.simulePrise = true; yield return null; yield return null; Verifier(o.Tenu, "saisi : " + o.name);
            var v = J.tete.position + J.tete.forward * .42f - Vector3.up * .05f; for (float t = 0; t < .35f; t += Time.deltaTime) { main.transform.position += (v - main.PoseTenue.position) * .3f; yield return null; } Regarder(main.PoseTenue.position); yield return new WaitForSeconds(.5f); Image(image + "_b", 50f); if (id != null) yield return Dit(id, 4f);
        }
        static IEnumerator Lacher(Interactif o) { main.simulePrise = false; yield return null; yield return null; Verifier(!o.Tenu, "lache : " + o.name); Ranger(); }
        /// <summary>Porte la longue-vue a l'oeil, vise un point, puis l'abaisse. Les deux bouts doivent convenir.</summary>
        static IEnumerator Viser(Vector3 but, string ou, string id, string image)
        {
            var l = Object.FindFirstObjectByType<LongueVue>(); var o = l.objet; yield return Prendre(o, null, image); J.tete.rotation = Quaternion.LookRotation(but) * Quaternion.Euler(0, 40f, 0);
            foreach (int bout in new[] { 1, -1 })
            {
                var t = Quaternion.FromToRotation(Vector3.down * bout, J.tete.forward); var rel = Quaternion.Inverse(main.PoseTenue.rotation) * o.transform.rotation; var k = Quaternion.Inverse(main.transform.rotation) * main.PoseTenue.rotation; main.transform.rotation = t * Quaternion.Inverse(rel) * Quaternion.Inverse(k); yield return null; yield return null;
                for (int n = 0; n < 4; n++) { main.transform.position += J.tete.position + J.tete.forward * (.03f + l.demi) - o.transform.position; yield return null; yield return null; }
                yield return Jusqua(() => l.Ouverte, 2f); Verifier(l.Ouverte && l.vue.enabled, "longue-vue a l'oeil, bout " + bout); if (bout == 1) { yield return new WaitForSeconds(.5f); Verifier(J.tete.GetComponent<Camera>().farClipPlane < 4f, "a l'oeil : le decor n'est dessine qu'une fois"); Image(image + "_c", 90f); yield return Dit(ou, 4f); Verifier(!l.Trouvee, "rien de vise : pas encore d'explication"); var g = main.transform; var av = J.tete.rotation; J.tete.rotation = Quaternion.LookRotation(but); var dr = J.tete.rotation * Quaternion.Inverse(av); g.SetPositionAndRotation(J.tete.position + dr * (g.position - J.tete.position), dr * g.rotation); yield return new WaitForSeconds(.6f); Image(image + "_d", 90f); yield return Dit(id, 5f); }
                main.transform.position += Vector3.down * .5f; yield return new WaitForSeconds(.6f); Verifier(!l.Ouverte && !l.vue.enabled && J.tete.GetComponent<Camera>().farClipPlane > 100f, "longue-vue abaissee : plus de seconde camera, portee normale");
            }
            main.transform.position += o.Repos + Vector3.up * .22f - o.Centre; yield return null; yield return Lacher(o); yield return new WaitForSeconds(1.6f); Verifier(Vector3.Distance(o.Centre, o.Repos) < .02f && Quaternion.Angle(o.transform.rotation, o.RotationRepos) < 2f, "lachee pres du pied : rangee dans le bon sens"); Devant(o.Centre, 1.1f); yield return null; Image(image + "_e", 55f);
        }

        /// <summary>Ouvre un livre, le lit jusqu'au bout, puis le repose : il reste ouvert a sa page.</summary>
        static IEnumerator Lire(string nom, string image)
        {
            var o = I("Livre_" + nom); var l = o.GetComponent<Livre>(); yield return Prendre(o, null, image); main.transform.rotation = J.tete.rotation * Quaternion.Inverse(o.transform.rotation) * main.transform.rotation; yield return null; yield return null;
            main.transform.position += J.tete.position + J.tete.forward * .40f - o.transform.position; yield return null; yield return null; Regarder(o.transform.position); yield return Jusqua(() => l.Ouvert, 2f); Verifier(l.Ouvert && l.droite.text != "", "livre ouvert : " + nom); Image(image + "_c", 50f); int pages = (l.pages.Length + 1) / 2;
            for (int k = 1; k < pages; k++) { main.simuleAction = true; yield return new WaitForSeconds(.1f); main.simuleAction = false; if (k == 1) { yield return new WaitForSeconds(.15f); Image(image + "_d", 50f); } yield return new WaitForSeconds(.7f); Verifier(l.Vue == k, "page tournee : " + (k + 1) + "/" + pages); } int derniere = l.Vue; yield return Lacher(o); yield return new WaitForSeconds(1.2f); Verifier(l.Ouvert && l.Vue == derniere, "repose, il reste ouvert a sa page"); { var q = o.transform.position; o.forme.enabled = false; bool libre = !Physics.Raycast(q + Vector3.up * 1.2f, Vector3.down, 1.17f, ~0, QueryTriggerInteraction.Ignore); o.forme.enabled = true; Verifier(libre, "repose sur un support, visible d'en haut"); var b = o.transform; bool dessus = !Physics.Raycast(b.position - b.forward * .25f, b.forward, out var r, .25f, ~0, QueryTriggerInteraction.Ignore) || r.transform.IsChildOf(b); Debug.Log($"SCENES livre {nom} en {b.position:F3}, avant {b.forward:F2}, au-dessus {(r.transform ? r.transform.name : "rien")}, sous {string.Join(" ", Physics.RaycastAll(b.position + Vector3.up * .5f, Vector3.down, 2f, ~0, QueryTriggerInteraction.Ignore).Select(q => q.transform.name + "@" + q.point.y.ToString("F3")))}"); Verifier(dessus, "repose, rien ne le recouvre"); } Devant(o.transform.position, .6f); yield return null; Image(image + "_e", 60f);
        }

        static IEnumerator Zone2() { T.ToutEffacer(); J.Partir("", 1); yield return new WaitForSeconds(.2f); while (!J.Pret) yield return null; J.tete.position = new Vector3(J.tete.position.x, J.Origine.position.y + 1.65f, J.tete.position.z); Ranger(); Regarder(J.tete.position + J.Origine.forward * 5f); yield return null; Sol_(); }

        /// <summary>Un sol qui arrete les objets, partout sous l'aire de jeu de 8 x 15 m, longueur selon z. Au-dela du garde-corps du balcon, le vide est voulu. Scene 4 : le vide y est voulu. La capsule de la fin est plus petite que l'aire.</summary>
        static void Sol_()
        {
            if (pre == "S4" || pre == "S5R") return; int manque = 0; var o = J.Origine; for (float x = -4f; x <= 4.01f; x += .5f) for (float z = -7.5f; z <= 7.51f; z += .75f) if (!Physics.Raycast(o.position + o.right * x + o.forward * z + Vector3.up * 2f, Vector3.down, 6f, ~0, QueryTriggerInteraction.Ignore)) manque++;
            Verifier(manque == 0, $"zone {J.ZoneActive + 1} : un sol arrete les objets partout ({manque} trous)");
        }

        // ---------------------------------------------------------------- Scene 2
        static IEnumerator Cite()
        {
            var re = Object.FindFirstObjectByType<RecitCite>(); yield return Jusqua(() => Bandeau.Instance.zone.text != "", 1f); Verifier(Bandeau.Instance.numero.text.Contains("2/4") && Bandeau.Instance.zone.text != "", "annonce : " + Bandeau.Instance.texte.text + " / " + Bandeau.Instance.zone.text); Verifier(Sons.Instance.LieuActif == "Piece" && !Sons.Instance.MusiqueJoue, "piece : pas encore de musique");
            yield return Recit("B-01", "K-01", "K-02"); Image("02_ilvane"); T.ToutEffacer();
            Placer(new Vector3(0, 0, 4.5f)); Regarder(new Vector3(0, 12f, 100f)); yield return new WaitForSeconds(1f); Verifier(Sons.Instance.LieuActif == "Balcon" && Sons.Instance.MusiqueJoue, "balustrade : la musique s'ouvre"); Image("03_balcon");
            yield return Jusqua(() => re.navire.gameObject.activeSelf, 8f); yield return new WaitForSeconds(4.3f); Regarder(re.navire.position); Image("04_navire"); Verifier(re.navire.gameObject.activeSelf, "un vaisseau passe");
            yield return Voir(re.anneau, null, "05_anneau", 3.3f); Regarder(new Vector3(0, 30f, 246f)); yield return new WaitForSeconds(2.2f); Image("06_anneau_plein"); yield return Dit("B-02", 6f); Image("07_ilvane_anneau");
            yield return Presser(I("Livre_Ouvert"), "B-04", "08_livre"); yield return Prendre(I("S2_Prise_Livre"), "B-15", "09_livre_pris"); yield return Lacher(I("S2_Prise_Livre"));
            foreach (var (n, id) in new[] { ("Plan_Ville", "D-01"), ("Plan_Lampes", "D-02"), ("Note_Bureau", "D-03"), ("Trait_Lune", "D-04") }) yield return Presser(I(n), id, "09b_" + n); { var ro = I("Plan_Roule"); var rl = ro.GetComponent<Rouleau>(); Placer(ro.Centre + Vector3.left * .6f); Regarder(ro.Centre); yield return null; Image("09c_roule", 55f); yield return Prendre(ro, "D-05", "09c_rouleau"); yield return new WaitForSeconds(.9f); Verifier(rl.Ouverture > .99f, "le plan se deroule en main"); Regarder(rl.feuille.bounds.center); yield return null; Image("09c_deroule", 55f); yield return Lacher(ro); yield return new WaitForSeconds(.6f); Verifier(rl.Ouverture < .01f, "lache, il se referme"); T.ToutEffacer(); } yield return Lire("Architecte", "09d_livre");
            T.ToutEffacer(); yield return Viser(new Vector3(.34f, .52f, .84f), "B-16", "B-06", "10_longue_vue");
            Placer(new Vector3(0, 0, -2.7f)); yield return Presser(re.maquette, null, "11_maquette", 2.4f); Placer(new Vector3(.1f, 0, -3.4f)); Regarder(new Vector3(1.5f, 1.4f, -2.2f)); yield return new WaitForSeconds(2.2f); Image("12_maquette_anneau"); yield return new WaitForSeconds(2.4f); Image("12_maquette_rayon"); Verifier(re.faisceau.enabled && re.lune.localScale.x > .99f, "la lumiere arrive a la lune"); yield return Dit("B-05", 5f); yield return Table_();
            var v = I("Petit_Vaisseau"); yield return Prendre(v, "B-09", "13_vaisseau"); yield return Lacher(v); yield return new WaitForSeconds(.5f); Image("13_vaisseau_c"); float tour = 0f; var av = v.Centre - new Vector3(1.55f, 0, -2.7f); for (float t0 = Time.time; Time.time - t0 < 18f && (tour < 360f || Vector3.Distance(v.Centre, v.Repos) > .03f);) { yield return null; var ap = v.Centre - new Vector3(1.55f, 0, -2.7f); tour += Mathf.Abs(Vector3.SignedAngle(Vector3.ProjectOnPlane(av, Vector3.up), Vector3.ProjectOnPlane(ap, Vector3.up), Vector3.up)); av = ap; } Verifier(tour > 400f, $"vaisseau : {tour:F0} degres autour de la ville"); Verifier(Vector3.Distance(v.Centre, v.Repos) < .03f, "vaisseau : il rentre seul");
            {   // Regarder la maquette, de tous les cotes, ne declenche ni le globe ni la bibliotheque.
                T.ToutEffacer(); Ranger(); int n = 0; string qui = ""; var autres = Object.FindObjectsByType<Interactif>(FindObjectsSortMode.None).Where(i => i.geste == Geste.Regarder).ToArray(); System.Action<Interactif> un = i => { n++; qui += " " + i.name; }; foreach (var i in autres) i.Utilise += un;
                foreach (var o in new[] { new Vector3(.1f, 0, -2.7f), new Vector3(1.5f, 0, -4.2f), new Vector3(.4f, 0, -1.4f), new Vector3(2.9f, 0, -3.4f) }) foreach (var visee in new[] { new Vector3(1.55f, 1.0f, -2.7f), new Vector3(1.75f, 1.35f, -2.4f) }) { Placer(o); var r = Quaternion.LookRotation(visee - J.tete.position); for (float s = 0; s < 1.9f; s += Time.deltaTime) { J.tete.rotation = r * Quaternion.Euler(Mathf.Sin(s * 2f) * 1.5f, Mathf.Sin(s * 1.3f) * 2f, 0); yield return null; } }
                foreach (var i in autres) i.Utilise -= un; Verifier(n == 0, "regarder la maquette ne declenche rien d'autre" + qui); T.ToutEffacer();
            }
            Placer(new Vector3(3.2f, 0, -2.2f)); yield return Voir(re.globe, "B-14", "14_globe"); Placer(new Vector3(3.4f, 0, -3.2f)); yield return Voir(re.livres, "B-13", "15_livres");
            yield return Zone2(); Image("20_place"); Verifier(Sons.Instance.LieuActif == "Place", "ambiance de la place"); yield return Recit("K-03", "K-04"); Image("21_place_ilvane"); T.ToutEffacer();
            Placer(new Vector3(0, 0, 150f) + Vector3.forward * .1f); Regarder(new Vector3(0, -59.5f, 147.5f)); yield return new WaitForSeconds(2.2f); Image("22_medaillon"); yield return Dit("B-07", 4f); T.ToutEffacer();
            foreach (var (n, id) in new[] { ("Pot", "B-11"), ("Pain", "B-10"), ("Fruit", "B-12") }) { yield return Prendre(I(n), id, "23_" + n); yield return Lacher(I(n)); }
            Placer(new Vector3(-1.5f, 0, 153f)); Regarder(new Vector3(-3.5f, -58.8f, 153.0f)); yield return null; Image("24_vendeur", 60f); Placer(new Vector3(0, 0, 149f)); Regarder(new Vector3(-3.5f, -58.9f, 152.5f)); yield return null; Image("24_vendeur_loin", 70f); Placer(new Vector3(2f, 0, 148.5f)); T.ToutEffacer(); yield return Voir(re.cafe, "B-08", "25_cafe"); yield return Foule();
            T.ToutEffacer(); yield return Presser(I("Harpe"), null, "26_harpe", .3f); yield return Lire("Cite", "27_livre");
            var oi = Object.FindFirstObjectByType<Oiseaux>(); Placer(new Vector3(0, 0, 150f)); yield return new WaitForSeconds(.3f); Regarder(oi.tous[0].corps.position); Image("28_oiseaux", 50f); Placer(oi.tous[0].corps.position + Vector3.back * .5f); yield return new WaitForSeconds(.6f); Verifier(oi.tous[0].vol > .1f, "l'oiseau au sol s'envole"); Verifier(oi.tous.Count(x => x.vole) >= 6 && oi.tous.Where(x => x.vole).All(x => x.corps.position.y > -56f), "les autres tournent en l'air"); Placer(new Vector3(0, 0, 150f)); Regarder(oi.tous[2].corps.position); yield return null; Image("29_oiseaux", 80f); Image("29_oiseau_pres", 18f); Placer(new Vector3(0, 0, 150f));
            T.ToutEffacer(); Time.timeScale = 5f; yield return Dit("K-05", 70f, "sans rien toucher"); Time.timeScale = 1f;
        }

        /// <summary>La table tourne avec la main, garde son elan, et montre les noms.</summary>
        static IEnumerator Table_()
        {
            var p = Object.FindFirstObjectByType<Plateau>(); Placer(new Vector3(-.15f, 0, -2.7f)); Regarder(new Vector3(1.4f, 1f, -2.7f)); yield return Presser(p.pierre, null, "12_noms", 1.6f); Verifier(p.NomsVisibles, "noms affiches"); Placer(new Vector3(-.15f, 0, -2.5f)); Regarder(new Vector3(1.55f, 1.1f, -2.6f)); yield return null; Image("12_noms_c");
            var c = p.transform.position; main.transform.position += c + new Vector3(-1.35f, -.02f, .1f) - main.PoseTenue.position; yield return null; main.simulePrise = true; yield return null; yield return null; Verifier(p.bord.Tenu, "table tenue par le bord"); float a = p.Angle; for (int k = 0; k < 20; k++) { main.transform.position += Vector3.forward * .02f; yield return null; } float b = p.Angle; Verifier(Mathf.Abs(b - a) > 8f, $"la table suit la main : {b - a:F0} degres"); Image("12_table_tournee"); main.simulePrise = false; yield return null; yield return new WaitForSeconds(.8f); Verifier(Mathf.Abs(p.Angle - b) > 1f, "elle garde son elan"); Ranger(); p.pierre.Utiliser();
        }

        /// <summary>Un habitant approche a moins d'un metre : il doit s'effacer, pas se couper net.</summary>
        static IEnumerator Foule()
        {
            var h = Object.FindObjectsByType<Habitants>(FindObjectsSortMode.None).First(x => x.installes.Length > 0); var q = h.installes.OrderBy(i => (i.position - J.Origine.position).sqrMagnitude).First(); var d = (J.Origine.position - q.position); d.y = 0; d.Normalize();
            Placer(q.position + d * 1.6f); Regarder(q.position + Vector3.up * 1.2f); yield return null; yield return null; Image("30_habitant_pres", 60f); Placer(q.position + d * .7f); Regarder(q.position + Vector3.up * 1.3f); yield return null; yield return null; Image("31_habitant_efface", 60f);
        }

        // ---------------------------------------------------------------- Scene 3
        static IEnumerator Lune()
        {
            var re = Object.FindFirstObjectByType<RecitLune>(); Verifier(Mathf.Abs(Physics.gravity.y + 1.62f) < .01f, "gravite de la lune"); Verifier(Sons.Instance.LieuActif == "Silence", "silence a l'arrivee"); yield return Recit("L-01"); Image("01_esplanade"); yield return Recit("G-01"); Image("02_teour"); yield return Recit("G-02"); T.ToutEffacer(); Verifier(Sons.Instance.LieuActif == "Esplanade", "puis l'ambiance de l'esplanade");
            yield return Presser(I("Livre_Teour"), "L-03", "03_livre"); foreach (var n in new[] { "Marteau", "Sonde" }) { var o = I(n); yield return Prendre(o, null, "04_" + n); float y = o.Centre.y; yield return Lacher(o); yield return new WaitForSeconds(.45f); Verifier(o.Centre.y > y - .35f, $"{n} : chute lente, {y - o.Centre.y:F2} m en 0,45 s"); yield return Dit("L-08", 3f); }
            T.ToutEffacer(); yield return Viser(new Vector3(.30f, .56f, .86f), "L-14", "L-07", "05_longue_vue"); yield return Lire("Veilleur", "05_journal");
            { var ab = Object.FindFirstObjectByType<Abris>(); yield return Presser(ab.pierre, null, "05_abris", .2f); Placer(ab.transform.position + new Vector3(.25f, 0, 1.15f)); Regarder(ab.transform.position + Vector3.up * .25f); yield return new WaitForSeconds(2.4f); Image("05_abris_2s", 60f); yield return new WaitForSeconds(1.8f); Image("05_abris_4s", 60f); yield return Dit("L-13", 8f); Image("05_abris_8s", 60f); Verifier(ab.vrais[0].enabled, "les vrais abris s'eclairent"); yield return Jusqua(() => ab.pierre.ouvert, 8f); Verifier(ab.pierre.ouvert, "la maquette peut resservir"); T.ToutEffacer(); }
            yield return Presser(re.pupitre, "L-12", "06_pupitre"); Placer(new Vector3(-3f, 0, -1f)); yield return Voir(re.astromobile, null, "07_astromobile", 2.6f); { var q0 = re.roues[0].rotation; yield return new WaitForSeconds(.25f); Verifier(Quaternion.Angle(q0, re.roues[0].rotation) > 20f, "les roues tournent"); Image("07_astromobile_b", 60f); yield return Dit("L-11", 8f); yield return new WaitForSeconds(3f); q0 = re.roues[0].rotation; yield return new WaitForSeconds(.3f); Verifier(Quaternion.Angle(q0, re.roues[0].rotation) < .1f && !re.phares[0].enabled, "puis le moteur meurt"); } Placer(new Vector3(-3.4f, 0, 4f)); Regarder(new Vector3(-5.6f, 1.2f, 5f)); yield return null; Image("08_silhouette", 55f);
            yield return Zone2(); Image("20_salle"); yield return Recit("G-03", "G-04"); Image("21_salle_teour"); T.ToutEffacer();
            Placer(new Vector3(0, 0, 150f)); for (int k = 1; k < 5; k++) yield return Voir(I("Relief_" + k), "R-" + k, "22_relief_" + k); yield return Voir(re.planetaire, "L-05", "23_planetaire", 4f); { Regarder(re.mondeCentre.position); Verifier(re.cadre.enabled, "le monde qui s'eteint est encadre"); Image("23_monde_encadre", 60f); yield return new WaitForSeconds(3.2f); Regarder(re.mondeCentre.position); Image("23_monde_eteint", 60f); Regarder(re.ecrans[0].bounds.center); yield return null; Image("23_ecrans_1", 80f); yield return new WaitForSeconds(.9f); Image("23_ecrans_2", 80f); yield return new WaitForSeconds(13f); Verifier(!re.cadre.enabled, "puis tout revient"); }
            var c = re.cristaux[0]; yield return Prendre(c, "L-10", "24_cristal"); Placer(re.socle.position - Vector3.forward * .6f); Regarder(re.socle.position); main.transform.position += re.socle.position + Vector3.up * .04f - main.PoseTenue.position; yield return new WaitForSeconds(.3f); yield return Lacher(c); yield return new WaitForSeconds(.9f); Verifier(Vector3.Distance(c.Centre, re.socle.position) < .01f, "cristal dans son logement"); Image("25_cristal_pose", 55f); yield return Dit("L-09", 5f);
            var d = re.cristaux[1]; yield return Prendre(d, "L-10", "26_cristal_2"); main.transform.position += re.socle.position + Vector3.up * .04f - main.PoseTenue.position; yield return new WaitForSeconds(.3f); yield return Lacher(d); yield return new WaitForSeconds(.6f); Verifier(Vector3.Distance(c.Centre, c.Repos) < .01f && Vector3.Distance(d.Centre, re.socle.position) < .01f, "un seul cristal a la fois : le premier rentre"); T.ToutEffacer();
            yield return Presser(re.console, null, "27_console", 2.5f); Placer(new Vector3(1.2f, 0, 152.5f)); Regarder(new Vector3(1.5f, 4.6f, 156f)); var tp = Object.FindObjectsByType<MeshFilter>(FindObjectsSortMode.None).First(x => x.name == "Planete_Origine").transform.position; float t0 = Time.time, blancMax = 0f, pente = 0f, avant = J.Blancheur;
            void Vue(bool haut) { Regarder(haut ? J.tete.position + (tp - J.tete.position).normalized * 5f + Vector3.down * 1.2f : new Vector3(1.5f, 4.6f, 156f)); }
            IEnumerator A(float t) { while (Time.time - t0 < t) { float b = J.Blancheur; pente = Mathf.Max(pente, (b - avant) / Mathf.Max(.011f, Time.deltaTime)); blancMax = Mathf.Max(blancMax, b); avant = b; yield return null; } }
            Vue(true); foreach (var (t, n) in new[] { (1.5f, "entiere"), (5.5f, "affoles"), (7.5f, "fissures_1"), (10.2f, "fissures_2"), (10.9f - 0f, "fissures_3"), (11.4f, "silence") }) { yield return A(t); Image("28_" + n); }
            yield return A(12.8f); Image("29_blanc_monte"); yield return A(14.6f); Image("29_blanc"); yield return A(17.5f); Image("30_retour_1"); yield return A(20.5f); Image("30_retour_2"); Verifier(Shader.GetGlobalVector("_CapsuleReglage").x > .9f, "salle presque noire"); yield return Dit("L-06", 6f); Verifier(blancMax > .9f && pente < 1.6f, $"le blanc monte sans flash : {blancMax:F2}, au plus {pente:F2} par seconde");
            yield return Jusqua(() => re.console.ouvert, 14f); Verifier(re.console.ouvert && Shader.GetGlobalVector("_CapsuleReglage") == Vector4.zero && Mathf.Approximately(Shader.GetGlobalVector("_PlaneteInstant").x, RecitLune.Brisee) && Shader.GetGlobalVector("_PlaneteInstant").y == 0f && J.Blancheur == 0f, "la salle revient, la planete reste brisee, la console peut resservir"); Image("31_apres"); Vue(true); yield return null; Image("32_brisee_a"); yield return new WaitForSeconds(5f); Image("32_brisee_b"); re.console.Utiliser(); yield return new WaitForSeconds(4f); Verifier(Shader.GetGlobalVector("_PlaneteInstant").x > .95f, "relancee, la planete redevient entiere"); Image("33_relance"); yield return new WaitForSeconds(6f); Verifier(Sons.Instance.NiveauMusique > .05f, "musique pendant le dernier instant");
        }

        // ---------------------------------------------------------------- Scene 4
        static IEnumerator Air()
        {
            var re = Object.FindFirstObjectByType<RecitAir>(); Verifier(Sons.Instance.MusiqueJoue, "choeur des l'arrivee"); Regarder(new Vector3(0, -6f, 60f)); yield return null; Image("01_temple_au_loin"); yield return Recit("V-01", "J-01", "J-02"); Image("02_naem"); T.ToutEffacer();
            Placer(new Vector3(1f, 0, 2.4f)); Regarder(new Vector3(8f, -1.5f, 9f)); yield return null; Image("03_cortege"); yield return Presser(re.vasques[0], "J-06", "04_vasque"); Placer(new Vector3(0, 0, 3.4f)); yield return Voir(re.vide, "J-07", "05_vide", 4f); T.ToutEffacer(); { var t = Object.FindObjectsByType<LongueVue>(FindObjectsSortMode.None).First(); yield return Viser(new Vector3(0, -21f, 132f) - t.transform.position, "J-10", "J-09", "06_longue_vue"); } T.ToutEffacer(); yield return Lire("Registre", "07_registre");
            yield return Zone2(); Image("20_temple"); yield return Lire("Lettres", "20_lettres"); foreach (var l in Object.FindObjectsByType<Lanterne>(FindObjectsSortMode.None).OrderBy(x => x.name)) { var o = l.objet; yield return Prendre(o, null, "21_" + l.name); yield return Jusqua(() => T.Courante.StartsWith("V-0"), 4f); Verifier(new[] { "V-06", "V-07", "V-08" }.Contains(T.Courante), "souvenir : " + T.Courante); yield return new WaitForSeconds(.6f); Image("21_" + l.name + "_c"); yield return Lacher(o); yield return new WaitForSeconds(2f); Verifier(o.Centre.y > o.Repos.y + .8f, "lachee, elle monte"); if (l.name.EndsWith("1")) { Regarder(o.Centre); Image("22_lanterne_monte"); } yield return Jusqua(() => o.ouvert, 8f); Verifier(o.ouvert && Vector3.Distance(o.Centre, o.Repos) < .01f, "une lanterne revient"); }
            yield return Presser(I("Stele"), "V-09", "23_stele"); yield return Presser(re.vasques[3], "J-06", "24_vasque"); T.ToutEffacer();
            if (!re.PortesOuvertes) { Placer(re.medaillon.Centre); Regarder(new Vector3(0, -21.6f, 142.2f)); } Time.timeScale = 4f; yield return Dit("V-02", 20f); Time.timeScale = 1f; Placer(re.medaillon.Centre + Vector3.back * .8f); Regarder(new Vector3(0, -21.7f, 142f)); yield return new WaitForSeconds(3f); Image("25_rencontre"); Verifier(Sons.Instance.LieuActif == "Rencontre" && re.recueillis.apparition > .9f, "trois figures"); float mini = 9f; yield return Recit("V-03"); Image("26_ilvane"); yield return Recit("J-03"); Image("27_teour"); foreach (var id in new[] { "J-04", "J-05" }) { yield return Dit(id, 30f); mini = Mathf.Min(mini, Sons.Instance.NiveauMusique); } Verifier(mini > .05f && Sons.Instance.MusiqueJoue, $"la musique ne s'arrete pas pendant la rencontre ({mini:F2})"); Time.timeScale = 4f; yield return Jusqua(() => re.PortesOuvertes, 30f); Time.timeScale = 1f; Verifier(re.PortesOuvertes, "les deux portes appellent"); T.ToutEffacer(); yield return new WaitForSeconds(4f);
            foreach (var (p, id) in new[] { (re.rentrer, "V-04"), (re.rester, "V-05") }) { Placer(p.transform.position + (re.medaillon.Centre - p.transform.position).normalized * 1.5f); Regarder(p.transform.position + Vector3.up * 1.2f); Verifier(Mathf.Approximately(p.duree, 4f), "quatre secondes pour renoncer"); yield return Dit(id, 5f); Image("28_" + id); Placer(new Vector3(0, 0, 135f)); T.ToutEffacer(); yield return new WaitForSeconds(.5f); }
            Placer(new Vector3(0, 0, 149f)); Regarder(new Vector3(0, -15f, 230f)); yield return new WaitForSeconds(.5f); Image("29_chemin"); yield return Dit("J-08", 12f);
        }
    }
}
