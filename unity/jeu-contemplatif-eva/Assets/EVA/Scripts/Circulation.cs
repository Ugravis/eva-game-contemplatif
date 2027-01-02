using System;
using UnityEngine;

namespace Eva
{
    /// <summary>Vaisseaux de la cite, menes le long des trajets poses dans Blender. Les habitants lisent les memes trajets.</summary>
    public class Circulation : MonoBehaviour
    {
        [Serializable]
        public class Trajet
        {
            public string nom;
            public Vector3[] points;
            [Tooltip("Boucle fermee. Sinon : aller et retour.")]
            public bool boucle;
            [Tooltip("Toujours dans le meme sens : on apparait au debut et on disparait a la fin.")]
            public bool sensUnique;
        }

        [Serializable]
        public class Mobile
        {
            public Transform objet;
            public int trajet;
            public float depart, vitesse;
            [Tooltip("Ecart lateral par rapport au trajet.")]
            public float ecart;
            public Quaternion rotation = Quaternion.identity;
            [Tooltip("Inclinaison maximale dans les virages, en degres.")]
            public float roulis = 18f;
            [Tooltip("Longueur de l'appareil : plus il est long, plus il bouge lentement.")]
            public float longueur = 5f;
        }

        public Trajet[] trajets;
        public Mobile[] mobiles;
        float[][] cumuls;

        void Awake()
        {
            cumuls = new float[trajets.Length][];
            for (int k = 0; k < trajets.Length; k++)
            {
                var p = trajets[k].points;
                int n = p.Length + (trajets[k].boucle ? 1 : 0);
                var c = cumuls[k] = new float[n];
                for (int i = 1; i < n; i++) c[i] = c[i - 1] + Vector3.Distance(p[i - 1], p[i % p.Length]);
            }
        }

        void Update()
        {
            float t = Time.time;
            foreach (var m in mobiles)
            {
                // Courbe lue devant et derriere l'appareil : il prend les virages au lieu de pivoter aux angles.
                float d = m.depart + t * m.vitesse, l = m.longueur * 1.5f + 6f;
                var ici = Courbe(m.trajet, d); Vector3 arriere = Courbe(m.trajet, d - l), avant = Courbe(m.trajet, d + l);
                Vector3 d0 = ici - arriere, d1 = avant - ici, dir = avant - arriere;
                d0.y = d1.y = 0f; float virage = Vector3.SignedAngle(d0, d1, Vector3.up);
                float lent = 1.6f / Mathf.Sqrt(m.longueur);
                var pos = ici + Vector3.Cross(Vector3.up, dir.normalized) * m.ecart;
                pos.y += Mathf.Sin((t + m.depart) * lent) * .03f * m.longueur;
                float roulis = Mathf.Clamp(-virage * 1.4f, -m.roulis, m.roulis) + Mathf.Sin((t + m.depart) * lent * .7f) * 1.5f;
                m.objet.SetPositionAndRotation(pos, Quaternion.LookRotation(dir) * Quaternion.Euler(Mathf.Cos((t + m.depart) * lent) * 1.2f, 0f, roulis) * m.rotation);
            }
        }

        /// <summary>Point d'un trajet ferme, sur une courbe lisse passant par ses points.</summary>
        Vector3 Courbe(int k, float d)
        {
            var c = cumuls[k]; var p = trajets[k].points; int n = p.Length;
            d = Mathf.Repeat(d, c[c.Length - 1]); int i = 1;
            while (i < c.Length - 1 && c[i] < d) i++;
            float f = Mathf.InverseLerp(c[i - 1], c[i], d), f2 = f * f, f3 = f2 * f;
            Vector3 a = p[(i - 2 + n) % n], b = p[i - 1], e = p[i % n], g = p[(i + 1) % n];
            return .5f * (2f * b + (e - a) * f + (2f * a - 5f * b + 4f * e - g) * f2 + (3f * b - a - 3f * e + g) * f3);
        }

        /// <summary>Presence sur un trajet a sens unique : nulle aux deux bouts. Ailleurs, toujours 1.</summary>
        public float Presence(int k, float d)
        {
            if (!trajets[k].sensUnique) return 1f; float total = cumuls[k][cumuls[k].Length - 1]; d = Mathf.Repeat(d, total); return Mathf.Clamp01(Mathf.Min(d, total - d) / 3f);
        }

        /// <summary>Position et direction sur un trajet, avec un ecart lateral qui reste du meme cote a l'aller et au retour.</summary>
        public void Lire(int k, float d, float ecart, out Vector3 pos, out Vector3 dir)
        {
            var c = cumuls[k]; var p = trajets[k].points; float total = c[c.Length - 1];
            float sens = 1f;
            if (trajets[k].boucle || trajets[k].sensUnique) d = Mathf.Repeat(d, total);
            else
            {
                float r = Mathf.Repeat(d, 2f * total);
                if (r > total) { r = 2f * total - r; sens = -1f; }
                d = r;
            }
            int i = 1;
            while (i < c.Length - 1 && c[i] < d) i++;
            float f = Mathf.InverseLerp(c[i - 1], c[i], d);
            Vector3 a = p[i - 1], b = p[i % p.Length];
            // Direction adoucie autour des angles.
            Vector3 avant = b - a, voisin = avant;
            bool boucle = trajets[k].boucle; int n = p.Length;
            if (f > .5f && (boucle || i < n - 1)) voisin = p[(i + 1) % n] - b;
            else if (f <= .5f && (boucle || i > 1)) voisin = a - p[(i - 2 + n) % n];
            dir = Vector3.Slerp(avant.normalized, voisin.normalized, Mathf.Abs(f - .5f));
            pos = Vector3.Lerp(a, b, f) + Vector3.Cross(Vector3.up, dir) * ecart;
            dir *= sens;
        }
    }
}
