using System.Collections;
using UnityEngine;

namespace Eva
{
    /// <summary>Scene 3 : le silence, les silhouettes, et le dernier instant revecu dans la salle de controle. Gravite lunaire pour les objets.</summary>
    public class RecitLune : Recit
    {
        [Header("Esplanade")]
        public Interactif astromobile; public Renderer[] phares; public AudioClip sonMoteur; [Tooltip("Tournent a vide quand le moteur repart. Axes dans le monde.")] public Transform[] roues; public Vector3[] axes;
        public Interactif pupitre; public Renderer ecranPupitre;
        [Tooltip("Dits en lachant un outil.")] public Interactif[] outils;

        [Header("Salle : le dernier instant")]
        public Interactif console;
        [Tooltip("Gauche, centre, droite.")] public Renderer[] ecrans;
        public AudioClip instant; [Tooltip("Alarme des ecrans, de plus en plus pressee, coupee quand le dernier s'eteint.")] public AudioClip bips; [Tooltip("Sifflement dans les oreilles, coeur et souffle, derriere le blanc.")] public AudioClip acouphene;
        [Tooltip("Musique du dernier instant, calee sur lui : elle rompt a 16 s.")] public AudioClip musiqueInstant; [Tooltip("La planete cede.")] public AudioClip rupture; [Tooltip("La salle vibre, de plus en plus.")] public AudioClip tremblement; [Tooltip("Poussiere qui tombe du plafond.")] public ParticleSystem poussiere;

        [Header("Salle : cristaux")]
        public Interactif[] cristaux; [Tooltip("Bulle du logement : visible tant qu'il est vide, ou un cristal en main.")] public Interactif logement; public AudioClip[] souvenirs; public Transform socle; public Renderer lueurSocle; public AudioClip sonPose;

        [Header("Salle : planetaire")]
        public Interactif planetaire; public Animations animations; public Transform monde; public AudioClip sonEteinte, alerte;
        [Tooltip("Autour du monde qui meurt : un cercle qui l'encadre, une onde, et un trait jusqu'au sol. Places sur lui, ils le suivent.")] public Renderer cadre, ondeMonde, trait; public Transform mondeCentre;

        public AudioClip quatrieme;
        float[] vitesses; int rangMonde = -1; Interactif pose; float lueurPose; Vector4 reglage; bool revit;

        void Start()
        {
            foreach (var p in phares) Lueur(p, 0f); foreach (var e in ecrans) Teinter(e, Color.clear); Teinter(ecranPupitre, Color.clear); Lueur(lueurSocle, .25f); foreach (var c in new[] { cadre, ondeMonde, trait }) Lueur(c, 0f);
            vitesses = System.Array.ConvertAll(animations.rotations, r => r.degresParSeconde); rangMonde = System.Array.FindIndex(animations.rotations, r => r.objet == monde);
            ambiance.Imposer("Silence", .1f);
            astromobile.Utilise += _ => Relancer(nameof(Phares)); pupitre.Utilise += _ => Relancer(nameof(Tablette)); planetaire.Utilise += _ => { if (!revit) Relancer(nameof(Orbites)); };
            console.Utilise += _ => StartCoroutine(Instant());
            foreach (var o in outils) o.Lache += i => { if (i.Centre.y > .5f) Dire("L-08", 1f); };
            for (int k = 0; k < cristaux.Length; k++) { int q = k; cristaux[k].Lache += i => { if (Vector3.Distance(i.Centre, socle.position) < .24f) StartCoroutine(Poser(q)); }; cristaux[k].Saisi += i => { if (pose == i) { pose = null; lueurPose = .25f; } }; }
        }
        void Relancer(string nom) { StopCoroutine(nom); StartCoroutine(nom); }

        protected override void OnEnable() { base.OnEnable(); Physics.gravity = new Vector3(0f, -1.62f, 0f); }
        protected override void OnDisable() { base.OnDisable(); Physics.gravity = new Vector3(0f, -9.81f, 0f); Shader.SetGlobalVector(IdReglage, Vector4.zero); Planete(0f, 0f, 0f); if (J) J.Eblouir(0f); }

