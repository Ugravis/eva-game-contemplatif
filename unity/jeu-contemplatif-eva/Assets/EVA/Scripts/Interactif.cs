using System;
using System.Collections.Generic;
using UnityEngine;

namespace Eva
{
    /// <summary>Monter : seulement une bulle, la dalle du teleporteur fait le reste.</summary>
    public enum Geste { Toucher, Saisir, Tourner, Regarder, Monter }

    /// <summary>
    /// Une facon de tenir un objet, dans son repere. La paume se pose sur "point", tournee vers "normale" ; le pouce part vers "pouce".
    /// Les deux mains s'en deduisent : la gauche est le reflet de la droite.
    /// </summary>
    [Serializable] public class Poignee
    {
        public Vector3 point, normale = Vector3.left, pouce = Vector3.up;
        [Tooltip("Anse, manche ou bord : la main se ferme autour de point. normale donne alors le sens des doigts.")] public bool barre;
        [Tooltip("pouce donne en fait le sens des doigts : main sous l'objet.")] public bool parDoigts;
        [Tooltip("Objet rond : prise possible de tous les cotes, autour de son axe y.")] public bool autourY;
        [Tooltip("La main gauche prend le cote oppose (axe x) : photo, feuille.")] public bool miroir;
        [Tooltip("0 : les deux mains ; 1 : droite seulement ; 2 : gauche seulement.")] public int cote;
        [Range(0, 1), Tooltip("Flexion des doigts. 0 : ils se ferment jusqu'a toucher l'objet.")] public float serre;

        /// <summary>Pose de la main dans le repere de l'objet, tourne de "tour" degres autour de son axe.</summary>
        public Pose Main(bool gauche, float tour)
        {
            Vector3 p = point, n = normale, h = pouce; if (miroir && gauche) { p.x = -p.x; n.x = -n.x; h.x = -h.x; }
            var t = Quaternion.AngleAxis(tour, Vector3.up); p = t * p; n = (t * n).normalized; h = (t * h).normalized;
            if (barre) return new Pose(p, Quaternion.LookRotation(n, h));
            var x = gauche ? n : -n; if (parDoigts) h = Vector3.Cross(h, x);
            return new Pose(p + n * .015f, Quaternion.LookRotation(Vector3.Cross(x, h), h));
        }
    }

    /// <summary>
    /// Un objet que le joueur peut utiliser. Ce composant decrit l'objet et sa reponse (son, lumiere, replique) ;
    /// <see cref="Interactions"/> s'occupe des mains, du regard et du point d'interaction.
    /// </summary>
    public class Interactif : MonoBehaviour
    {
        public static readonly List<Interactif> Tous = new List<Interactif>();

        public Geste geste;
        [Tooltip("Volume a toucher ou a saisir, dans le repere de l'objet.")]
        public Vector3 taille = Vector3.one * .1f;
        [Tooltip("Place du point d'interaction, dans le repere de l'objet : a cote, jamais devant un detail important.")]
        public Vector3 decalagePoint;
        [Tooltip("Ce que dit la bulle : quoi faire, en quelques mots.")]
        public string action = "";
        [Tooltip("Ce que fait la gachette pendant qu'on le tient, a l'infinitif. Vide : rien.")]
        public string actionTenue = "";
        [Tooltip("Geste a faire objet en main, quand ce n'est pas la gachette : « Porter a l'oeil ». Vide : la gachette est proposee.")]
        public string consigneTenue = "";

        [Header("Reponse")]
        public AudioClip son;
        [Range(0, 1)] public float volume = .7f;
        [Tooltip("Replique dite a l'utilisation. Vide : aucune.")]
        public string replique = "";
        public float delaiReplique = .4f;
        [Tooltip("La replique peut etre redite quand l'objet est reutilise.")]
        public bool redire = true;

