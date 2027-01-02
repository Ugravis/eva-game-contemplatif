using System.Collections.Generic;
using UnityEngine;

namespace Eva
{
    /// <summary>
    /// Mains, regard et points d'interaction du joueur. Un seul composant pour tous les objets <see cref="Interactif"/>.
    /// Sur PC, sans manette : regarder l'objet et appuyer sur Entree.
    /// </summary>
    public class Interactions : MonoBehaviour
    {
        public static Interactions Instance { get; private set; }

        [Tooltip("Un seul maillage et un seul materiau pour tous les points.")]
        public MeshFilter points;
        public Bulle bulle;
        public AudioClip sonSaisir, sonLacher, sonCran, sonCale;

        /// <summary>Vrai tant que l'introduction ne laisse pas encore le joueur agir.</summary>
        [System.NonSerialized] public bool bloque;

        const float Portee = .16f, ToleranceP = .11f, ToleranceB = .07f, Grace = .4f, DureeRegard = 1.5f, PorteeRegard = 20f, MargeRegard = 9f, PorteeMain = 3.2f, AnglePC = 25f;
        const int MaxPoints = 48;      // tous ceux d'une zone : jamais de choix a faire

        class Prise
        {
            public Main main; public Interactif objet, survol; public bool avant; public float grace; public float depuis;
            public Vector3 pos, vitesse, tours; public Quaternion rot; public float cran;
        }
        readonly Prise[] mains = { new Prise(), new Prise() };
        Interactif tenuPC; bool verso;
        Mesh maillage; MeshRenderer rendu;
        readonly Vector3[] sommets = new Vector3[MaxPoints * 4], uv = new Vector3[MaxPoints * 4]; readonly Color[] couleurs = new Color[MaxPoints * 4];

        void Awake()
        {
            if (Joueur.Instance && Joueur.Instance.gameObject != gameObject) return;      // joueur en double, detruit par Joueur
            Instance = this;
            var j = GetComponent<Joueur>();
            mains[0].main = j.mainGauche.GetComponent<Main>(); mains[1].main = j.mainDroite.GetComponent<Main>();
            maillage = new Mesh { name = "Points" }; maillage.MarkDynamic(); maillage.vertices = sommets;
            var t = new int[MaxPoints * 6];
            for (int i = 0; i < MaxPoints; i++) { int s = i * 4, k = i * 6; t[k] = s; t[k + 1] = s + 1; t[k + 2] = s + 2; t[k + 3] = s + 2; t[k + 4] = s + 1; t[k + 5] = s + 3; }
            maillage.triangles = t; maillage.bounds = new Bounds(Vector3.zero, Vector3.one * 10000f);
            points.sharedMesh = maillage; rendu = points.GetComponent<MeshRenderer>(); rendu.enabled = false; LongueVue.HorsLunette(points.transform);
        }

        void OnDestroy() { if (Instance == this) Instance = null; }

        void LateUpdate()      // apres le suivi des mains
        {
            var j = Joueur.Instance;
            if (Instance != this) return;
            if (Time.timeScale == 0f) { bulle.Cacher(); return; }      // menu ouvert : la main garde ce qu'elle tient
            if (!j || !j.Pret || bloque) { ToutLacher(); rendu.enabled = false; bulle.Cacher(); return; }
            foreach (var m in mains) Main_(m);
            Toucher(); Regarder(j.tete);
            if (j.interagir.WasPressedThisFrame()) Entree(j.tete);
            if (tenuPC) SuivrePC(j.tete);
            if (j.Obscurite > .9f || j.Blancheur > .6f) { rendu.enabled = false; bulle.Cacher(); return; }      // rien ne flotte sur le noir d'une fin, ni sur le blanc
            if (bloque) Regarde = null; Points(j.tete); bulle.Suivre(j.tete, Libre(mains[0]) ? mains[0].main : null, Libre(mains[1]) ? mains[1].main : null);
        }

        // ---------------------------------------------------------------- Mains