        protected override void Vivre(int zone, float avant, float t)
        {
            if (zone == 0)
            {
                // La musique de la cite s'est arretee net : trois secondes et demie sans rien, puis le monde casse.
                if (Passe(3.5f, avant, t)) { ambiance.Imposer("", 6f); Dire("L-01"); } if (Passe(13f, avant, t)) { Dire("G-01"); Dire("G-02", .1f); } return;
            }
            if (ambiance.impose == "Silence") ambiance.Imposer("");
            if (Passe(4f, avant, t)) { Dire("G-03"); Dire("G-04", .1f); } 
            // Sans toucher a rien, le dernier instant finit par se rejouer seul : c'est le coeur de la scene.
            if (Passe(75f, avant, t) && !console.DejaUtilise) console.Utiliser();
            logement.ouvert = !revit && !pose || System.Array.Exists(cristaux, c => c.Tenu); float but = socleMort ? 0f : pose ? 1f + .25f * Mathf.Sin(Time.time * 2f) : .25f + .12f * Mathf.Sin(Time.time * 1.6f); lueurPose = Mathf.MoveTowards(lueurPose, but, Time.deltaTime); Lueur(lueurSocle, lueurPose);
        }

        protected override void Quitter(string scene) { if (!scene.StartsWith("S4")) return; if (Sons.Instance) Sons.Instance.JouerTexte(quatrieme, 1.2f); Dire("L-02", .6f); }

        /// <summary>
        /// Le moteur repart : les feux montent, les roues prennent leur elan et patinent dans la poussiere, puis il a deux rates et s'arrete.
        /// La meme courbe regle la vitesse des roues, les feux et le son (Moteur_Meurt, dans jeu_sons.py).
        /// </summary>
        static readonly AnimationCurve regime = new AnimationCurve(new Keyframe(0f, 0f), new Keyframe(.8f, 0f), new Keyframe(2.4f, 1f), new Keyframe(4.2f, 1f), new Keyframe(4.5f, .5f), new Keyframe(4.9f, .8f), new Keyframe(5.3f, .35f), new Keyframe(5.7f, .5f), new Keyframe(7.2f, 0f));
        const float ToursMoteur = 260f;      // degres par seconde, a plein regime
        float angleRoues;
        static RecitLune() { for (int k = 0; k < regime.length; k++) { var c = regime[k]; if (k > 0) c.inTangent = (c.value - regime[k - 1].value) / (c.time - regime[k - 1].time); if (k + 1 < regime.length) c.outTangent = (regime[k + 1].value - c.value) / (regime[k + 1].time - c.time); regime.MoveKey(k, c); } }
        IEnumerator Phares()
        {
            Son(sonMoteur, astromobile.Centre, .9f, 18f);
            for (float t = 0f; t < 7.2f; t += Time.deltaTime)
            {
                float v = Mathf.Max(0f, regime.Evaluate(t)), feu = t < 2.4f ? Mathf.Clamp01(t / .5f) * .7f + .3f * v : v; angleRoues = Mathf.Repeat(angleRoues + v * ToursMoteur * Time.deltaTime, 360f); foreach (var p in phares) Lueur(p, feu);
                for (int k = 0; k < roues.Length; k++) roues[k].rotation = Quaternion.AngleAxis(angleRoues, axes[k]); yield return null;
            }
            foreach (var p in phares) Lueur(p, 0f);
        }

        IEnumerator Tablette() { yield return Duree(.5f, k => Teinter(ecranPupitre, new Color(1.5f, 1.5f, 1.5f, k))); yield return new WaitForSeconds(7f); yield return Duree(1.5f, k => Teinter(ecranPupitre, new Color(1.5f, 1.5f, 1.5f, 1f - k))); }

        // ---------------------------------------------------------------- Le dernier instant

        static readonly int IdPlanete = Shader.PropertyToID("_PlaneteInstant");
        const float Cassure = 13.5f, Montee = 14.5f, Plein = 16f; static readonly float[] Morts = { 8.2f, 9.6f, 11f };      // memes temps que Dernier_Instant et Bips_Instant, dans jeu_sons.py
        static float Doux(float x) => Mathf.SmoothStep(0f, 1f, x);
        static void Planete(float fermee, float fissures, float intacte, float choc = 0f) => Shader.SetGlobalVector(IdPlanete, new Vector4(fermee, fissures, intacte, choc));
        /// <summary>Ecartement des morceaux une fois le dernier instant revecu : la planete reste ainsi, la plus brisee, jusqu'a ce qu'on le relance ou que l'on quitte la lune.</summary>
        public const float Brisee = -1.15f; bool cassee; float Repos => cassee ? Brisee : 0f;
        AudioSource voixInstant, voixBips, voixSalle; bool socleMort; float prochaineVibration;
        void Trembler(float force) { if (force <= 0f || Time.time < prochaineVibration) return; prochaineVibration = Time.time + .14f; foreach (var h in new[] { J.mainGauche, J.mainDroite }) if (h.TryGetComponent<Main>(out var m)) m.Vibrer(force, .09f); }