        [Header("Lumiere")]
        [Tooltip("Rendu qui s'eclaire. Vide si un autre composant lit Eclat.")]
        public Renderer rendu;
        public string propriete = "_EmissionColor";
        [ColorUsage(true, true)] public Color eteint = Color.black, allume = Color.white;
        public float dureeEclat = 1.5f;
        [Range(0, 1), Tooltip("Lumiere qui reste apres usage : la trace.")] public float trace = .15f;

        [Header("Regarder")]
        [Tooltip("Dans la zone, le regard porte toujours. Plus loin que 20 m : a indiquer.")] public float distanceRegard = 2f;
        [Tooltip("Demi-angle, en degres. Le regard ne sert que pour ce que la main ne peut pas atteindre.")]
        public float angleRegard = 12f;

        [Header("Saisir")]
        [Tooltip("Sur PC seulement, ou il n'y a pas de main.")]
        public Vector3 positionTenue;
        public Vector3 rotationTenue;
        public AudioClip sonChoc;
        [Tooltip("Sur PC, une deuxieme pression retourne l'objet avant de le lacher.")]
        public bool aVerso;

        [Tooltip("Facons de le tenir. La plus proche de la main est choisie. Vide : la paume se pose sur sa surface, sans le tourner.")]
        public Poignee[] poignees = new Poignee[0];
        [Tooltip("Forme reelle, convexe : distance, contact des doigts. Vide : la boite \"taille\".")] public Collider forme;
        [Tooltip("Son quand on le tapote sans le prendre (coupes).")] public AudioClip sonTape;

        [Header("Appuyer")]
        [Tooltip("Piece qui s'enfonce sous le doigt. L'objet est au centre de sa face, axe y vers l'exterieur. Vide : simple contact.")]
        public Transform capuchon;
        public float course = .012f;
        [Tooltip("Prevu pour toute la main, pas seulement pour l'index.")] public bool paume;
        [Tooltip("Temps pendant lequel la main doit rester posee, en secondes. 0 : reponse au contact.")] public float tenir;
        public AudioClip sonAppui;

        [Tooltip("Lache, il reste en l'air et derive doucement au lieu de tomber.")]
        public bool flotte;

        [Header("Tourner")]
        [Tooltip("Partie qui tourne. Vide : cet objet.")]
        public Transform pivot;
        public Vector3 axe = Vector3.up;
        [Tooltip("Angle a atteindre, en degres depuis la pose de depart.")]
        public float angleCible;
        public float tolerance = 4f;
        public Vector2 limites = new Vector2(-60f, 60f);

        public event Action<Interactif> Utilise, Saisi, Lache, Cale;
        /// <summary>Tous les objets a la fois, pour le panneau en direct : l'un vient de servir, ou d'etre lache.</summary>
        public static event Action<Interactif> Servi, Pose;

        /// <summary>Lumiere de la reponse, de 0 a 1.</summary>
        public float Eclat { get; private set; }
        public bool DejaUtilise { get; private set; }
        public bool Tenu { get; private set; }
        public bool EstCale { get; private set; }
        /// <summary>Faux quand l'objet est ferme par le recit.</summary>
        public bool Disponible => ouvert;
        [NonSerialized] public bool ouvert = true;
        [NonSerialized] public float visibilite, fermeture, regard;      // etat du point d'interaction, tenu par Interactions
        [NonSerialized] public bool dejaDedans; [NonSerialized] public float contact;
        /// <summary>Prise limitee a une partie de l'objet (poignees des miroirs), et place du point qui va avec.</summary>
        [NonSerialized] public Func<Vector3, float> distancePrise; [NonSerialized] public Func<Vector3> placePoint;
        /// <summary>Place de la main sur un objet fixe : la main visible s'y pose et le quitte seulement en lachant.</summary>
        [NonSerialized] public Func<Pose, bool, Pose> ancrage;
        /// <summary>Reste enfonce : le bouton a servi.</summary>
        [NonSerialized] public bool coince;
        public float Enfonce { get; private set; }
        public event Action<Interactif> Tape;
        /// <summary>Main qui le tient ; vide sur PC.</summary>
        public Main Tenant { get; private set; }
        /// <summary>Vrai tant que la gachette est pressee, objet en main. Actionne : a l'instant ou elle l'est.</summary>
        public bool Actif { get; private set; }
        public bool DejaActionne { get; private set; }
        public event Action<Interactif> Actionne;
        public void Actionner(bool oui) { bool avant = Actif; Actif = oui; if (!oui || avant) return; DejaActionne = true; Actionne?.Invoke(this); }
        /// <summary>Le joueur a trouve le geste : la bulle ne l'explique plus.</summary>
        public void Apprendre() => DejaActionne = true;
        float appui; Vector3 posCapuchon; bool appuye;
        /// <summary>Rotation confiee a un autre composant (miroirs) : debut de prise, puis suivi de la main, vrai quand l'objet se cale.</summary>
        [NonSerialized] public Action<Pose> debutBord; [NonSerialized] public Func<Pose, bool> suivreBord;

