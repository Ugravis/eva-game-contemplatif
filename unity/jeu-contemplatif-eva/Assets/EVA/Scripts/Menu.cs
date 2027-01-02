using System.Collections;
using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Eva
{
    /// <summary>
    /// Menu du jeu, au lancement et a tout moment : bouton Menu de la manette gauche ; a mains nues, paume gauche vers soi et pouce contre index ;
    /// Echap au clavier. Un rayon part de la main : on vise une ligne de loin, puis gachette ou pincement. Rien a toucher. Le jeu est arrete pendant ce temps.
    /// Une carte du ciel : chaque choix est une planete sur son orbite. Les fonds sont dessines par interface_astres.py, dans les memes reperes.
    /// </summary>
    public class Menu : MonoBehaviour
    {
        public static Menu Instance { get; private set; }
        public enum Page { Ferme, Message, Depart, Jeu, Scenes, Confirmer, APropos, Histoire, Site, Credits, Sortie, Fin, Titre }

        [System.Serializable] public class Ligne { public Transform racine; public Renderer astre; public TextMeshPro texte; }
        public Transform panneau; public TextMeshPro titre, note, message; public Ligne[] lignes; public Renderer fond, orbites, etoiles, halo, anneau, curseur; public LineRenderer rayon;
        [Tooltip("Fonds : liste, scenes, message. Les orbites, devant, ont les memes reperes.")] public Texture2D[] ciels, traits; public Texture2D astres, mondes;
        public AudioClip sonSurvol, sonChoix, sonOuvrir; [Tooltip("Jouee sur l'ecran de fin, sous le titre du jeu.")] public AudioClip musiqueFin; [Tooltip("Des le lancement, et chaque fois que le menu est ouvert.")] public AudioClip musiqueTitre;
        [Tooltip("Nom de chaque scene et son titre dans la liste.")] public Bandeau.Titre[] scenes = new Bandeau.Titre[0];

        public Page Actuelle { get; private set; }
        public bool Ouvert => Actuelle != Page.Ferme;
        /// <summary>Vrai quand le menu a arrete le temps.</summary>
        public bool Pause { get; private set; }
        /// <summary>Lignes affichees, pour les essais.</summary>
        public IReadOnlyList<(string texte, System.Action faire)> Choix => choix;

        /// <summary>Une unite de dessin, en metres : le fond fait 1200 x 750 unites, origine au centre.</summary>
        public const float U = .0006f;
        /// <summary>Profondeur des plans, en metres du panneau : etoiles et brume derriere, planetes et textes devant. En relief, la tete qui bouge les fait glisser les uns devant les autres.</summary>
        public const float ZEtoiles = .50f, ZFond = .17f, ZOrbites = .07f, ZAstre = -.012f, ZTexte = -.030f, Echelle = 1.85f;
        /// <summary>Agrandit un plan lointain pour qu'il garde la meme taille apparente.</summary>
        public static float Compenser(float z, float distance, float echelle) => 1f + z * echelle / distance;
        public const float Distance = 1.15f; const float TenirPince = .8f; const int File = 4120;
        static readonly int IdImage = Shader.PropertyToID("_Image"), IdCadrage = Shader.PropertyToID("_Image_ST"), IdCouleur = Shader.PropertyToID("_Couleur");
        readonly Rect[] zones = new Rect[8]; readonly Vector2[] places = new Vector2[8]; readonly float[] rayons = new float[8], tailles = new float[8];
        readonly List<(string texte, System.Action faire)> choix = new List<(string, System.Action)>();
        MaterialPropertyBlock bloc; InputAction bouton; AudioSource voix; float temps = 1f, pince; int vise = -1, clavier; bool arme, suivre; Page retour;
        InputAction[] posPointeur, rotPointeur; readonly Vector3[] sens = new Vector3[2]; int active; readonly Dictionary<Renderer, Material> mains = new Dictionary<Renderer, Material>();

        void Awake()
        {
            var j = GetComponentInParent<Joueur>(); if (Joueur.Instance && Joueur.Instance != j) return;
            Instance = this; bloc = new MaterialPropertyBlock(); voix = gameObject.AddComponent<AudioSource>(); voix.playOnAwake = false; voix.ignoreListenerPause = true; voix.spatialBlend = 0f; voix.volume = .5f; voix.reverbZoneMix = 0f;
            bouton = new InputAction("Menu", InputActionType.Button); foreach (var c in new[] { "{MenuButton}", "{Menu}", "menu" }) bouton.AddBinding("<XRController>{LeftHand}/" + c); bouton.Enable(); LongueVue.HorsLunette(transform); panneau.gameObject.SetActive(false); rayon.enabled = false;
            // Pose « aim » d'OpenXR : celle dont se servent les menus du casque.
            InputAction P(string m, string c) { var a = new InputAction(c, InputActionType.Value, "<XRController>{" + m + "}/" + c); a.Enable(); return a; }
            posPointeur = new[] { P("RightHand", "pointerPosition"), P("LeftHand", "pointerPosition") }; rotPointeur = new[] { P("RightHand", "pointerRotation"), P("LeftHand", "pointerRotation") };
        }
        void OnDestroy() { if (Instance != this) return; bouton.Disable(); foreach (var a in posPointeur) a.Disable(); foreach (var a in rotPointeur) a.Disable(); Reprendre(); Instance = null; }

        // ---------------------------------------------------------------- Pages

        /// <summary>Menu de lancement : rien n'est arrete, l'ecran est noir et la partie n'a pas commence.</summary>
        public void Accueil() { retour = Page.Ferme; Musique(musiqueTitre, .85f, 2.5f, true); if (direct) Page_(Page.Depart); else StartCoroutine(Ouverture()); direct = false; Placer(1f); }
        /// <summary>Apres une fin : le joueur sait deja jouer, le menu de lancement s'ouvre sans le message.</summary>
        bool direct;

        // ---------------------------------------------------------------- Ecrans du titre : ouverture et fin

        /// <summary>Le nom du jeu, seul sur le noir : aucun fond, aucune orbite. Une lettre geante, loin : en relief, elle a la taille d'un monument. Distance en metres, puis agrandissement.</summary>
        const float LoinTitre = 8f, GrandTitre = 27f, TitreFin = 2f, PremierePage = 5.5f, DureePage = 5f, Chargement = 2f;
        /// <summary>Ecran de fin : le titre, plus pres qu'a l'ouverture mais au meme endroit dans la vue ; dessous, un panneau de menu, un peu plus petit, incline vers les yeux. Derriere eux, un seul champ d'etoiles.</summary>
        const float LoinFin = 4.6f, LoinEtoiles = 7f, HautTitre = 7.5f, BasPanneau = .262f, PenteFin = 12.5f, EchelleFin = 1.42f;
        bool Nu => Actuelle == Page.Fin || Actuelle == Page.Titre;
        readonly List<Renderer> ciel = new List<Renderer>();
        bool signe; AudioSource orchestre; float butMusique, penteMusique = 1f, apparu;

        /// <summary>Musique des menus et de la fin, sur sa propre source : elle joue aussi quand le jeu est arrete.</summary>
        void Musique(AudioClip c, float v, float fondu, bool boucle = false)
        {
            if (!orchestre) { orchestre = gameObject.AddComponent<AudioSource>(); orchestre.playOnAwake = false; orchestre.spatialBlend = 0f; orchestre.reverbZoneMix = 0f; orchestre.ignoreListenerPause = true; orchestre.priority = 0; orchestre.volume = 0f; }
            if (c && (orchestre.clip != c || !orchestre.isPlaying)) { orchestre.Stop(); orchestre.clip = c; orchestre.loop = boucle; orchestre.volume = 0f; orchestre.Play(); }
            butMusique = v; penteMusique = Mathf.Max(v, orchestre.volume) / Mathf.Max(.02f, fondu);
        }
        void Fondre() { if (!orchestre || !orchestre.isPlaying) return; orchestre.volume = Mathf.MoveTowards(orchestre.volume, butMusique, penteMusique * Pas); if (butMusique <= 0f && orchestre.volume <= 0f) orchestre.Stop(); }
        public bool MusiqueJoue => orchestre && orchestre.isPlaying && butMusique > 0f;
        /// <summary>Vrai quand le joueur peut quitter l'ecran de fin.</summary>
        int vers;      // page du generique
        public bool FinPrete => Actuelle == Page.Fin && signe;
        static float Adoucir(float t) => Mathf.SmoothStep(0f, 1f, t);
        static float Pas => Mathf.Min(Time.unscaledDeltaTime, .05f);
        /// <summary>Le titre s'ouvre lentement : ses lettres s'ecartent et il recule un peu.</summary>
        void Dresser(float alpha, float t) { bool fin = Actuelle == Page.Fin; titre.alpha = alpha; titre.characterSpacing = Mathf.Lerp(2f, 10f, Adoucir(t / 7f)); titre.transform.localScale = Vector3.one * (GrandTitre * (fin ? LoinFin / LoinTitre * Echelle / EchelleFin : 1f) * (1.07f - .07f * Adoucir(t / 7f))); }

        /// <summary>Avant le tout premier menu : le nom du jeu, et une petite planete qui tourne le temps d'un chargement (feint, deux secondes). Puis le message.</summary>
        IEnumerator Ouverture()
        {
            Page_(Page.Titre); var astre = lignes[0]; astre.texte.text = ""; const float Entree = .9f, Sortie_ = .6f; var c = new Vector2(0f, -190f);
            for (float t = 0f; t < Entree + Chargement + Sortie_ && Actuelle == Page.Titre; t += Pas)
            {
                float sortie = 1f - Adoucir((t - Entree - Chargement) / Sortie_), roue = Adoucir((t - Entree + .3f) / .3f) * sortie; Dresser(Adoucir(t / Entree) * sortie, t);
                float a = -t * Mathf.PI * 2f / 1.25f; astre.racine.gameObject.SetActive(true); Image(astre.astre, astres, Case(1, 0), roue); astre.astre.transform.localPosition = Lieu(c.x + 40f * Mathf.Cos(a), c.y + 40f * Mathf.Sin(a), ZAstre); astre.astre.transform.localScale = Vector3.one * (11f * 2f / .94f * U);
                anneau.enabled = true; Image(anneau, astres, Case(1, 1), roue * .7f); anneau.transform.localPosition = Lieu(c.x, c.y, ZAstre + .004f); anneau.transform.localScale = Vector3.one * (40f * 2f / .947f * U); yield return null;
            }
            if (Actuelle == Page.Titre) { Page_(Page.Message); Bruit(sonOuvrir, .5f); }
        }

        /// <summary>
        /// Sur le noir, apres une fin : la musique, le nom du jeu, immense, puis un panneau de menu avec les noms de l'equipe et « Continuer ». Les pages
        /// avancent seules, la derniere reste. Rend la main quand le joueur a vise le bouton et valide.
        /// </summary>
        public IEnumerator Generique()
        {
            if (Ouvert) Fermer(); signe = false; vers = 0; apparu = 0f; Page_(Page.Fin); Placer(1f); titre.alpha = message.alpha = 0f; Voiler(0f); Musique(musiqueFin, .8f, .05f);
            for (float t = 0f; t < PremierePage; t += Pas) { Dresser(Adoucir((t - TitreFin) / 2.6f), t - TitreFin); yield return null; }
            signe = true; Page_(Page.Fin); Bruit(sonOuvrir, .5f); int fin = generique.Length - 1;
            for (float t = 0f; signe; t += Pas)
            {
                int p = Mathf.Min(Mathf.FloorToInt(t / DureePage), fin); float u = t - p * DureePage; if (p != vers) { vers = p; message.text = generique[p]; note.text = $"{p + 1} / {generique.Length}"; }
                float k = Adoucir(u / .8f) * (p == fin ? 1f : Adoucir((DureePage - u) / .6f)); Voiler(Adoucir(t / .9f)); Dresser(1f, PremierePage - TitreFin + t); message.alpha = k; message.transform.localPosition = Lieu(0f, 34f - 14f * (1f - Adoucir(u / .8f)), ZTexte); yield return null;
            }
            choix.Clear(); foreach (var l in lignes) l.racine.gameObject.SetActive(false); halo.enabled = false; note.text = ""; Musique(null, 0f, 1.4f);
            for (float t = 1f; t > 0f; t -= Pas / 1.4f) { titre.alpha = t; message.alpha = Mathf.Min(message.alpha, t); Voiler(t); yield return null; }
            Fermer(); direct = true;
        }
        /// <summary>Ecran de fin : six copies du semis tout autour du premier, en quinconce. Le ciel depasse alors la vue et son bord ne se voit jamais.</summary>
        void Border(bool oui)
        {
            if (oui && ciel.Count == 0)
            {
                var m = etoiles.GetComponent<MeshFilter>().sharedMesh; var t = m.bounds.size * .8f;
                for (int k = 0; k < 6; k++) { var g = new GameObject("Etoiles_" + k) { layer = etoiles.gameObject.layer }; g.transform.SetParent(etoiles.transform, false); float a = k * Mathf.PI / 3f; g.transform.SetLocalPositionAndRotation(new Vector3(Mathf.Cos(a) * t.x, Mathf.Sin(a) * t.y, 0f), Quaternion.Euler(0f, 0f, k % 2 == 0 ? 180f : 0f)); g.AddComponent<MeshFilter>().sharedMesh = m; var r = g.AddComponent<MeshRenderer>(); r.sharedMaterial = etoiles.sharedMaterial; var b = new MaterialPropertyBlock(); etoiles.GetPropertyBlock(b); r.SetPropertyBlock(b); ciel.Add(r); }
            }
            foreach (var r in ciel) r.enabled = oui;
        }

        /// <summary>Presence du panneau de fin, de 0 a 1 : fond, orbites, bouton ; les etoiles, elles, sont la des le titre.</summary>
        void Voiler(float v)
        {
            apparu = v; var e = new Vector4(1, 1, 0, 0); fond.enabled = orbites.enabled = v > .002f; Image(fond, ciels[2], e, Mathf.Min(v, .999f)); Image(orbites, traits[2], e, Mathf.Min(v, .999f));
            for (int k = 0; k < choix.Count; k++) { lignes[k].texte.alpha = v; Image(lignes[k].astre, astres, Case(k == vise ? 1 : 0, 0), Mathf.Min(v, .999f)); } note.alpha = v; if (v < .9f) halo.enabled = false;
        }

        public void Ouvrir()
        {
            var j = Joueur.Instance; if (Ouvert || !j || j.EnTransition) return;
            Pause = true; temps = Time.timeScale; Time.timeScale = 0f; AudioListener.pause = true; Page_(Page.Jeu); Placer(1f); Musique(musiqueTitre, .55f, 1.2f, true); Bruit(sonOuvrir);
        }

        public void Fermer()
        {
            if (!Ouvert) return; if (butMusique > 0f) Musique(null, 0f, Pause ? .8f : 2.5f); Actuelle = Page.Ferme; panneau.gameObject.SetActive(false); rayon.enabled = false; Reprendre();
            foreach (var x in mains) if (x.Key) { var m = x.Key.sharedMaterial; x.Key.sharedMaterial = x.Value; Destroy(m); } mains.Clear();
        }
        void Reprendre() { if (!Pause) return; Pause = false; Time.timeScale = temps; AudioListener.pause = false; }

        void Page_(Page p)
        {
            retour = p == Page.Depart || p == Page.Jeu ? p : retour; Actuelle = p; choix.Clear(); var j = Joueur.Instance; var intro = Introduction.Instance; note.text = ""; message.text = ""; message.lineSpacing = 8f; note.alpha = 1f; panneau.localScale = Vector3.one * (p == Page.Fin ? EchelleFin : Echelle);
            void A(string t, System.Action f) => choix.Add((t, f));
            if (p == Page.Message)
            {
                bool debut = retour == Page.Ferme; titre.text = debut ? "Un jeu contemplatif" : "Comment jouer"; note.text = debut ? "Viser « Compris », puis gâchette" : "";
                message.text = "Pour avancer, il suffit de passer\nde scène en scène avec les téléporteurs.\n\nTout le reste est facultatif :\ndes gestes pour s'amuser, ou pour\ncomprendre tous les détails de l'histoire.\n\nMenu : bouton de la manette gauche."; A(debut ? "Compris" : "Retour", () => Page_(debut ? Page.Depart : retour));
            }
            else if (p == Page.Depart) { titre.text = "Outrevoix"; A("Jouer", () => intro.Lancer()); A("Choisir une scène", () => Page_(Page.Scenes)); A("Comment jouer", () => Page_(Page.Message)); Annexes(); A("Quitter le jeu", () => Page_(Page.Sortie)); }
            else if (p == Page.Jeu)
            {
                titre.text = "Pause"; A("Reprendre", Fermer); if (intro && intro.Lancee && intro.Actuelle < Introduction.Etape.Capsule) A("Passer l'introduction", () => { Fermer(); intro.AllerCapsule(); });
                A("Recommencer", () => Page_(Page.Confirmer)); A("Choisir une scène", () => Page_(Page.Scenes)); A("Comment jouer", () => Page_(Page.Message)); A("À propos", () => Page_(Page.APropos)); A("Quitter le jeu", () => Page_(Page.Sortie));
            }
            else if (p == Page.APropos) { titre.text = "À propos"; Annexes(); A("Retour", () => Page_(retour)); }
            else if (p == Page.Histoire)
            {
                var r = recits[recit]; titre.text = r.titre; message.text = r.texte; note.text = recit == 0 ? "" : $"{recit} / {recits.Length - 1}";
                // De gauche a droite : revenir, sortir, avancer. Chaque bouton garde sa place d'une page a l'autre.
                bool fin = recit == recits.Length - 1; if (recit > 0) A("Précédent", () => { recit--; Page_(Page.Histoire); }); if (!fin) A("Retour", Quitter); if (fin) A("Fermer", Quitter); else A(recit == 0 ? "Tout révéler" : "Suivant", () => { recit++; Page_(Page.Histoire); });
            }
            else if (p == Page.Site) { titre.text = "Site internet"; message.text = site; A("Retour", Quitter); }
            else if (p == Page.Credits) { titre.text = "Crédits"; message.text = credits[nom]; message.richText = true; note.text = $"{nom + 1} / {credits.Length}"; if (nom == 0) { A("Retour", Quitter); A("Suite", () => { nom = 1; Page_(Page.Credits); }); } else { A("Précédent", () => { nom = 0; Page_(Page.Credits); }); A("Fermer", Quitter); } }
            else if (p == Page.Scenes) { titre.text = "Choisir une scène"; foreach (var s in scenes) { var x = s; A(s.texte, () => { Fermer(); j.Choisir(x.scene); }); } A("Retour", () => Page_(retour)); }
            else if (p == Page.Titre) titre.text = "Outrevoix";
            else if (p == Page.Fin) { titre.text = "Outrevoix"; message.text = generique[vers]; message.richText = true; if (signe) { note.text = $"{vers + 1} / {generique.Length}"; A("Continuer", () => signe = false); } }
            else if (p == Page.Sortie) { titre.text = "Quitter le jeu ?"; A("Non, rester", () => Page_(retour)); A("Oui, quitter", Sortir); }
            else { titre.text = "Tout recommencer ?"; A("Non, continuer", () => Page_(retour)); A("Oui, depuis le début", () => { Fermer(); j.Recommencer(); }); }
            void Annexes() { A("L'histoire", () => { recit = 0; Page_(Page.Histoire); }); A("Site internet", () => Page_(Page.Site)); A("Crédits", () => { nom = 0; Page_(Page.Credits); }); }
            void Quitter() => Page_(retour == Page.Jeu ? Page.APropos : retour);
            for (int k = 0; k < lignes.Length; k++) { bool oui = k < choix.Count; lignes[k].racine.gameObject.SetActive(oui); if (oui) lignes[k].texte.text = choix[k].texte; } Disposer();
            vise = -1; clavier = 0; arme = false; sens[0] = sens[1] = Vector3.zero; panneau.gameObject.SetActive(true); Eclairer();
            // Les mains passent par-dessus le noir du lancement : on voit d'ou part le rayon.
            if (mains.Count == 0) foreach (var h in new[] { j.mainGauche, j.mainDroite }) if (h.TryGetComponent<Main>(out var m) && m.rendu) { mains[m.rendu] = m.rendu.sharedMaterial; m.rendu.sharedMaterial = new Material(m.rendu.sharedMaterial) { renderQueue = File }; }
        }

        static void Sortir()
        {
#if UNITY_EDITOR
            UnityEditor.EditorApplication.isPlaying = false;
#else
            Application.Quit();
#endif
        }

        /// <summary>Place les planetes, leurs noms et les zones a viser. Unites de dessin.</summary>
        void Disposer()
        {
            bool texte = message.text != "", liste = !texte && Actuelle != Page.Scenes; int ciel = liste ? 0 : texte ? 2 : 1; Image(fond, ciels[ciel], new Vector4(1, 1, 0, 0)); Image(orbites, traits[ciel], new Vector4(1, 1, 0, 0)); int n = choix.Count; float pas = n <= 3 ? 98f : n == 4 ? 86f : n < 7 ? 70f : 59f; 
            bool fini = Actuelle == Page.Fin; fond.enabled = orbites.enabled = !Nu; etoiles.enabled = Actuelle != Page.Titre; Border(fini);
            etoiles.transform.SetLocalPositionAndRotation(Vector3.forward * ZEtoiles, Quaternion.identity); etoiles.transform.localScale = Vector3.one * Compenser(ZEtoiles, Distance, Echelle); titre.transform.localRotation = Quaternion.identity; titre.alpha = message.alpha = 1f; titre.characterSpacing = 0f; titre.enableVertexGradient = Nu; if (Nu) titre.colorGradient = new VertexGradient(Color.white, Color.white, new Color(.66f, .50f, 1f), new Color(.66f, .50f, 1f));
            titre.transform.localScale = Vector3.one * (Actuelle == Page.Depart ? 1.45f : 1f); message.transform.localScale = Vector3.one; note.transform.localPosition = fini ? Lieu(0f, 196f, ZTexte) : Lieu(liste ? 205f : 0f, liste ? -222f : -272f, ZTexte);
            titre.transform.localPosition = Lieu(0f, Actuelle == Page.Scenes ? 262f : texte ? 232f : 247f, ZTexte * 1.6f); message.transform.localPosition = Lieu(0f, 32f, ZTexte);
            if (fini)
            {
                // Le titre et les etoiles sont places depuis les yeux, puis ramenes dans le repere du panneau, qui est plus bas et incline.
                var r = Quaternion.Inverse(Quaternion.Euler(PenteFin, 0f, 0f)); Vector3 Vu(float angle, float loin) => r * (new Vector3(0f, Mathf.Tan(angle * Mathf.Deg2Rad) * loin + BasPanneau, loin - Distance)) / EchelleFin;
                titre.transform.SetLocalPositionAndRotation(Vu(HautTitre, LoinFin), r); etoiles.transform.SetLocalPositionAndRotation(Vu(-1f, LoinEtoiles), r); etoiles.transform.localScale = Vector3.one * (LoinEtoiles * 2.6f / (Distance * EchelleFin)); Dresser(1f, 99f);
            }
            else if (Nu)
            {
                // Plans lointains : la hauteur est donnee en metres a cette distance. Le bouton, lui, reste a portee du rayon.
                float zt = (LoinTitre - Distance) / Echelle; Dresser(1f, 99f); titre.transform.localPosition = new Vector3(0f, 1.05f / Echelle, zt);
            }
            for (int k = 0; k < n; k++)
            {
                if (Actuelle == Page.Scenes && k < 4) { float x = new[] { -330f, -120f, 125f, 330f }[k]; places[k] = new Vector2(x, -525f + 560f * Mathf.Sqrt(1f - x * x / (760f * 760f))); rayons[k] = 88f; Nom(k, new Vector2(places[k].x, places[k].y - 136f), true, .0186f); zones[k] = new Rect(places[k].x - 103f, places[k].y - 165f, 206f, 275f); }
                else if (Actuelle == Page.Scenes) { places[k] = new Vector2(-66f, -252f); rayons[k] = 15f; Nom(k, new Vector2(-38f, -252f), false, .0205f); zones[k] = new Rect(-130f, -290f, 260f, 76f); }
                else if (texte) { float L = 250f, yb = -196f; int m = Actuelle == Page.Histoire ? 3 : n, c = m > n && k == n - 1 ? m - 1 : k; float x = (c - (m - 1) * .5f) * L; places[k] = new Vector2(x - 92f, yb); rayons[k] = 20f; Nom(k, new Vector2(x - 58f, yb), false, n == 1 ? .0245f : .0215f); zones[k] = new Rect(x - L * .5f, yb - 50f, L, 100f); }
                else { float y = ((n - 1) * .5f - k) * pas; places[k] = new Vector2(-210f + Mathf.Sqrt(212f * 212f - y * y), y - 15f); rayons[k] = n > 4 ? 19f : 22f; Nom(k, new Vector2(60f, y - 15f), false, .0245f); zones[k] = new Rect(-60f, y - 15f - pas * .5f, 520f, pas); }
                tailles[k] = 1f; lignes[k].astre.transform.localPosition = Lieu(places[k].x, places[k].y, ZAstre); lignes[k].astre.transform.localScale = Vector3.one * (rayons[k] * 2f / .94f * U);
            }
        }
        void Nom(int k, Vector2 p, bool milieu, float em) { var t = lignes[k].texte; t.fontSize = em * 10f; t.alignment = milieu ? TextAlignmentOptions.Center : TextAlignmentOptions.Left; t.transform.localPosition = new Vector3(p.x * U + (milieu ? 0f : t.rectTransform.sizeDelta.x * .5f), p.y * U, ZTexte); }
        static Vector3 Lieu(float x, float y, float z) => new Vector3(x * U, y * U, z);
        /// <summary>Case (x, y) d'une image de 2 x 2 cases, comptee depuis le haut a gauche.</summary>
        static Vector4 Case(int x, int y) => new Vector4(.5f, .5f, x * .5f, (1 - y) * .5f);
        void Image(Renderer r, Texture2D t, Vector4 cadrage, float alpha = 1f) { bloc.Clear(); bloc.SetTexture(IdImage, t); bloc.SetVector(IdCadrage, cadrage); if (alpha < 1f) bloc.SetColor(IdCouleur, new Color(1, 1, 1, alpha)); r.SetPropertyBlock(bloc); }

        // ---------------------------------------------------------------- A chaque image

        void Update()
        {
            if (Instance != this) return; Fondre();
            if (Demande()) { if (!Ouvert) Ouvrir(); else if (retour == Page.Jeu && Actuelle != Page.Fin) Fermer(); return; }
            if (!Ouvert) return; Placer(1f - Mathf.Exp(-5f * Time.unscaledDeltaTime)); Viser(); if (Ouvert) Grossir();
        }

        bool Demande()
        {
            if (Keyboard.current != null && Keyboard.current.escapeKey.wasPressedThisFrame || bouton.WasPressedThisFrame()) return true;
            var j = Joueur.Instance; if (!j || !j.mainGauche.TryGetComponent<Main>(out var m)) return false;
            bool geste = m.Pince && !m.Tient && Vector3.Angle(m.PoseTenue.rotation * Vector3.right, j.tete.position - m.PoseTenue.position) < 42f;      // la paume gauche regarde vers +x de sa pose
            float avant = pince; pince = geste ? pince + Time.unscaledDeltaTime : 0f; return avant < TenirPince && pince >= TenirPince;
        }

        /// <summary>Devant le joueur, a un peu plus d'un metre. Le panneau ne bouge que si le joueur s'en detourne ou s'en eloigne.</summary>
        void Placer(float k)
        {
            var t = Joueur.Instance.tete; var plat = Vector3.ProjectOnPlane(t.forward, Vector3.up); if (plat.sqrMagnitude < .01f) plat = Vector3.ProjectOnPlane(t.up, Vector3.up); plat.Normalize();
            bool fin = Actuelle == Page.Fin; var but = t.position + plat * Distance + Vector3.up * (fin ? -BasPanneau : -.01f); var droit = Quaternion.LookRotation(plat); var r = fin ? droit * Quaternion.Euler(PenteFin, 0f, 0f) : droit;
            if (k < 1f) { float a = Vector3.Angle(Vector3.ProjectOnPlane(panneau.forward, Vector3.up), plat), d = Vector3.Distance(panneau.position, but); if (a > 38f || d > .8f) suivre = true; else if (a < 3f && d < .04f) suivre = false; if (!suivre) return; }
            panneau.SetPositionAndRotation(Vector3.Lerp(panneau.position, but, k), Quaternion.Slerp(panneau.rotation, r, k));
        }

        /// <summary>Epaule approximative : de la partent les rayons a mains nues.</summary>
        public static Vector3 Epaule(bool gauche)
        {
            var t = Joueur.Instance.tete; var droite = Vector3.Cross(Vector3.up, Vector3.ProjectOnPlane(t.forward, Vector3.up)).normalized; return t.position + Vector3.down * .18f + droite * (gauche ? -.17f : .17f);
        }

        /// <summary>Rayon d'une main : la ou pointe la manette ; sinon, de l'epaule vers la main, lisse pour ne pas trembler au pincement.</summary>
        Ray Pointer(int h, Main m)
        {
            var q = rotPointeur[h].ReadValue<Quaternion>();
            if (!m.simulee && !m.Suivie && q.x * q.x + q.y * q.y + q.z * q.z + q.w * q.w > .5f) { var o = m.transform.parent; return new Ray(o.TransformPoint(posPointeur[h].ReadValue<Vector3>()), o.rotation * (q * Vector3.forward)); }
            var p = m.PoseTenue.position; var d = (p - Epaule(m.gauche)).normalized; sens[h] = sens[h] == Vector3.zero || m.simulee ? d : Vector3.Slerp(sens[h], d, 1f - Mathf.Exp(-14f * Time.unscaledDeltaTime)); return new Ray(p, sens[h]);
        }

        void Viser()
        {
            if (choix.Count == 0) { vise = -1; curseur.enabled = rayon.enabled = false; return; }      // titre seul : rien a choisir encore
            var j = Joueur.Instance; int avant = vise; vise = -1; bool valider = false, main = false, dessus = false; Vector3 point = default; Main qui = null; Ray trait = default;
            // Un seul rayon : celui de la derniere main qui a valide.
            Main M(int h) => (h == 0 ? j.mainDroite : j.mainGauche).TryGetComponent<Main>(out var m) && m.Visible ? m : null;
            if (M(1 - active) && (!M(active) || M(1 - active).Clic)) active = 1 - active;
            if (M(active)) { main = true; qui = M(active); trait = Pointer(active, qui); dessus = Croise(trait.origin, trait.direction, out point); if (dessus) vise = LigneA(point); valider = qui.Clic && vise >= 0; }
            else      // PC : fleches, puis Entree
            {
                var c = Keyboard.current; if (c != null) { int d = (c.downArrowKey.wasPressedThisFrame ? 1 : 0) - (c.upArrowKey.wasPressedThisFrame ? 1 : 0); if (d != 0) clavier = (clavier + d + choix.Count) % choix.Count; }
                vise = clavier;
            }
            if (j.interagir.WasPressedThisFrame()) { valider = true; if (vise < 0) vise = clavier; }
            curseur.enabled = dessus; if (dessus) curseur.transform.localPosition = new Vector3(point.x, point.y, ZTexte - .006f);
            rayon.enabled = main; if (main) { rayon.SetPosition(0, trait.origin + trait.direction * .05f); rayon.SetPosition(1, dessus ? panneau.TransformPoint(point) : trait.origin + trait.direction * 1.6f); }
            if (vise != avant) { Eclairer(); if (vise >= 0 && main) { Bruit(sonSurvol, .5f); qui.Vibrer(.12f, .02f); } }
            if (!arme) { arme = true; return; }      // la pression qui a ouvert cette page ne valide rien
            if (!valider || vise < 0) return; if (qui) qui.Vibrer(.45f, .05f); Bruit(sonChoix); choix[vise].faire();
        }

        bool Croise(Vector3 o, Vector3 d, out Vector3 p)
        {
            var a = panneau.InverseTransformPoint(o); var b = panneau.InverseTransformDirection(d); p = default; if (b.z < 1e-3f || a.z > 0f) return false;
            p = a - b * (a.z / b.z); return Mathf.Abs(p.x) < 560f * U && Mathf.Abs(p.y) < 340f * U;
        }
        int LigneA(Vector3 p) { for (int k = 0; k < choix.Count; k++) if (zones[k].Contains((Vector2)p / U)) return k; return -1; }

        void Eclairer()
        {
            for (int k = 0; k < choix.Count; k++) { bool oui = k == vise; bool monde = Actuelle == Page.Scenes && k < 4; Image(lignes[k].astre, monde ? mondes : astres, monde ? Case(k % 2, k / 2) : Case(oui ? 1 : 0, 0)); lignes[k].texte.color = oui ? Color.white : new Color(.84f, .78f, .95f); }
            halo.enabled = vise >= 0; anneau.enabled = vise >= 0 && vise < 4 && Actuelle == Page.Scenes; if (vise < 0) return; Image(halo, astres, Case(0, 1)); Image(anneau, astres, Case(1, 1)); Grossir();
        }
        /// <summary>La planete visee grossit ; sa lueur et son anneau la suivent.</summary>
        void Grossir()
        {
            for (int k = 0; k < choix.Count; k++)
            {
                float but = k != vise ? 1f : rayons[k] > 50f ? 1.28f : 1.45f; tailles[k] = Mathf.Lerp(tailles[k], but, 1f - Mathf.Exp(-16f * Time.unscaledDeltaTime)); float r = rayons[k] * tailles[k] * U; lignes[k].astre.transform.localPosition = Lieu(places[k].x, places[k].y, ZAstre - .09f * (tailles[k] - 1f)); lignes[k].astre.transform.localScale = Vector3.one * (r * 2f / .94f); if (k != vise) continue;
                halo.transform.localPosition = anneau.transform.localPosition = lignes[k].astre.transform.localPosition; halo.transform.localScale = Vector3.one * (r * 2f / .6f); anneau.transform.localScale = Vector3.one * (r * 2f * 1.38f / .947f);
            }
        }
        // ---------------------------------------------------------------- Textes des annexes

        int recit, nom;      // pages de l'histoire et des credits
        /// <summary>L'histoire en bref, fins comprises. La premiere page previent le joueur.</summary>
        static readonly (string titre, string texte)[] recits =
        {
            ("Attention", "Ces pages racontent toute l'histoire,\njusqu'aux deux fins.\n\nMieux vaut avoir déjà traversé\nles quatre scènes."),
            ("La capsule", "Vous venez d'une époque proche de la nôtre.\nVous voyagez dans l'espace-temps, à bord\nd'une capsule entourée d'un anneau.\n\nEn plein trajet, l'anneau se brise. La capsule\ndérive, loin de tout, et lance un message :\n« Il y a quelqu'un ? »"),
            ("L'écoute", "L'appel se perd dans le temps. Il arrive\nbien avant vous, chez un peuple qui vit\nau bord de l'eau.\n\nUn cristal violet se met à répéter une phrase.\nNaëm passe sa vie à l'étudier. Elle est\nla première à la comprendre : quelqu'un,\nquelque part, est seul et cherche les autres."),
            ("Le temple", "Pour mieux entendre, ce peuple taille\nun anneau de pierre, et un temple autour.\n\nUne nuit, l'anneau s'allume : il ouvre\nun passage vers une autre terre.\n\nPlus tard, l'eau monte et couvre tout.\nCent barques mènent le peuple à l'anneau."),
            ("Votre arrivée", "Votre capsule tombe là, très longtemps après.\nLe temple est en ruine, et votre propre appel\nest gravé dans la pierre.\n\nLes grands anneaux relient des lieux, mais\naussi des époques. En les suivant,\nvous traversez toute leur histoire."),
            ("La cité", "De l'autre côté, ils ont bâti une ville\nlumineuse. Depuis mille ans, ils y cherchent\nqui a parlé, avec des anneaux toujours\nplus grands.\n\nIlvane, qui les dessine, a une idée :\ndepuis la lune, leur réponse porterait\nplus loin."),
            ("La lune", "Sur la lune, ils construisent le plus grand\nanneau de tous, et répondent enfin :\n« Nous sommes là. »\n\nC'est trop puissant. L'anneau se rompt,\net son rayon fend leur planète en deux."),
            ("Le dernier veilleur", "Quelques survivants s'abritent sous les dômes\nde la lune. L'air manque.\n\nTéour reste le dernier. Il grave les murs,\npour que quelqu'un sache.\n\nCe peuple a disparu parce qu'il a voulu\nvous répondre."),
            ("Le temple des airs", "Leurs âmes marchent vers une lumière,\nau-dessus des nuages. Elles attendaient\nencore celui qui avait appelé.\n\nNaëm, Ilvane et Téour vous accueillent.\nPersonne ne vous en veut : vous cherchiez\nquelqu'un, et il y avait quelqu'un."),
            ("Rentrer, ou rester", "Rentrer : la capsule est réparée, il pleut.\nLa radio s'allume : « Il y a quelqu'un ? »\nCe sont vos mots. Cette fois, vous répondez.\n\nRester : l'aube se lève sur la cité.\nCeux qui ne vous voyaient pas sont tous\ntournés vers vous, et vous saluent."),
            ("La boucle", "Sans votre appel, pas d'anneau.\nSans anneau, pas de capsule,\net donc pas d'appel.\n\nPersonne ne sait qui a commencé.\n\nPour en apprendre davantage :\noutrevoix.ulysse.host"),
        };
        const string site = "outrevoix.ulysse.host\n\nDonnez votre avis sur le jeu,\net découvrez-en plus : l'histoire,\nles lieux et les coulisses.";
        /// <summary>Deux pages : tout sur une seule touchait le titre et les bords.</summary>
        static readonly string[] credits =
        {
            "<size=118%>Ulysse Pennetier</size>\nScénario, narration, interactions,\neffets sonores, site web\n\n<size=118%>Valentin Babic</size>\nConception des scènes, musiques",
            "Merci à EVA Games à Troyes,\nà l'IUT de Troyes, département MMI,\net aux testeurs.\n<size=50%>\n</size><size=84%>Créé avec Unity et Blender\nPolice Forum, de Denis Masharov\nIcônes Phosphor Icons</size>\n<size=50%>\n</size>À ceux qui écoutent encore.",
        };
        /// <summary>Ecran de fin : une page apres l'autre, sous le titre ; la derniere reste, avec le bouton.</summary>
        static readonly string[] generique =
        {
            "<size=130%>Ulysse Pennetier</size>\nScénario, narration, interactions,\neffets sonores, site web",
            "<size=130%>Valentin Babic</size>\nConception des scènes, musiques",
            "Merci à EVA Games à Troyes,\nà l'IUT de Troyes, département MMI,\net aux testeurs",
            "Créé avec Unity et Blender\nPolice Forum, de Denis Masharov\nIcônes Phosphor Icons",
            "Merci d'avoir joué.\n\nÀ ceux qui écoutent encore.",
        };

        void Bruit(AudioClip c, float v = 1f) { if (c) voix.PlayOneShot(c, v); }

        /// <summary>Choisit une ligne par son texte, pour les essais.</summary>
        public bool Prendre(string texte) { foreach (var c in choix) if (c.texte == texte) { c.faire(); return true; } return false; }
        /// <summary>Milieu d'une ligne, dans le monde, pour les essais.</summary>
        public Vector3 Milieu(int k) => panneau.TransformPoint((Vector3)zones[k].center * U);
    }
}