        /// <summary>
        /// Le dernier instant. La planete redevient entiere ; les ecrans s'affolent et meurent un a un, le son s'etouffe ; la planete se fissure de violet ;
        /// une seconde de silence ; un blanc doux monte en 1,5 s ; acouphene et souffle ; l'image revient, planete brisee, salle presque noire, une seule voix.
        /// Ni flash ni clignotement rapide.
        /// </summary>
        IEnumerator Instant()
        {
            revit = true; console.ouvert = false; float depart = Repos; cassee = false; bool emis = false; ambiance.Imposer("Instant", 3f); if (Sons.Instance) Sons.Instance.JouerMorceau(musiqueInstant, 1f); voixSalle = Son(tremblement, console.Centre + Vector3.up * 2.5f, .9f, 40f); voixInstant = Son(instant, console.Centre + Vector3.up, .8f, 40f); voixBips = Son(bips, ecrans[1].bounds.center, .6f, 40f); Dire("L-04", 6.4f);
            for (float t = 0f; t < Plein; t += Time.deltaTime)
            {
                if (!Ici()) { Finir(); yield break; }
                for (int k = 0; k < ecrans.Length; k++) { if (t < Morts[k]) Ecran(k, Mathf.Clamp01((t - .3f - k * .4f) / .8f), 1.2f + .09f * t, Mathf.Clamp01((t - 3.5f) / 4f)); else Teinter(ecrans[k], Color.black); }
                socleMort = t > 12f; float f = Mathf.Clamp01((t - 5f) / (Cassure - 5f)); Planete(Mathf.Lerp(depart, 1f, Doux(t / 3.2f)) - .10f * f, Mathf.Pow(f, 1.5f), Doux((t - .4f) / 2.6f)); Trembler(t < Cassure ? .05f + .40f * f * f : .10f); if (!emis && t > 6f) { emis = true; poussiere.Play(); }
                Eclairage(.58f * Doux(t / 2.5f) + .35f * Doux((t - 7.5f) / 4f), 0f); J.Eblouir(.95f * Doux((t - Montee) / (Plein - Montee))); yield return null;
            }
            if (Sons.Instance) Sons.Instance.JouerTexte(acouphene, .8f); Son(rupture, Tete + Vector3.up * 3f, 1f, 60f); cassee = true; bool dit = false;
            for (float t = 0f; t < 15f; t += Time.deltaTime)
            {
                if (!Ici()) { Finir(); yield break; }
                float r = Mathf.Clamp01((t - .8f) / 14.2f); if (t < .8f) Planete(.9f, 1f, 1f); else Planete(Mathf.Lerp(.72f, Brisee, 1f - (1f - r) * (1f - r) * (1f - r)), (1f - r) * (1f - r), 0f, Mathf.Exp(-(t - .8f) / 3.5f)); Trembler(.9f * Mathf.Exp(-t / 1.1f) - .04f);      // derriere le blanc, elle a cede ; puis ses morceaux s'en vont, et ne reviennent plus
                J.Eblouir(.95f * (1f - Doux((t - 1.5f) / 4.5f))); if (!dit && t > 7f) { dit = true; Dire("L-06"); }
                float jour = Doux((t - 10f) / 5f); Eclairage(.93f * (1f - jour), 0f); foreach (var e in ecrans) Teinter(e, new Color(0f, 0f, 0f, 1f - jour)); socleMort = t < 10f; yield return null;
            }
            Finir();
        }
        static bool Ici() => J && J.ZoneActive == 1;
        void Eclairage(float moins, float plus) { reglage = new Vector4(moins, plus, 0f, 0f); Shader.SetGlobalVector(IdReglage, reglage); }
        void Finir() { Eclairage(0f, 0f); Planete(Repos, 0f, 0f); poussiere.Stop(); if (J) J.Eblouir(0f); socleMort = false; Taire(voixInstant, instant); Taire(voixBips, bips); Taire(voixSalle, tremblement); foreach (var e in ecrans) Teinter(e, Color.clear); System.Array.Clear(sauts, 0, 3); if (ambiance.impose == "Instant") ambiance.Imposer("", 5f); console.ouvert = true; revit = false; }