        public Vector3 PointMonde => placePoint != null ? placePoint() : transform.TransformPoint(decalagePoint);
        public Vector3 Centre => transform.position;
        public float Angle { get; private set; }

        /// <summary>Tombe dans le vide, il revient a sa place : livres et longues-vues, que l'on doit pouvoir relire.</summary>
        [NonSerialized] public bool revient;

        const float PresDeSaPlace = .02f, FondDuVide = -80f;
        static readonly RaycastHit[] heurts = new RaycastHit[8]; Vector3 passe;
        MaterialPropertyBlock bloc;
        Rigidbody corps;
        Vector3 posRepos, echelle; Quaternion rotRepos, rotPivot;
        float affiche = -1f, tempsEclat, angleMain;
        Vector3 prisePos; Quaternion priseRot = Quaternion.identity;

        void Awake()
        {
            bloc = new MaterialPropertyBlock();
            posRepos = transform.position; rotRepos = transform.rotation; echelle = transform.localScale;
            if (capuchon) posCapuchon = capuchon.position;
            if (!pivot) pivot = transform;
            rotPivot = pivot.rotation;
            if (geste == Geste.Saisir && TryGetComponent(out corps)) corps.isKinematic = true;
        }

        void OnEnable() { Tous.Add(this); affiche = -1f; Eclairer(); }
        void OnDisable()
        {
            Tous.Remove(this); visibilite = fermeture = regard = 0f; dejaDedans = false;
            if (geste == Geste.Saisir && Tenu) Reposer();      // parti par le teleporteur avec l'objet en main : lui ne change pas de lieu
        }

        void Update()
        {
            if (Tenu) tempsEclat = Mathf.Max(tempsEclat, .2f);
            tempsEclat = Mathf.Max(0f, tempsEclat - Time.deltaTime);
            float but = tempsEclat > 0f ? 1f : DejaUtilise ? trace : 0f;
            Eclat = Mathf.MoveTowards(Eclat, but, Time.deltaTime * (but > Eclat ? 14f : 1.2f));      // monte en moins de 0,1 s
            Eclairer();
            // Lache ou lance, un objet reste ou il tombe. Dans le vide, sa chute s'arrete une fois hors de vue.
            if (corps && !corps.isKinematic && transform.position.y < posRepos.y + FondDuVide) { if (revient) Reposer(); else corps.isKinematic = true; }
        }

        /// <summary>Eclaire l'objet sans le declencher.</summary>
        public void Briller(float duree) { tempsEclat = Mathf.Max(tempsEclat, duree); }

        void Eclairer()
        {
            if (!rendu || Mathf.Approximately(affiche, Eclat)) return;
            affiche = Eclat;
            bloc.SetColor(propriete, Color.Lerp(eteint, allume, Eclat)); rendu.SetPropertyBlock(bloc);
        }

        // ---------------------------------------------------------------- Reponse

