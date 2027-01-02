using System;
using UnityEngine;

namespace Eva
{
    /// <summary>
    /// Les miroirs du temple : le joueur les prend par une poignee ou par le bord et envoie la lumiere ou il veut. Le rai de soleil est vraiment reflechi,
    /// de miroir en miroir, jusqu'au cristal ou jusqu'au mur qu'il rencontre. Au depart il nourrit le cristal, qui eclaire la nef ; devie, il devient
    /// une lampe a l'endroit vise. Rien n'est recalcule quand rien ne bouge.
    /// </summary>
    public class Miroirs : MonoBehaviour
    {
        [Serializable] public class Miroir
        {
            public Transform disque, fourche; public Interactif poignee;
            [Tooltip("Sens de la face polie dans le modele, puis au debut de la partie.")] public Vector3 origine, depart;
            [NonSerialized] public Vector3 libre, normale, debut, geste, levier; [NonSerialized] public Quaternion tour; [NonSerialized] public Pose prise; [NonSerialized] public int tenue; [NonSerialized] public bool cale;
        }
        [Tooltip("Le premier recoit le puits de lumiere.")] public Miroir[] miroirs;
        public Vector3 soleil = Vector3.down;
        public Transform cristal;
        [Tooltip("Un rendu par troncon : prisme d'un metre vers z.")] public Renderer[] troncons;
        public Renderer tache;
        public float rayonMiroir = .5f, rayonCristal = .32f;
        [Tooltip("Le reflet se cale seul sur une cible a moins de cet angle, en degres. Le miroir, lui, tourne de la moitie.")] public float aimant = 6f;
        [Tooltip("Degres d'inclinaison du miroir pour un metre de main levee.")] public float montee = 70f;
        [Tooltip("La main attrape la poignee d'aussi loin, en metres, en plus de la tolerance habituelle.")] public float largeur = .13f;
        [Header("Lumiere deviee")]
        [ColorUsage(false, true)] public Color couleurLampe = new Color(1f, .78f, .46f);
        public float forceLampe = 3.2f, angleLampe = 30f, reculLampe = 3.2f, attenuationLampe = .05f; public int zone = 1;

        /// <summary>Le rayon vient d'atteindre le cristal, ou de le quitter.</summary>
        public event Action<bool> Change;
        /// <summary>Poignees : une de chaque cote, juste au-dessus de l'axe de la fourche. Rayon, angle et demi-longueur, partages avec leur modele.</summary>
        public const float RayonPoignee = .60f, AnglePoignee = 27f, DemiPoignee = .062f;
        public bool Atteint { get; private set; }
        public int Rebonds { get; private set; }
        bool sale = true, lampe; Vector3 visee, sensLampe, posLampe; float niveau;
        static readonly int IdPos = Shader.PropertyToID("_LampePos"), IdDir = Shader.PropertyToID("_LampeDir"), IdCouleur = Shader.PropertyToID("_LampeCouleur");

        void Awake()
        {
            foreach (var m in miroirs)
            {
                m.libre = m.normale = m.depart.normalized; Poser(m); var x = m;
                m.poignee.debutBord = h => { x.prise = h; x.debut = x.normale; x.geste = Vector3.zero; x.tour = Quaternion.identity; x.tenue = Proche(x, h.position); x.levier = Poignee(x, x.tenue) - x.disque.position; };
                // Lache presque au bon endroit : la lumiere finit le chemin toute seule.
                m.poignee.Lache += _ => { if (!x.cale) Orienter(x, x.normale, aimant * 1.8f); };
                m.poignee.distancePrise = p => { int k = Proche(x, p); var c = Poignee(x, k); var t = Axe(x, k); return Mathf.Max(0f, Mathf.Min(Vector3.Distance(p, c + t * Mathf.Clamp(Vector3.Dot(p - c, t), -DemiPoignee, DemiPoignee)) - largeur, Vector3.Distance(p, AuBord(x, p)) - largeur * .5f)); };
                m.poignee.placePoint = () => { var c = Poignee(x, Proche(x, Joueur.Instance ? Joueur.Instance.tete.position : Vector3.zero)); return c + (c - x.disque.position).normalized * .075f; };
                m.poignee.suivreBord = h => Suivre(x, h);
                m.poignee.ancrage = (h, gauche) => Bord(x, h, gauche);
            }
            foreach (var m in miroirs) { Orienter(m, m.normale, 14f); m.libre = m.normale; }      // tous bien diriges au depart
        }
        void OnEnable() => sale = true;
        void OnDisable() { if (niveau > 0f) Shader.SetGlobalVector(IdPos, Vector4.zero); niveau = 0f; }
        void LateUpdate() { if (sale) { sale = false; Tracer(); } Eclairer(); }