        static void Taire(AudioSource s, AudioClip c) { if (s && s.isPlaying && s.clip == c) s.Stop(); }

        // ---------------------------------------------------------------- Cristaux et planetaire

        /// <summary>Le cristal descend dans son logement et rejoue un souvenir de la cite.</summary>
        IEnumerator Poser(int k)
        {
            var c = cristaux[k]; if (pose && pose != c) pose.Replacer(); pose = c; if (c.TryGetComponent<Rigidbody>(out var r)) r.isKinematic = true;
            var p = c.transform.position; var q = c.transform.rotation; for (float t = 0f; t < 1f; t += Time.deltaTime / .35f) { if (c.Tenu) yield break; c.transform.SetPositionAndRotation(Vector3.Lerp(p, socle.position, t), Quaternion.Slerp(q, socle.rotation, t)); yield return null; }
            c.transform.SetPositionAndRotation(socle.position, socle.rotation); Son(sonPose, socle.position, .8f); c.Briller(9f); yield return new WaitForSeconds(.5f); if (pose != c) yield break; Son(souvenirs[k], socle.position + Vector3.up * .2f, 1f, 16f); Dire("L-09", 2.5f);
        }

        // ---------------------------------------------------------------- Ecrans affoles
        readonly float[] sauts = new float[3], eclats = { 1f, 1f, 1f }; readonly int[] vues = new int[3];
        static readonly int IdImage = Shader.PropertyToID("_Image_ST"); static readonly Vector2[] Cases = { new Vector2(.5f, .75f), new Vector2(.75f, .75f), new Vector2(.5f, .5f) };

        /// <summary>
        /// Un ecran, de calme (0) a affole (1) : l'image saute d'une courbe a l'autre, se decale, palit ou rougeoie, sans regularite.
        /// Jamais plus de trois changements par seconde : au-dela, un clignotement peut etre dangereux.
        /// </summary>
        void Ecran(int k, float opacite, float force, float panique)
        {
            if (panique <= 0f) { vues[k] = 0; eclats[k] = 1f; }
            else if (Time.time > sauts[k]) { sauts[k] = Time.time + Mathf.Lerp(Random.Range(1f, 1.9f), Random.Range(.36f, .85f), panique); vues[k] = Random.value < .25f ? 0 : Random.Range(1, 4); eclats[k] = Random.Range(Mathf.Lerp(.9f, .30f, panique), 1.35f); }
            var e = ecrans[k]; float v = force * eclats[k]; e.enabled = opacite > .002f; var ici = Cases[k]; var la = new Vector2(.5f + (vues[k] & 1) * .25f, .5f + (vues[k] >> 1) * .25f); var d = vues[k] == 0 ? Vector2.zero : la - ici; if (vues[k] != 0) d.x += .012f * (k - 1);
            bloc.Clear(); bloc.SetColor(IdCouleur, new Color(v * (1f + .5f * panique), v * (1f - .35f * panique), v * (1f - .45f * panique), opacite)); bloc.SetVector(IdImage, new Vector4(1f, 1f, d.x, d.y)); e.SetPropertyBlock(bloc);
        }