        /// <summary>L'objet vient d'etre utilise : son et lumiere tout de suite, replique ensuite.</summary>
        public void Utiliser()
        {
            tempsEclat = dureeEclat;
            if (son && Sons.Instance) Sons.Instance.Jouer(son, Centre, volume);
            appui = .16f;      // sans main, sur PC : la piece s'enfonce seule
            bool dire = replique != "" && (!DejaUtilise || redire);
            DejaUtilise = true;
            if (dire && Textes.Instance) Textes.Instance.Dire(replique, delaiReplique);
            Utilise?.Invoke(this); Servi?.Invoke(this);
        }

        /// <summary>Distance d'un point au volume de l'objet, en metres.</summary>
        public float Distance(Vector3 p)
        {
            if (distancePrise != null) return distancePrise(p);
            if (forme) return Vector3.Distance(p, Physics.ClosestPoint(p, forme, transform.position, transform.rotation));
            var q = Quaternion.Inverse(transform.rotation) * (p - transform.position); var d = taille * .5f;
            return new Vector3(Mathf.Max(0f, Mathf.Abs(q.x) - d.x), Mathf.Max(0f, Mathf.Abs(q.y) - d.y), Mathf.Max(0f, Mathf.Abs(q.z) - d.z)).magnitude;
        }

        /// <summary>Ecart entre le regard et l'objet, en degres : vers son volume, son centre ou son point, au plus pres des trois.</summary>
        public float EcartRegard(Vector3 oeil, Vector3 avant)
        {
            var d = Centre - oeil; float l = d.magnitude, c = Vector3.Angle(avant, d); if (c > 90f) return c;
            float volume = Mathf.Atan2(Distance(oeil + avant * Mathf.Max(.1f, Vector3.Dot(avant, d))), l) * Mathf.Rad2Deg;
            return Mathf.Min(Mathf.Min(c, volume + c * .1f), Vector3.Angle(avant, PointMonde - oeil));      // le centre departage deux objets voisins
        }

        // ---------------------------------------------------------------- Appuyer

        /// <summary>Profondeur a laquelle un point (doigt ou paume) enfonce la piece, en metres.</summary>
        public float Pression(Vector3 p)
        {
            const float Doigt = .008f; var q = Quaternion.Inverse(transform.rotation) * (p - transform.position);
            return Mathf.Abs(q.x) > taille.x * .5f + Doigt || Mathf.Abs(q.z) > taille.z * .5f + Doigt || q.y < -.07f ? 0f : Mathf.Clamp(Doigt - q.y, 0f, course);
        }

        /// <summary>La piece suit le doigt et remonte seule. Rend vrai a l'instant ou elle declenche.</summary>
        public bool Enfoncer(float voulu)
        {
            if (appui > 0f) { appui -= Time.deltaTime; voulu = course; }
            if (coince) voulu = course;
            Enfonce = voulu > Enfonce ? Mathf.MoveTowards(Enfonce, voulu, Time.deltaTime * .6f) : Mathf.MoveTowards(Enfonce, voulu, Time.deltaTime * .12f);
            capuchon.position = posCapuchon - transform.up * Enfonce;
            if (appuye) { appuye = Enfonce > course * .35f; return false; }
            return appuye = Enfonce > course * .7f;
        }

        public void Tapoter(float force) { if (Sons.Instance) Sons.Instance.Jouer(sonTape, Centre, Mathf.Clamp(force, .25f, 1f), 30f); Briller(.5f); Tape?.Invoke(this); }

        // ---------------------------------------------------------------- Saisir

