using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.XR;
using UnityEngine.Video;

namespace Eva
{
    /// <summary>
    /// Deroule de l'introduction : attente, film, impact, reveil, capsule, ejection, devoilement. Chaque etape pose elle-meme
    /// l'etat dont elle a besoin (<see cref="Etat"/>), et peut donc etre lancee seule. Les reponses de la capsule sont dans RecitScene1.
    /// Operateur, au clavier : F5 lancer, F6 etape suivante, F7 aller a la capsule, F8 recommencer.
    /// </summary>
    public class Introduction : MonoBehaviour
    {
        public enum Etape { Attente, Film, Impact, Reveil, Capsule, Ejection, Devoilement }
        public static Introduction Instance { get; private set; }

        /// <summary>Etape de depart ; Attente pour une partie normale.</summary>
        public static Etape debut;
        /// <summary>Vrai : la partie commence directement dans la capsule, sans attente ni film. Pour les essais.</summary>
        public static bool sauter;
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Remise() { Instance = null; debut = Etape.Attente; sauter = false; }

        public Capsule capsule;
        public Ambiance ambiance;
        public RecitScene1 recit;
        public Interactif bouton;

        [Header("Film")]
        public VideoPlayer film;
        public AudioSource sonFilm;
        public Renderer ecranFilm;
        public float distanceEcran = 4f, finFilm = 49.9f;

        [Header("Decor")]
        [Tooltip("Cache tant que la porte est fermee.")] public Renderer[] exterieur;
        [Tooltip("Cache seulement dans le noir.")] public Renderer[] interieur;

        [Header("Lumiere de la capsule")]
        [Range(0, 1), Tooltip("Part de lumiere retiree quand la porte est fermee.")] public float obscurite = .82f;
        public float forceRouge = 1.1f;
        [Tooltip("Lueur rouge : pres de la porte, puis pres du bouton quand le joueur n'avance pas.")] public Vector3 rougePorte, rougeBouton;
        public Renderer neons; public int materiauNeon = 2;
        public Renderer panneau;
        [ColorUsage(false, true)] public Color panneauRouge = new Color(2.2f, .16f, .08f), panneauBlanc = new Color(2f, 2f, 2.1f);

        [Header("Ejection")]
        public Transform[] verrous;
        [Tooltip("Sens ou sautent les verrous.")] public Vector3 versInterieur = Vector3.back;
        public Renderer trait;
        public ParticleSystem etincelles, poussiere;

        [Header("Sons")]
        public AudioClip impact;
        public AudioClip acouphene, coeur, souffle, relais, verrou, sifflement, echo;

        public Etape Actuelle { get; private set; }
        /// <summary>Vrai une fois la partie lancee et calibree.</summary>
        public bool Lancee { get; private set; }
        public double TempsFilm => film.time;
        /// <summary>Autre scene choisie au lancement ; vide pour jouer celle-ci.</summary>
        public string Ailleurs { get; private set; } = "";

        static readonly int IdRouge = Shader.PropertyToID("_CapsuleRouge"), IdReglage = Shader.PropertyToID("_CapsuleReglage"), IdEmission = Shader.PropertyToID("_EmissionColor"), IdCouleur = Shader.PropertyToID("_Couleur"), IdIntensite = Shader.PropertyToID("_Intensite"), IdImage = Shader.PropertyToID("_Image");
        static Joueur J => Joueur.Instance;
        static Textes T => Textes.Instance;

        MaterialPropertyBlock bloc; RenderTexture image; AudioSource sifflet, battement; AudioLowPassFilter etouffe;
        Color emissionNeon; Vector3[] posVerrous; Vector3 sensVerrou; Quaternion[] rotVerrous;
        bool lancer, passer;
        float sombre, eblouit, rouge, versBouton, blanc, veille = 1f, eclatNeon = 1f, butNeon = 1f, attenteNeon;