        /// <summary>
        /// La salle s'assombrit, un cercle encadre un monde et le suit jusque devant le joueur. Il s'arrete, s'eteint, et les ecrans s'affolent.
        /// Les autres continuent sans lui.
        /// </summary>
        IEnumerator Orbites()
        {
            var r = animations.rotations; var rendu = monde.GetComponent<Renderer>(); void V(int i, float f) => r[i].degresParSeconde = vitesses[i] * f;
            void Ombre(float k, float vif) { bloc.Clear(); var c = Color.white * (1f - .90f * k); c.a = 1f; bloc.SetColor(IdBase, c); bloc.SetColor(IdEmission, (rendu.sharedMaterial.HasProperty(IdEmission) ? rendu.sharedMaterial.GetColor(IdEmission) : Color.black) * ((1f - k) * (1f + 1.4f * vif))); if (k > 0f || vif > 0f) rendu.SetPropertyBlock(bloc); else rendu.SetPropertyBlock(null); }
            void Cadre(float v, float taille) { foreach (var c in new[] { cadre, ondeMonde, trait }) c.transform.position = mondeCentre.position; cadre.transform.rotation = Quaternion.LookRotation(mondeCentre.position - Tete); cadre.transform.localScale = Vector3.one * taille; Lueur(cadre, v); Lueur(trait, v * .55f); }
            void Sombre(float k) { if (!revit) Eclairage(.66f * k, 0f); }
            planetaire.ouvert = false;      // la bulle ne doit pas cacher le monde qui s'eteint
            bool Fini() { if (Ici() && !revit) return false; planetaire.ouvert = true; for (int i = 0; i < r.Length; i++) V(i, 1f); Ombre(0f, 0f); foreach (var c in new[] { cadre, ondeMonde, trait }) Lueur(c, 0f); if (!revit) { Eclairage(0f, 0f); foreach (var e in ecrans) Teinter(e, Color.clear); } return true; }

            // Il finit sa course du cote du joueur, la ou on le voit le mieux.
            var axe = r[rangMonde].axe.normalized; var centre = monde.position; var ici = Vector3.ProjectOnPlane(mondeCentre.position - centre, axe); var la = Vector3.ProjectOnPlane(Tete - centre, axe); float sens = vitesses[rangMonde] < 0f ? -1f : 1f, reste = Mathf.Repeat(Vector3.SignedAngle(ici, la, axe) * sens, 360f); if (reste < 150f) reste += 360f;
            const float Course = 5.2f; float fait = 0f; V(rangMonde, 0f); bool son = false;
            for (float t = 0f; t < Course; t += Time.deltaTime)
            {
                if (Fini()) yield break; float k = t / Course, e = Mathf.SmoothStep(0f, 1f, Mathf.Sqrt(k)) * reste; monde.Rotate(axe, (e - fait) * sens, Space.World); fait = e; for (int i = 0; i < r.Length; i++) if (i != rangMonde) V(i, 1f + 4f * Mathf.Sin(k * Mathf.PI));
                Sombre(Mathf.Clamp01(t / 1.5f)); Cadre(Mathf.Clamp01(t / .8f) * (.75f + .25f * Mathf.Sin(t * 5f)), Mathf.Lerp(1.9f, 1f, Mathf.SmoothStep(0f, 1f, t / 1.6f))); Ombre(0f, Mathf.Clamp01(t / 1.5f));
                if (!son && t > Course - .5f) { son = true; Son(sonEteinte, mondeCentre.position, 1f, 30f); Son(alerte, console.Centre + Vector3.up, .8f, 24f); } yield return null;
            }
            for (float t = 0f; t < 11.5f; t += Time.deltaTime)
            {
                if (Fini()) yield break; float k = Mathf.Clamp01(t / 1.8f), o = t / 2.2f; Ombre(k, 1f - k); Cadre(Mathf.Lerp(1f, .30f, k) * Mathf.Clamp01((11.5f - t) / 2f), 1f + .12f * k); Sombre(1f - .45f * Mathf.Clamp01((t - 5f) / 3f)); for (int i = 0; i < r.Length; i++) if (i != rangMonde) V(i, 1f);
                ondeMonde.transform.rotation = cadre.transform.rotation; ondeMonde.transform.localScale = Vector3.one * Mathf.Lerp(.6f, 3.4f, Mathf.Clamp01(o)); Lueur(ondeMonde, o < 1f ? (1f - o) * .9f : 0f);
                float p = Mathf.Clamp01(t / .5f) * Mathf.Clamp01((7f - t) / 1.5f); for (int q = 0; q < ecrans.Length; q++) Ecran(q, p, 1.5f, t < 5f ? 1f : .4f); yield return null;
            }
            for (float t = 0f; t < 3f; t += Time.deltaTime) { if (Fini()) yield break; V(rangMonde, t / 3f); Ombre(1f - t / 3f, 0f); Sombre(.55f * (1f - t / 3f)); yield return null; }
            V(rangMonde, 1f); Ombre(0f, 0f); foreach (var c in new[] { cadre, ondeMonde, trait }) Lueur(c, 0f); Sombre(0f); System.Array.Clear(sauts, 0, 3); planetaire.ouvert = true;
        }
    }
}