        /// <summary>
        /// L'objet vient se placer dans la main, tenu comme on le tiendrait en vrai : par l'anse, le manche ou le bord.
        /// Sans poignee definie, la paume se pose sur sa surface la plus proche. Les doigts se ferment ensuite autour de lui.
        /// </summary>
        public void Prendre(Main m)
        {
            var main = m.PoseTenue; var io = Quaternion.Inverse(transform.rotation); var relative = new Pose(io * (main.position - transform.position), io * main.rotation); Poignee choix = null;
            if (poignees.Length > 0)
            {
                float mieux = float.MaxValue; var pose = relative;
                foreach (var p in poignees) if (p.cote == 0 || p.cote == 2 == m.gauche) for (int k = 0; k < (p.autourY ? 24 : 1); k++)
                {
                    var q = p.Main(m.gauche, k * 15f); float c = Quaternion.Angle(q.rotation, relative.rotation) + 250f * Vector3.Distance(q.position, relative.position);
                    if (c < mieux) { mieux = c; pose = q; choix = p; }
                }
                relative = pose;
            }
            else
            {
                var n = relative.rotation * (m.gauche ? Vector3.right : Vector3.left); var centre = Vector3.zero;
                float e = forme ? Vector3.Dot(centre - io * (Physics.ClosestPoint(transform.position + transform.rotation * (centre - n * .5f), forme, transform.position, transform.rotation) - transform.position), n) : taille.x * .5f;
                relative.position = centre - n * (e - .015f);
            }
            var i = Quaternion.Inverse(relative.rotation); prisePos = -(i * relative.position); priseRot = i;
            m.Entourer(forme, main.position + main.rotation * prisePos, main.rotation * priseRot, choix != null ? choix.serre : 0f); Tenant = m; Saisir();
        }

        /// <summary>Prise sur PC, sans main : pose fixe devant les yeux.</summary>
        public void Prendre() { prisePos = positionTenue; priseRot = Quaternion.Euler(rotationTenue); Tenant = null; Saisir(); }

        void Saisir()
        {
            Tenu = true; Utiliser();
            if (corps) corps.isKinematic = true;
            Saisi?.Invoke(this);
        }

        /// <summary>Rapproche l'objet de sa pose dans la main ; k de 0 a 1.</summary>
        public void Suivre(Pose main, float k)
        {
            var p = main.position + main.rotation * prisePos; var r = main.rotation * priseRot;
            transform.SetPositionAndRotation(Vector3.Lerp(transform.position, p, k), Quaternion.Slerp(transform.rotation, r, k));
        }

        public void Lacher(Vector3 vitesse, Vector3 rotation)
        {
            Tenu = Actif = false; Tenant = null; Pose?.Invoke(this);
            Degager(); if (pose != null && pose()) { Lache?.Invoke(this); return; }
            if (corps && Vector3.Distance(transform.position, posRepos) > PresDeSaPlace)
            {
                passe = transform.position; corps.isKinematic = false; corps.collisionDetectionMode = CollisionDetectionMode.ContinuousDynamic; corps.useGravity = !flotte; if (flotte) vitesse *= .35f; corps.linearVelocity = Vector3.ClampMagnitude(vitesse, 6f); corps.angularVelocity = Vector3.ClampMagnitude(rotation, 12f);
            }
            Lache?.Invoke(this);
        }

        // ---------------------------------------------------------------- Ne rien traverser

        /// <summary>Premiere surface du decor entre deux points ; les autres objets a prendre ne comptent pas.</summary>
        static bool Decor(Vector3 a, Vector3 b, out RaycastHit h)
        {
            h = default; var d = b - a; float l = d.magnitude; if (l < 1e-4f) return false; int n = Physics.RaycastNonAlloc(a, d / l, heurts, l, ~0, QueryTriggerInteraction.Ignore); float mieux = float.MaxValue;
            for (int k = 0; k < n; k++) if (heurts[k].distance < mieux && !heurts[k].collider.TryGetComponent<Interactif>(out _)) { mieux = heurts[k].distance; h = heurts[k]; }
            return mieux < float.MaxValue;
        }
        float Rayon => Mathf.Min(taille.x, Mathf.Min(taille.y, taille.z)) * .5f;

        /// <summary>Lache dans un meuble, un mur ou le sol, ou a travers : il repart du bon cote, celui du joueur.</summary>
        void Degager()
        {
            var j = Joueur.Instance; if (!j) return; var p = transform.position;
            if (Decor(j.tete.position, p, out var h)) p = h.point + h.normal * (Rayon + .01f);
            if (Decor(p + Vector3.up * .25f, p - Vector3.up * Rayon, out h) && h.normal.y > .5f && !Decor(p, p + Vector3.up * .25f, out _)) p = new Vector3(p.x, h.point.y + Rayon + .01f, p.z);
            transform.position = p; Physics.SyncTransforms();
        }