        /// <summary>Le rayon devie eclaire le mur qu'il touche, comme une torche : memes reglages que la lampe de poche, aucune lumiere temps reel.</summary>
        void Eclairer()
        {
            var j = Joueur.Instance; float but = lampe && j && j.ZoneActive == zone ? 1f : 0f; if (niveau == 0f && but == 0f) return;
            bool neuf = niveau == 0f; niveau = Mathf.MoveTowards(niveau, but, Time.deltaTime / .35f); float k = neuf ? 1f : 1f - Mathf.Exp(-14f * Time.deltaTime);
            posLampe = Vector3.Lerp(posLampe, visee - sensLampe * reculLampe, k);
            Shader.SetGlobalVector(IdPos, new Vector4(posLampe.x, posLampe.y, posLampe.z, niveau * forceLampe)); Shader.SetGlobalVector(IdDir, new Vector4(sensLampe.x, sensLampe.y, sensLampe.z, Mathf.Cos(angleLampe * Mathf.Deg2Rad))); Shader.SetGlobalVector(IdCouleur, new Vector4(couleurLampe.r, couleurLampe.g, couleurLampe.b, attenuationLampe));
        }

        static Vector3 AuBord(Miroir m, Vector3 p) { var c = m.disque.position; var v = Vector3.ProjectOnPlane(p - c, m.normale); return v.sqrMagnitude < 1e-4f ? c + Cote(m, 0) * .5f : c + v.normalized * .5f; }

        static Quaternion Tour(Miroir m, Vector3 n) => Quaternion.LookRotation(n) * Quaternion.Inverse(Quaternion.LookRotation(m.origine));
        static Vector3 Plat(Vector3 v) => new Vector3(v.x, 0f, v.z).normalized;

        void Poser(Miroir m)
        {
            m.disque.rotation = Tour(m, m.normale); m.fourche.rotation = Quaternion.LookRotation(Plat(m.normale)) * Quaternion.Inverse(Quaternion.LookRotation(Plat(m.origine)));
            m.poignee.transform.SetPositionAndRotation(m.disque.position, Quaternion.LookRotation(m.normale)); sale = true;
        }

        static Vector3 Cote(Miroir m, int k) { float a = AnglePoignee * Mathf.Deg2Rad; return m.poignee.transform.rotation * new Vector3(Mathf.Cos(a) * (k == 0 ? 1f : -1f), Mathf.Sin(a), 0f); }
        /// <summary>Milieu d'une poignee, 0 ou 1.</summary>
        public static Vector3 Poignee(Miroir m, int k) => m.disque.position + Cote(m, k) * RayonPoignee;
        static Vector3 Axe(Miroir m, int k) => Vector3.Cross(m.normale, Cote(m, k));
        static int Proche(Miroir m, Vector3 p) => (p - Poignee(m, 0)).sqrMagnitude <= (p - Poignee(m, 1)).sqrMagnitude ? 0 : 1;

        /// <summary>La main visible se referme sur la poignee, dans le sens le plus proche du geste.</summary>
        static Pose Bord(Miroir m, Pose h, bool gauche)
        {
            var v = Cote(m, m.tenue); var a = Prise(1f); var b = Prise(-1f); return new Pose(Poignee(m, m.tenue), Quaternion.Angle(a, h.rotation) <= Quaternion.Angle(b, h.rotation) ? a : b);
            Quaternion Prise(float s) { var pouce = Vector3.Cross(m.normale, v) * s; return Quaternion.LookRotation(Vector3.Cross(gauche ? -v : v, pouce), pouce); }
        }

        /// <summary>
        /// Le miroir tourne comme un objet tenu : il suit le poignet, degre pour degre. Pousser ou tirer la poignee, sans tourner le poignet, le fait
        /// pivoter aussi ; monter ou baisser la main leve ou baisse la lumiere. Un vrai bras fait souvent les deux a la fois : le plus grand des deux compte,
        /// jamais leur somme. Le geste est lisse, et la lumiere se cale seule pres d'une cible. Rend vrai quand elle se cale.
        /// </summary>
        bool Suivre(Miroir m, Pose h)
        {
            float k = 1f - Mathf.Exp(-14f * Time.deltaTime); m.geste = Vector3.Lerp(m.geste, h.position - m.prise.position, k); m.tour = Quaternion.Slerp(m.tour, h.rotation * Quaternion.Inverse(m.prise.rotation), k);
            var n0 = m.debut; var n1 = m.tour * n0; float h0 = Hauteur(n0);
            float poignet = Vector3.SignedAngle(Plat(n0), Plat(n1), Vector3.up), leve = Hauteur(n1) - h0;
            var levier = m.levier; float pousse = Vector3.Cross(levier, m.geste).y / Mathf.Max(.09f, levier.sqrMagnitude) * Mathf.Rad2Deg, monte = m.geste.y * montee;
            var n = Diriger(Plat(n0), Mathf.Clamp(Plus(poignet, pousse), -75f, 75f), Mathf.Clamp(h0 + Plus(leve, monte), -35f, 60f));
            if (Recu(m, out var d))
            {
                // La face polie reste du cote de la lumiere, et le reflet ne part ni au plafond ni a la verticale.
                float face = -Vector3.Dot(n, d); if (face < .22f) n = (n - d * (.22f - face)).normalized;
                n = (Borner(Vector3.Reflect(d, n)) - d).normalized;
            }
            m.libre = n; bool avant = m.cale; Orienter(m, n, m.cale ? aimant * 1.35f : aimant); return m.cale && !avant;
        }
        static float Hauteur(Vector3 n) => Mathf.Asin(Mathf.Clamp(n.y, -1f, 1f)) * Mathf.Rad2Deg;
        static Vector3 Diriger(Vector3 plat, float lacet, float haut) { var p = Quaternion.AngleAxis(lacet, Vector3.up) * plat; float a = haut * Mathf.Deg2Rad; return p * Mathf.Cos(a) + Vector3.up * Mathf.Sin(a); }
        /// <summary>Le plus grand des deux s'ils vont du meme cote ; leur difference sinon.</summary>
        static float Plus(float a, float b) => a * b > 0f ? (Mathf.Abs(a) > Mathf.Abs(b) ? a : b) : a + b;
        static Vector3 Borner(Vector3 r) { const float Haut = .78f, Bas = -.62f; if (r.y <= Haut && r.y >= Bas) return r; float y = Mathf.Clamp(r.y, Bas, Haut); return Plat(r) * Mathf.Sqrt(1f - y * y) + Vector3.up * y; }