        void Awake()
        {
            Instance = this; bloc = new MaterialPropertyBlock();
            emissionNeon = neons.sharedMaterials[materiauNeon].GetColor(IdEmission);
            posVerrous = Array.ConvertAll(verrous, v => v.localPosition); rotVerrous = Array.ConvertAll(verrous, v => v.localRotation); sensVerrou = capsule.porte.InverseTransformVector(versInterieur);
            sifflet = Boucle(acouphene); battement = Boucle(coeur);
            ecranFilm.enabled = false; Trait(0f);
        }

        AudioSource Boucle(AudioClip c) { var s = gameObject.AddComponent<AudioSource>(); s.playOnAwake = false; s.loop = true; s.clip = c; s.volume = 0f; s.priority = 10; s.spatialBlend = 0f; s.reverbZoneMix = 0f; s.bypassListenerEffects = true; return s; }

        void OnDestroy()
        {
            if (image) { film.targetTexture = null; image.Release(); Destroy(image); }
            if (etouffe) Destroy(etouffe);
            if (Instance != this) return;
            Instance = null; Shader.SetGlobalVector(IdRouge, Vector4.zero); Shader.SetGlobalVector(IdReglage, Vector4.zero);
            if (J) { J.Paupieres(1f, 0f); J.Dehors(0f); }
            if (Interactions.Instance) Interactions.Instance.bloque = false;
        }

        // ---------------------------------------------------------------- Lancement

        /// <summary>Noir, consigne et menu, jusqu'a « Jouer » ou l'operateur. Le joueur est calibre juste apres.</summary>
        public IEnumerator Accueil()
        {
            Actuelle = Etape.Attente; Lancee = false; lancer = false; Ailleurs = "";
            if (sauter || debut != Etape.Attente) yield break;
            Etat(Etape.Attente); PreparerFilm();
            yield return null;
            var menu = Menu.Instance; if (menu) menu.Accueil();
            while (menu && menu.Actuelle == Menu.Page.Titre && !lancer) yield return null;      // d'abord le nom du jeu, seul
            T.Consigne("Placez-vous sur le repère,\nface à la longueur de la salle.");
            while (!lancer) { if (!menu && J.interagir.WasPressedThisFrame()) break; yield return null; }
            if (menu) menu.Fermer(); T.Consigne("");
        }

        const string Passer = "Maintenir la gâchette : passer la vidéo"; const float TenirPasser = 2f, SansPasser = 2f;
        /// <summary>Gachette, pincement ou touche Entree, tant qu'ils sont maintenus.</summary>
        static bool Maintien()
        {
            if (J.interagir.IsPressed()) return true;
            foreach (var t in new[] { J.mainGauche, J.mainDroite }) if (t.TryGetComponent<Main>(out var m) && m.Maintenu) return true; return false;
        }

        /// <summary>Demarre le deroule. Rend vrai si l'image doit s'ouvrir en fondu, faux si l'introduction s'en charge.</summary>
        public bool Commencer()
        {
            Lancee = true; var e = sauter ? Etape.Capsule : debut == Etape.Attente ? Etape.Film : debut;
            debut = Etape.Attente; StopAllCoroutines(); Etat(e); StartCoroutine(Derouler(e)); return e >= Etape.Capsule;
        }

        public void Lancer() => lancer = true;
        /// <summary>Scene choisie dans le menu de lancement.</summary>
        public void Choisir(string scene) { if (scene == Joueur.SceneDepart) AllerCapsule(); else { Ailleurs = scene; lancer = true; } }
        public void Suivante() { if (Lancee) passer = true; else lancer = true; }
        public void AllerCapsule()
        {
            if (!Lancee) { debut = Etape.Capsule; lancer = true; return; }
            if (Actuelle >= Etape.Capsule) return;
            StopAllCoroutines(); T.ToutEffacer(); Etat(Etape.Capsule); StartCoroutine(Derouler(Etape.Capsule));
        }
        /// <summary>Coupe tout avant un nouveau depart ; la scene est rechargee ensuite.</summary>
        public void Arreter() { StopAllCoroutines(); FermerFilm(); Etouffer(0f, 0f, 0f); }