        /// <summary>
        /// Le decor est fait de surfaces sans epaisseur : un objet rapide, ou pousse par un autre, pouvait passer au travers. Son centre ne franchit
        /// jamais une surface. Dans l'eau et le vide, il n'y a pas de surface : il continue de tomber.
        /// </summary>
        void FixedUpdate()
        {
            if (!corps || corps.isKinematic || Tenu) return; var p = corps.position;
            if (Decor(passe, p, out var h))
            {
                p = h.point + h.normal * (Rayon + .005f); corps.position = p; var v = corps.linearVelocity; float vers = Vector3.Dot(v, h.normal); if (vers < 0f) corps.linearVelocity = (v - h.normal * vers * 1.2f) * .7f;
            }
            passe = p;
        }

        void OnCollisionEnter(Collision c)
        {
            float f = c.relativeVelocity.magnitude;
            if (sonChoc && f > .4f && Sons.Instance) Sons.Instance.Jouer(sonChoc, transform.position, Mathf.Clamp01(f / 4f) * volume);
        }

        /// <summary>Lache, l'objet se pose lui-meme au lieu de tomber : rend vrai s'il s'en occupe (livre, longue-vue pres de son pied).</summary>
        [NonSerialized] public Func<bool> pose;
        /// <summary>Remet l'objet a sa place tout de suite (lanterne partie, vaisseau rentre).</summary>
        public void Replacer() => Reposer();
        public Vector3 Repos => posRepos; public Quaternion RotationRepos => rotRepos;

        void Reposer()
        {
            Tenu = Actif = false; Tenant = null;
            if (corps) corps.isKinematic = true;
            transform.localScale = echelle; transform.SetPositionAndRotation(posRepos, rotRepos);
        }

        // ---------------------------------------------------------------- Tourner

        float AngleDe(Vector3 main)
        {
            var a = pivot.parent ? pivot.parent.TransformDirection(axe) : axe; var d = Vector3.ProjectOnPlane(main - pivot.position, a);
            var zero = Vector3.ProjectOnPlane(Mathf.Abs(a.y) > .9f ? Vector3.forward : Vector3.up, a);
            return Vector3.SignedAngle(zero, d, a);
        }

        public void PrendreBord(Pose main) { Tenu = true; EstCale = false; if (debutBord != null) debutBord(main); else angleMain = AngleDe(main.position) - Angle; Utiliser(); Saisi?.Invoke(this); }

        /// <summary>Suit la main ; se cale tout seul pres de la bonne position. Rend vrai a l'instant ou il se cale.</summary>
        public bool Tourner(Pose main)
        {
            if (suivreBord != null) { bool c = suivreBord(main); if (c) Cale?.Invoke(this); return c; }
            float a = Mathf.Clamp(Mathf.DeltaAngle(0f, AngleDe(main.position) - angleMain), limites.x, limites.y);
            bool pres = Mathf.Abs(Mathf.DeltaAngle(a, angleCible)) < tolerance * (EstCale ? 1.6f : 1f), arrive = pres && !EstCale;
            EstCale = pres; Angle = pres ? angleCible : a;
            pivot.rotation = Quaternion.AngleAxis(Angle, pivot.parent ? pivot.parent.TransformDirection(axe) : axe) * rotPivot;
            if (arrive) Cale?.Invoke(this);
            return arrive;
        }

        public void LacherBord() { Tenu = false; Lache?.Invoke(this); }

        void OnDrawGizmosSelected()
        {
            Gizmos.color = Color.white; Gizmos.DrawWireSphere(PointMonde, .01f);
            Gizmos.matrix = Matrix4x4.TRS(transform.position, transform.rotation, Vector3.one); Gizmos.DrawWireCube(Vector3.zero, taille);
        }
    }
}
