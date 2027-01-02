using UnityEngine;

namespace Eva
{
    /// <summary>
    /// La ville en miniature tourne avec la couronne de la table : on la prend n'importe ou par le bord, et elle continue un peu sur sa lancee.
    /// Une pierre montre ou cache les noms des grands lieux. La ville garde les lumieres precalculees de la piece dont elle a ete detachee.
    /// </summary>
    public class Plateau : MonoBehaviour
    {
        public Interactif bord; public float rayon = 1.33f, hauteur; public AudioClip cran;
        [Header("Lumieres precalculees, lues a la construction")] public Renderer ville; public int carte = -1; public Vector4 cadre = new Vector4(1, 1, 0, 0);
        [Header("Noms")] public Interactif pierre; public Transform[] noms;

        float angle, vitesse, prise, dernier, vus; bool montres; Quaternion repos;
        /// <summary>Angle de la table, en degres.</summary>
        public float Angle => angle;
        public bool NomsVisibles => vus > .99f;

        void Awake()
        {
            repos = transform.rotation; if (carte >= 0) { ville.lightmapIndex = carte; ville.lightmapScaleOffset = cadre; }
            bord.distancePrise = p => { var v = p - transform.position; float r = new Vector2(v.x, v.z).magnitude - rayon, y = v.y - hauteur; return Mathf.Max(0f, Mathf.Sqrt(r * r + y * y) - .02f); };
            bord.placePoint = () => { var t = Joueur.Instance ? Joueur.Instance.tete.position - transform.position : Vector3.back; t.y = 0f; return Au(Mathf.Atan2(t.x, t.z) * Mathf.Rad2Deg - 20f) + Vector3.up * .05f; };      // a cote du joueur : la pierre a la main reste libre
            bord.debutBord = h => { prise = Cap(h.position) - angle; vitesse = 0f; dernier = angle; };
            bord.suivreBord = h => { float a = angle + Mathf.DeltaAngle(angle, Cap(h.position) - prise); vitesse = Mathf.Lerp(vitesse, (a - angle) / Mathf.Max(Time.deltaTime, 1e-3f), .25f); Tourner(a); return false; };
            bord.ancrage = (h, gauche) => { var p = Au(Cap(h.position)); var v = transform.position - p; v.y = 0f; var d = Vector3.Cross(Vector3.up, v.normalized); return new Pose(p, Quaternion.LookRotation(v, gauche ? d : -d)); };
            pierre.Utilise += _ => montres = !montres; Noms();
        }
        void OnDisable() => vitesse = 0f;

        float Cap(Vector3 p) { p -= transform.position; return Mathf.Atan2(p.x, p.z) * Mathf.Rad2Deg; }
        Vector3 Au(float cap) { cap *= Mathf.Deg2Rad; return transform.position + new Vector3(Mathf.Sin(cap) * rayon, hauteur, Mathf.Cos(cap) * rayon); }

        void Tourner(float a)
        {
            angle = a; transform.rotation = Quaternion.AngleAxis(angle, Vector3.up) * repos;
            if (Mathf.Abs(angle - dernier) < 15f) return; dernier = angle; if (Sons.Instance) Sons.Instance.Jouer(cran, bord.PointMonde, .35f, 6f);
        }

        void Update()
        {
            if (!bord.Tenu && Mathf.Abs(vitesse) > .5f) { vitesse = Mathf.Clamp(vitesse, -160f, 160f) * Mathf.Exp(-1.6f * Time.deltaTime); Tourner(angle + vitesse * Time.deltaTime); }
            if (vus <= 0f && !montres) return; vus = Mathf.MoveTowards(vus, montres ? 1f : 0f, Time.deltaTime / 1.1f); Noms();
        }

        /// <summary>Les noms montent l'un apres l'autre et restent tournes vers le joueur.</summary>
        void Noms()
        {
            var t = Joueur.Instance ? Joueur.Instance.tete.position : transform.position + Vector3.back * 2f;
            for (int k = 0; k < noms.Length; k++)
            {
                float v = Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(vus * (1f + .12f * noms.Length) - .12f * k)); var n = noms[k]; n.gameObject.SetActive(v > .01f); if (v <= .01f) continue;
                n.localScale = new Vector3(v, v, v); var d = n.position - t; d.y = 0f; if (d.sqrMagnitude > 1e-4f) n.rotation = Quaternion.LookRotation(d);
            }
        }
    }
}