        void Main_(Prise p)
        {
            var m = p.main; if (!m) return;
            bool prise = m.Prise && m.isActiveAndEnabled; var pose = m.PoseTenue; float dt = Mathf.Max(Time.deltaTime, 1e-4f);
            p.vitesse = Vector3.Lerp(p.vitesse, (pose.position - p.pos) / dt, .35f);
            (pose.rotation * Quaternion.Inverse(p.rot)).ToAngleAxis(out float a, out var axe); if (a > 180f) a -= 360f;
            if (!float.IsInfinity(axe.x)) p.tours = Vector3.Lerp(p.tours, axe * (a * Mathf.Deg2Rad / dt), .35f);
            p.pos = pose.position; p.rot = pose.rotation;

            // Fermer la main un peu trop tot marche aussi : la prise reste possible un court instant.
            p.grace = !prise ? 0f : !p.avant ? Grace : p.grace - Time.deltaTime;
            var proche = p.objet || !m.Visible ? null : Prenable(pose.position, m.Bout);
            if (proche && proche != p.survol && !prise) m.Vibrer(.12f, .025f);      // on sent l'objet avant de fermer la main
            p.survol = proche;
            if (p.grace > 0f && proche)
            {
                p.objet = proche; p.grace = 0f;
                if (p.objet)
                {
                    foreach (var q in mains) if (q != p && q.objet == p.objet) q.objet = null;      // passe d'une main a l'autre
                    p.depuis = 0f; p.cran = p.objet.Angle; m.Vibrer(.35f, .06f); Son(sonSaisir, p.objet.Centre);
                    if (p.objet.geste == Geste.Saisir) p.objet.Prendre(m); else { m.Entourer(null, default, default, .74f); p.objet.PrendreBord(pose); }
                }
            }
            p.avant = prise;
            m.Tient = p.objet && prise;
            var o = p.objet; if (!o) return;
            if (!o.isActiveAndEnabled) { p.objet = null; return; }
            if (!prise)
            {
                p.objet = null; Son(sonLacher, o.Centre);
                if (o.geste == Geste.Saisir) o.Lacher(p.vitesse, p.tours); else o.LacherBord();
                return;
            }
            p.depuis += Time.deltaTime;
            if (o.geste == Geste.Saisir) { o.Suivre(pose, p.depuis > .16f ? 1f : 1f - Mathf.Exp(-28f * Time.deltaTime)); if (o.actionTenue != "") { bool deja = o.Actif; o.Actionner(m.Action && p.depuis > .35f); if (o.Actif && !deja) m.Vibrer(.3f, .04f); } return; }
            if (o.ancrage != null) m.Ancrer(o.ancrage(pose, m.gauche));
            if (o.Tourner(pose)) { m.Vibrer(.6f, .1f); Son(sonCale, o.Centre); p.cran = o.Angle; }
            else if (Mathf.Abs(o.Angle - p.cran) > 5f) { p.cran = o.Angle; m.Vibrer(.15f, .02f); Son(sonCran, o.Centre); }
        }

        /// <summary>L'objet que la main prendrait : le plus proche de la paume ou du bout des doigts.</summary>
        Interactif Prenable(Vector3 paume, Vector3 bout)
        {
            Interactif r = null; float mieux = 1f;
            foreach (var i in Interactif.Tous)
            {
                if ((i.geste != Geste.Saisir && i.geste != Geste.Tourner) || !i.Disponible || i == tenuPC) continue;
                float a = i.Distance(paume), b = i.Distance(bout); if (a > ToleranceP && b > ToleranceB) continue;
                float n = Mathf.Min(a / ToleranceP, b / ToleranceB) + .5f * Vector3.Distance(i.Centre, (paume + bout) * .5f); if (n < mieux) { mieux = n; r = i; }
            }
            return r;
        }

        void ToutLacher()
        {
            foreach (var p in mains)
            {
                p.avant = false; if (p.main) p.main.Tient = false; if (!p.objet) continue;
                if (p.objet.geste == Geste.Saisir) p.objet.Lacher(Vector3.zero, Vector3.zero); else p.objet.LacherBord(); p.objet = null;
            }
            if (tenuPC) LacherPC(Vector3.zero);
        }

        bool Libre(Prise p) => p.main && p.main.Visible && !p.objet;

        void Toucher()
        {
            for (int k = Interactif.Tous.Count - 1; k >= 0; k--)
            {
                var i = Interactif.Tous[k]; if (i.geste != Geste.Toucher && !i.sonTape) continue;
                Prise qui = null;
                if (i.capuchon)      // piece qui s'enfonce : doigt, ou main entiere
                {
                    float e = 0f;
                    foreach (var p in mains) if (Libre(p)) { float f = i.Pression(p.main.Bout); if (i.paume) f = Mathf.Max(f, i.Pression(p.main.Paume)); if (f > e) { e = f; qui = p; } }
                    if (!i.Enfoncer(e)) continue;
                    if (qui != null) qui.main.Vibrer(.55f, .04f); Son(i.sonAppui, i.Centre);
                    if (qui != null && i.Disponible) i.Utiliser(); continue;
                }
                if (i.geste == Geste.Saisir)      // tapote sans etre pris
                {
                    foreach (var p in mains) if (Libre(p) && i.Distance(p.main.Bout) < .015f) qui = p;
                    if (qui != null && !i.dejaDedans && !i.Tenu && qui.vitesse.magnitude > .12f) { qui.main.Vibrer(.3f, .05f); i.Tapoter(qui.vitesse.magnitude * .8f); }
                    i.dejaDedans = qui != null; continue;
                }
                if (i.tenir > 0f)      // main posee et tenue : la pierre fremit sous la paume, puis repond
                {
                    foreach (var p in mains) if (Libre(p) && i.Distance(p.main.Paume) < .035f) qui = p;
                    if (qui != null && !i.dejaDedans) { i.contact += Mathf.Min(Time.deltaTime, .05f); qui.main.Vibrer(.10f + .25f * i.contact / i.tenir, .04f); if (i.contact < i.tenir) continue; if (i.Disponible) i.Utiliser(); }
                    i.contact = 0f; i.dejaDedans = qui != null; continue;
                }
                foreach (var p in mains) if (Libre(p) && (i.Distance(p.main.Bout) < .02f || i.Distance(p.main.transform.position) < .04f)) qui = p;
                // Il faut retirer la main avant de pouvoir toucher de nouveau.
                if (qui != null && !i.dejaDedans && i.Disponible) { qui.main.Vibrer(.3f, .05f); i.Utiliser(); }
                i.dejaDedans = qui != null;
            }
        }