        /// <summary>Tourne un miroir ; il se cale seul quand son reflet passe tout pres d'une cible.</summary>
        public void Orienter(Miroir m, Vector3 n, float tolerance)
        {
            m.normale = n; m.cale = false;
            if (Recu(m, out var d))
            {
                var r = Vector3.Reflect(d, n); float mieux = tolerance;
                void Essayer(Vector3 cible) { var v = (cible - m.disque.position).normalized; float a = Vector3.Angle(r, v); if (a < mieux) { mieux = a; m.normale = (v - d).normalized; m.cale = true; } }
                foreach (var x in miroirs) if (x != m) Essayer(x.disque.position); Essayer(cristal.position);
            }
            Poser(m);
        }

        /// <summary>Direction du rayon qui arrive sur ce miroir, s'il en recoit un.</summary>
        bool Recu(Miroir m, out Vector3 d) { d = soleil; Miroir ici = miroirs[0]; for (int k = 0; k < troncons.Length; k++) { if (ici == m) return true; if (Vector3.Dot(d, ici.normale) > -.05f) return false; d = Vector3.Reflect(d, ici.normale); ici = Suivant(ici, d, out _); if (ici == null) return false; } return false; }

        Miroir Suivant(Miroir de, Vector3 d, out float t)
        {
            Miroir r = null; t = float.MaxValue; var p = de.disque.position;
            foreach (var x in miroirs)
            {
                if (x == de) continue; float c = Vector3.Dot(d, x.normale); if (Mathf.Abs(c) < .05f) continue;
                float u = Vector3.Dot(x.disque.position - p, x.normale) / c; if (u > .3f && u < t && (p + d * u - x.disque.position).magnitude < rayonMiroir) { t = u; r = x; }
            }
            return r;
        }

        void Tracer()
        {
            var d = soleil; var ici = miroirs[0]; int k = 0; bool atteint = false, trace = false; tache.enabled = false;
            while (k < troncons.Length && Vector3.Dot(d, ici.normale) < -.05f)
            {
                d = Vector3.Reflect(d, ici.normale); var p = ici.disque.position; var suivant = Suivant(ici, d, out float t);
                var v = cristal.position - p; float u = Vector3.Dot(v, d); bool vise = u > .3f && (v - d * u).magnitude < rayonCristal && u < t;
                float but = vise ? u : t; bool mur = Physics.Raycast(p + d * .75f, d, out var h, 60f, ~0, QueryTriggerInteraction.Ignore) && h.distance + .75f < but - (vise ? .9f : .3f);
                if (mur) { but = h.distance + .75f; suivant = null; vise = false; }
                var s = troncons[k++]; s.enabled = true; s.transform.SetPositionAndRotation(p, Quaternion.LookRotation(d)); s.transform.localScale = new Vector3(1f, 1f, Mathf.Min(but, 60f));
                if (vise) { atteint = true; break; }
                if (suivant == null) { if (mur) { tache.transform.SetPositionAndRotation(h.point + h.normal * .015f, Quaternion.LookRotation(-h.normal)); trace = true; visee = h.point; sensLampe = d; } break; }
                ici = suivant;
            }
            Rebonds = k; for (; k < troncons.Length; k++) troncons[k].enabled = false; tache.enabled = trace; lampe = trace && !atteint;
            if (atteint == Atteint) return; Atteint = atteint; Change?.Invoke(atteint);
        }
    }
}