        IEnumerator Derouler(Etape e)
        {
            var pile = new Stack<IEnumerator>();
            for (; ; e++)
            {
                if (Actuelle != e) Etat(e);
                passer = false; pile.Clear(); pile.Push(Jouer(e));
                // Les etapes sont lues ici, pas a pas : « etape suivante » peut les couper a tout moment.
                while (pile.Count > 0 && !passer)
                {
                    var h = pile.Peek(); if (!h.MoveNext()) { pile.Pop(); continue; }
                    if (h.Current is IEnumerator i) pile.Push(i); else yield return null;
                }
                if (passer) T.ToutEffacer();
                if (e == Etape.Devoilement) yield break;
            }
        }

        IEnumerator Jouer(Etape e) => e switch { Etape.Film => Film(), Etape.Impact => Impact(), Etape.Reveil => Reveil(), Etape.Capsule => TempsLibre(), Etape.Ejection => Ejection(), _ => Devoilement() };

        static IEnumerator Attendre(float d) { for (float t = 0f; t < d; t += Time.deltaTime) yield return null; }
        static IEnumerator Varier(float d, Action<float> f) { for (float t = 0f; t < 1f; t += Time.deltaTime / d) { f(t); yield return null; } f(1f); }

        /// <summary>Met le jeu dans l'etat du debut d'une etape, quelle que soit la precedente.</summary>
        void Etat(Etape e)
        {
            Actuelle = e; bool dansLeNoir = e < Etape.Reveil, ferme = e < Etape.Ejection;
            J.Noir(dansLeNoir || (e >= Etape.Capsule && J.EnTransition)); J.Paupieres(e == Etape.Reveil ? 0f : 1f, 0f);
            foreach (var r in interieur) if (r) r.forceRenderingOff = dansLeNoir;
            foreach (var r in exterieur) if (r) r.forceRenderingOff = ferme;
            Interactions.Instance.bloque = e < Etape.Capsule; bouton.ouvert = e == Etape.Capsule;
            if (e != Etape.Film) FermerFilm();
            if (e != Etape.Reveil) Etouffer(0f, 0f, 0f);
            sombre = e <= Etape.Ejection ? obscurite : 0f; rouge = e <= Etape.Ejection ? 1f : 0f; eblouit = 0f; Trait(0f);
            if (e != Etape.Ejection) blanc = e > Etape.Ejection ? 1f : 0f;
            if (dansLeNoir) ambiance.Imposer("Silence", .3f); else if (ferme) ambiance.Imposer("Capsule", 1.5f);
            if (e == Etape.Capsule) recit.CommencerCapsule();
            if (e == Etape.Ejection) capsule.Ejecter();
            if (e == Etape.Devoilement) { capsule.Ouvrir(); PoserVerrous(1f); if (!poussiere.isPlaying) poussiere.Play(); }
        }

        // ---------------------------------------------------------------- 1. Film