        // ---------------------------------------------------------------- Regard

        void Regarder(Transform tete)
        {
            // Le point se voit de toute la zone : le regard doit donc y repondre de partout, sur l'objet comme sur son point.
            var vise = Regarde = Vise(tete);
            foreach (var i in Interactif.Tous)
            {
                if (i.geste != Geste.Regarder) continue;
                if (i != vise) { i.regard = Mathf.Max(0f, i.regard - Time.deltaTime * 1.5f); if (i.regard < .3f) i.dejaDedans = false; continue; }
                if (i.dejaDedans) { i.regard = 1f; continue; }      // detourner le regard avant de recommencer
                i.regard += Time.deltaTime / DureeRegard;
                if (i.regard >= 1f) { i.regard = 1f; i.dejaDedans = true; i.Utiliser(); return; }
            }
        }

        /// <summary>
        /// L'objet que le regard charge, ou rien. Le regard ne compte pas quand le joueur s'occupe d'autre chose : objet en main, main qui approche
        /// d'un objet, decor devant, ou objet a prendre plus pres du centre de la vue (la maquette devant la bibliotheque).
        /// </summary>
        public Interactif Regarde { get; private set; }
        Interactif Vise(Transform tete)
        {
            foreach (var p in mains) if (p.objet || p.survol) return null; if (tenuPC || Livre.EnLecture) return null;
            Interactif vise = null; float mieux = 1f, ecart = 0f; var j = Joueur.Instance;
            foreach (var i in Interactif.Tous)
            {
                if (i.geste != Geste.Regarder || !i.Disponible || HorsDePortee(i, j)) continue;
                float e = i.EcartRegard(tete.position, tete.forward), a = e / i.angleRegard;
                if (a < mieux && Vector3.Distance(i.Centre, tete.position) < Mathf.Max(PorteeRegard, i.distanceRegard)) { mieux = a; ecart = e; vise = i; }
            }
            if (!vise || Bulle.Masque(vise, tete.position)) return null;
            float loin = Vector3.Distance(vise.Centre, tete.position);
            // Ce qui est vraiment au milieu de la vue est bien plus pres : c'est cela que le joueur regarde.
            if (Physics.Raycast(tete.position, tete.forward, out var h, loin * .7f, ~0, QueryTriggerInteraction.Collide) && !h.collider.GetComponentInParent<Main>()) return null;
            foreach (var i in Interactif.Tous)
            {
                if (i.geste == Geste.Regarder || i.geste == Geste.Monter || !i.Disponible || i.Tenu || i.coince) continue;
                float l = Vector3.Distance(i.Centre, tete.position); if (l > PorteeMain || l > loin * .8f) continue;
                float e = i.EcartRegard(tete.position, tete.forward); if (e < MargeRegard && e <= ecart + 1f) return null;
            }
            return vise;
        }

        // ---------------------------------------------------------------- PC, sans manette

        /// <summary>Utilise, prend, retourne ou lache l'objet regarde. Appele par la touche Entree, et par les essais.</summary>
        public void Entree(Transform tete)
        {
            if (tenuPC)
            {
                if (tenuPC.aVerso && !verso) { verso = true; return; }
                Son(sonLacher, tenuPC.Centre); LacherPC(tete.forward * 1.2f); return;
            }
            Interactif vise = null; float mieux = AnglePC;
            foreach (var i in Interactif.Tous)
            {
                if (i.geste == Geste.Regarder || i.geste == Geste.Monter || !i.Disponible || i.Tenu) continue;
                var d = i.Centre - tete.position; float a = Vector3.Angle(tete.forward, d);
                if (d.magnitude < 2f && a < mieux) { mieux = a; vise = i; }
            }
            if (!vise) { if (Textes.Instance) Textes.Instance.ToutAfficher(); return; }
            if (vise.geste == Geste.Toucher) { vise.Utiliser(); return; }
            tenuPC = vise; verso = false; Son(sonSaisir, vise.Centre);
            if (vise.geste == Geste.Saisir) { vise.Prendre(); return; }
            var bord = vise.Centre + tete.right * .4f; bordPC = Quaternion.Inverse(tete.rotation) * (bord - tete.position); vise.PrendreBord(new Pose(bord, Quaternion.identity));      // le regard tient le bord du miroir
        }
        Vector3 bordPC;
        void LacherPC(Vector3 v) { if (tenuPC.geste == Geste.Saisir) tenuPC.Lacher(v, Vector3.zero); else tenuPC.LacherBord(); tenuPC = null; }