        void PreparerFilm()
        {
            if (!image) { image = new RenderTexture((int)film.clip.width, (int)film.clip.height, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { name = "Film" }; image.Create(); film.targetTexture = image; }
            film.Prepare();
        }

        void FermerFilm() { ecranFilm.enabled = false; if (T) T.Inviter(""); if (film.isPlaying || film.isPrepared) film.Stop(); }

        IEnumerator Film()
        {
            PreparerFilm(); for (float t = 0f; !film.isPrepared && t < 5f; t += Time.unscaledDeltaTime) yield return null;
            if (!film.isPrepared) { Debug.LogError("Film illisible : l'introduction continue sans lui."); yield break; }
            // Ecran fixe dans la salle, a hauteur des yeux : il ne suit pas la tete.
            ecranFilm.transform.SetPositionAndRotation(J.tete.position + J.Origine.forward * distanceEcran, J.Origine.rotation);
            bloc.Clear(); bloc.SetTexture(IdImage, image); ecranFilm.SetPropertyBlock(bloc);
            film.time = 0; film.Play(); int k = 0; double avant = -1; float fige = 0f, depuis = 0f, invite = 4f, tenu = 0f; bool relache = false;
            var dites = new (double t, string id)[] { (1.6, "I-01"), (7, "I-02"), (13.2, "I-03"), (23.6, "I-04"), (33.4, "I-05") };
            while (film.time < finFilm && fige < 3f)
            {
                if (Time.timeScale == 0f) { film.Pause(); while (Time.timeScale == 0f) yield return null; film.Play(); fige = 0f; yield return null; continue; }      // menu ouvert
                // Passer la video demande un vrai geste : maintenir deux secondes. Une pression breve, ou celle qui a lance la partie, ne fait que rappeler comment.
                float dt = Mathf.Min(Time.unscaledDeltaTime, .05f); depuis += dt; bool presse = Maintien(); if (!presse) relache = true;
                tenu = presse && relache && depuis > SansPasser ? tenu + dt : 0f; if (tenu >= TenirPasser) break;
                if (tenu > 0f) invite = 2.5f; else if (depuis > SansPasser) invite -= dt;
                T.Inviter(depuis > SansPasser && invite > 0f ? Passer : "", tenu / TenirPasser);
                fige = film.time == avant ? fige + Time.unscaledDeltaTime : 0f; avant = film.time;
                if (film.frame > 0) ecranFilm.enabled = true;
                while (k < dites.Length && film.time >= dites[k].t) { if (film.time < dites[k].t + 1.5) T.Dire(dites[k].id); k++; }
                yield return null;
            }
            FermerFilm();
        }

        // ---------------------------------------------------------------- 2. Impact, dans le noir

        IEnumerator Impact()
        {
            Sons.Instance.Jouer(impact, J.tete.position + J.Origine.forward * .3f, 1f, 30f);      // une demi-seconde de silence est dans le son
            yield return Attendre(.5f); Vibrer(1f, .5f);
            yield return Attendre(.7f); Vibrer(.35f, .3f);
            yield return Attendre(6.8f);
        }

        static void Vibrer(float f, float d) { foreach (var t in new[] { J.mainGauche, J.mainDroite }) if (t.TryGetComponent<Main>(out var m)) m.Vibrer(f, d); }

        // ---------------------------------------------------------------- 3. Reveil

        /// <summary>Son etouffe de 0 (clair) a 1, sifflement d'oreille et battement de coeur.</summary>
        void Etouffer(float f, float oreille, float bat)
        {
            if (f > 0f && !etouffe) etouffe = J.tete.gameObject.AddComponent<AudioLowPassFilter>();
            if (etouffe) { etouffe.enabled = f > .001f; etouffe.cutoffFrequency = Mathf.Lerp(22000f, 450f, Mathf.Pow(f, .35f)); }
            Niveau(sifflet, oreille * .16f); Niveau(battement, bat * .6f);
        }
        static void Niveau(AudioSource s, float v) { s.volume = v; if (v > .001f && !s.isPlaying) s.Play(); else if (v <= .001f && s.isPlaying) s.Stop(); }

        IEnumerator Reveil()
        {
            recit.Alarmes(.35f); Etouffer(1f, 0f, 0f); J.Noir(true); if (Bandeau.Instance) yield return Bandeau.Instance.Annoncer(gameObject.scene.name, 0); J.Noir(false);      // les paupieres sont encore fermees
            void Soupir() => Sons.Instance.Jouer(souffle, J.tete.position + J.tete.forward * .15f, .55f, 6f);
            yield return Varier(2.5f, t => Etouffer(1f, t, t));
            yield return Paupiere(0f, .15f, .5f); yield return Attendre(1f); yield return Paupiere(.15f, 0f, .35f); Soupir();
            yield return Varier(3f, t => Etouffer(1f - .35f * t, 1f - .2f * t, 1f)); recit.Alarmes(.7f);
            yield return Paupiere(0f, .4f, .7f); yield return Attendre(2f); yield return Paupiere(.4f, 0f, .4f);
            yield return Varier(2.5f, t => Etouffer(.65f - .2f * t, .8f, 1f)); Soupir(); recit.Alarmes(1f);
            foreach (var id in new[] { "I-06", "I-07", "I-08", "I-09" }) T.Dire(id, 2f);      // dites dans l'ordre, l'une apres l'autre
            yield return Varier(5f, t =>
            {
                float o = Mathf.SmoothStep(0f, 1f, t / .3f); J.Paupieres(Mathf.Lerp(0f, 1f, o), .9f * (1f - Mathf.SmoothStep(0f, 1f, (t - .3f) / .7f)));
                Etouffer(.45f * (1f - t), .8f * (1f - t), 1f - t);
            });
            // Libre d'explorer. Le bouton n'attend plus que l'appel : cette phrase fonde l'histoire, elle ne doit pas etre manquee.
            Interactions.Instance.bloque = false;
            yield return null; for (float t = 0f; (T.Parle || T.EnAttente("I-09")) && t < 25f; t += Time.deltaTime) yield return null;
        }

        IEnumerator Paupiere(float de, float a, float d) => Varier(d, t => J.Paupieres(Mathf.Lerp(de, a, Mathf.SmoothStep(0f, 1f, t)), .8f));

        // ---------------------------------------------------------------- 4. Capsule, temps libre

        IEnumerator TempsLibre()
        {
            // Aide par paliers ; jamais d'ejection automatique.
            float t = 0f; int palier = 0; versBouton = 0f;
            while (!capsule.Ouverte)
            {
                t += Time.deltaTime;
                if (palier == 0 && t > 25f) { palier++; capsule.insistance = 2.2f; recit.ReprendreAlarme(); }
                if (palier == 1 && t > 45f) { palier++; T.Dire("C-07"); }
                if (t > 75f) versBouton = Mathf.MoveTowards(versBouton, 1f, Time.deltaTime / 4f);
                yield return null;
            }
        }

        // ---------------------------------------------------------------- 5. Ejection

        IEnumerator Ejection()
        {
            float t0 = Time.time; IEnumerator A(float s) { while (Time.time - t0 < s) yield return null; }
            foreach (var r in exterieur) if (r) r.forceRenderingOff = false;      // pret bien avant que la porte s'ouvre
            yield return A(1f); blanc = 1f; Sons.Instance.Jouer(relais, panneau.transform.position, .9f, 20f); T.Dire("E-01");
            for (int k = 0; k < verrous.Length; k++)
            {
                yield return A(2f + k * .85f); var v = verrous[k]; Sons.Instance.Jouer(verrou, v.position, 1f, 25f); Vibrer(.25f, .06f);
                etincelles.transform.position = v.position + versInterieur * .06f; etincelles.Emit(9);
                int i = k; StartCoroutine(Varier(.16f, x => PoserVerrou(i, x)));
            }
            yield return A(5f); Sons.Instance.Jouer(sifflement, capsule.porte.position, .8f, 20f); poussiere.Play();
            yield return Varier(1.8f, x => Trait(x)); yield return A(7.5f);      // une seconde ou plus rien ne bouge
            yield return A(capsule.attente + .05f);
            yield return Varier(1.45f, x => { sombre = obscurite * (1f - x); rouge = 1f - x; Trait(1f - Mathf.Clamp01(x * 3f)); eblouit = 1.1f * Mathf.SmoothStep(0f, 1f, x); });
            while (!capsule.Libre) yield return null;
            Sons.Instance.Jouer(echo, J.tete.position + J.Origine.forward * 6f, .8f, 60f);
            yield return Varier(2f, x => eblouit = 1.1f * (1f - x) * (1f - x));
        }

        void PoserVerrou(int k, float x) { verrous[k].SetLocalPositionAndRotation(posVerrous[k] + sensVerrou * (.05f * x), rotVerrous[k] * Quaternion.Euler(0f, 0f, 38f * x)); }
        void PoserVerrous(float x) { for (int k = 0; k < verrous.Length; k++) PoserVerrou(k, x); }
        void Trait(float v) { trait.enabled = v > .001f; bloc.Clear(); bloc.SetFloat(IdIntensite, v); trait.SetPropertyBlock(bloc); }

        IEnumerator Devoilement() { yield break; }      // la suite appartient au recit de la scene

        // ---------------------------------------------------------------- A chaque image

        void Update()
        {
            Operateur(); if (!J || !SceneEva.Active) return;
            veille = Mathf.MoveTowards(veille, capsule.Libre ? .12f : 1f, Time.deltaTime / 2f);      // le panneau s'eteint une fois la porte au sol
            Neon(); float respire = .72f + .28f * Mathf.Sin(Time.time * 1.6f);      // un cycle en 4 s : le panneau respire, il ne clignote pas
            var p = Vector3.Lerp(rougePorte, rougeBouton, Mathf.SmoothStep(0f, 1f, versBouton)); bool vu = Actuelle >= Etape.Reveil && J.ZoneActive == 0;
            Shader.SetGlobalVector(IdRouge, vu ? new Vector4(p.x, p.y, p.z, forceRouge * rouge * respire * (1f - .75f * blanc)) : Vector4.zero);
            Shader.SetGlobalVector(IdReglage, vu ? new Vector4(sombre * (1f + .08f * (1f - eclatNeon)), eblouit) : Vector4.zero);
            bloc.Clear(); bloc.SetColor(IdCouleur, Color.Lerp(panneauRouge * respire, panneauBlanc, blanc) * veille); panneau.SetPropertyBlock(bloc);
            bloc.Clear(); bloc.SetColor(IdEmission, emissionNeon * (sombre > .01f ? .12f + .5f * eclatNeon : .8f)); neons.SetPropertyBlock(bloc, materiauNeon);
            J.Dehors(vu && !capsule.Libre && J.Pret ? HorsCapsule(J.PositionSalle) : 0f);
        }

        /// <summary>Neon fatigue : irregulier, jamais plus de deux changements par seconde.</summary>
        void Neon()
        {
            attenteNeon -= Time.deltaTime;
            if (attenteNeon <= 0f) { butNeon = butNeon > .5f ? UnityEngine.Random.Range(.05f, .3f) : 1f; attenteNeon = butNeon > .5f ? UnityEngine.Random.Range(.6f, 3.5f) : UnityEngine.Random.Range(.5f, .8f); }
            eclatNeon = Mathf.MoveTowards(eclatNeon, butNeon, Time.deltaTime * 5f);
        }

        /// <summary>Se pencher dans les parois est permis. L'image ne devient noire que si la tete est vraiment sortie de la capsule fermee.</summary>
        public float HorsCapsule(Vector3 p)
        {
            float x = (p.x - capsule.centre.x) / 2.3f, z = p.z - capsule.centre.y; z /= z > 0f ? 2.05f : 2.5f; return Mathf.InverseLerp(1f, 1.15f, Mathf.Sqrt(x * x + z * z));
        }

        void Operateur()
        {
            var c = Keyboard.current; if (c == null) return;
            if (c.f5Key.wasPressedThisFrame) Lancer(); if (c.f6Key.wasPressedThisFrame) Suivante(); if (c.f7Key.wasPressedThisFrame) AllerCapsule();
        }
    }
}