        void SuivrePC(Transform tete)
        {
            if (!tenuPC.isActiveAndEnabled) { tenuPC = null; return; }
            if (tenuPC.geste == Geste.Tourner) { if (tenuPC.Tourner(new Pose(tete.position + tete.rotation * bordPC, Quaternion.identity))) Son(sonCale, tenuPC.Centre); return; }
            var r = tete.rotation * Quaternion.Euler(0f, verso ? 180f : 0f, 0f);
            if (tenuPC.actionTenue != "") tenuPC.Actionner(UnityEngine.InputSystem.Keyboard.current != null && UnityEngine.InputSystem.Keyboard.current.spaceKey.isPressed);
            tenuPC.Suivre(new Pose(tete.position + tete.forward * .34f - tete.up * .03f - r * tenuPC.positionTenue, r), 1f - Mathf.Exp(-14f * Time.deltaTime));
        }

        static void Son(AudioClip c, Vector3 p) { if (c && Sons.Instance) Sons.Instance.Jouer(c, p, .5f); }

        // ---------------------------------------------------------------- Points

        void Points(Transform tete)
        {
            // Tous les points de la zone, a toute distance ; le decor cache ceux qui sont derriere un mur.
            int n = 0; var o = tete.position; var j = Joueur.Instance;
            for (int k = 0; k < Interactif.Tous.Count; k++)
            {
                var i = Interactif.Tous[k]; float l = Vector3.Distance(o, i.PointMonde); bool regarde = i.geste == Geste.Regarder;
                float but = !i.Disponible || i.Tenu || i.coince || HorsDePortee(i, j) ? 0f : i.Eclat > .5f ? .3f : i.DejaUtilise ? .6f : 1f;      // plus pale pendant la reponse, puis une fois utilise
                i.visibilite = Mathf.MoveTowards(i.visibilite, but, Time.deltaTime * 3f);
                float portee = regarde ? i.regard : mains[0].survol == i || mains[1].survol == i || APortee(i, l) ? 1f : 0f;
                i.fermeture = Mathf.MoveTowards(i.fermeture, portee, Time.deltaTime * (regarde ? 20f : 5f));
                if (i.visibilite > .01f && n < MaxPoints) Poser(n++, i, tete, l);
            }
            rendu.enabled = n > 0; if (n == 0) return;
            for (int k = n * 4; k < sommets.Length; k++) sommets[k] = Vector3.zero;
            maillage.SetVertices(sommets); maillage.SetUVs(0, uv); maillage.SetColors(couleurs);
            points.transform.SetPositionAndRotation(Vector3.zero, Quaternion.identity);
        }

        /// <summary>Capsule fermee : l'exterieur n'existe pas encore pour le joueur.</summary>
        static bool HorsDePortee(Interactif i, Joueur j)
        {
            if (j.limiteRayon <= 0f) return false; var p = j.Origine.InverseTransformPoint(i.PointMonde); return (new Vector2(p.x, p.z) - j.limiteCentre).sqrMagnitude > 2.7f * 2.7f;
        }

        bool APortee(Interactif i, float distanceTete)
        {
            bool main = false;
            foreach (var p in mains) if (p.main && p.main.Visible) { main = true; if (i.Distance(p.main.Bout) < Portee) return true; }
            return !main && distanceTete < 1.4f;
        }

        void Poser(int n, Interactif i, Transform tete, float l)
        {
            var p = i.PointMonde; var avant = (p - tete.position).normalized; var droite = Vector3.Cross(Vector3.up, avant).normalized; var haut = Vector3.Cross(avant, droite);
            float t = .5f * Mathf.Max(.024f, l * .017f); p -= avant * Mathf.Min(.06f, l * .08f);      // un peu en avant : jamais a moitie dans la pierre
            for (int c = 0; c < 4; c++)
            {
                float x = (c & 1) * 2 - 1, y = (c >> 1) * 2 - 1;
                sommets[n * 4 + c] = p + (droite * x + haut * y) * t; uv[n * 4 + c] = new Vector3(x, y, i.fermeture); couleurs[n * 4 + c] = new Color(1, 1, 1, i.visibilite);
            }
        }
    }
}
