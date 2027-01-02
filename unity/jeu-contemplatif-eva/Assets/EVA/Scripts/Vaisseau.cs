using UnityEngine;

namespace Eva
{
    /// <summary>Petit vaisseau de la maquette : il flotte, ronronne dans la main ; lache, il fait le tour de la ville avant de rentrer seul.</summary>
    public class Vaisseau : MonoBehaviour
    {
        public Interactif objet;
        public AudioClip ronron;
        AudioSource bruit; Rigidbody corps; Vector3 depart; float vol = -1f, duree; Quaternion repos, tour;

        void Start()
        {
            corps = GetComponent<Rigidbody>(); repos = transform.rotation;
            bruit = gameObject.AddComponent<AudioSource>(); bruit.clip = ronron; bruit.loop = true; bruit.playOnAwake = false; bruit.spatialBlend = 1f; bruit.rolloffMode = AudioRolloffMode.Linear; bruit.minDistance = .15f; bruit.maxDistance = 4f; bruit.volume = 0f; bruit.dopplerLevel = 0f; bruit.priority = 50;
            objet.Saisi += _ => vol = -1f;
            objet.Lache += _ => { corps.isKinematic = true; depart = transform.position; tour = transform.rotation; vol = 0f; Tracer(); };
        }

        /// <summary>Du point ou il est lache jusqu'a sa place, en faisant "tours" fois le tour de la maquette.</summary>
        void Tracer()
        {
            angle0 = Cap(depart, out rayon0); angle1 = Cap(objet.Repos, out rayon1); angle1 = angle0 + Mathf.Repeat(angle1 - angle0, Mathf.PI * 2f) + Mathf.PI * 2f * Mathf.Floor(tours);
            if (angle1 - angle0 < Mathf.PI * 2f * (tours - .35f)) angle1 += Mathf.PI * 2f; duree = Mathf.Clamp((angle1 - angle0) * rayon / .75f, 4f, 16f);
        }
        float Cap(Vector3 p, out float r) { p -= centre; r = Mathf.Max(.15f, new Vector2(p.x, p.z).magnitude); return Mathf.Atan2(p.z, p.x); }

        /// <summary>Spirale : il rejoint son altitude, tourne, puis redescend a sa place.</summary>
        Vector3 Trajet(float k)
        {
            float a = Mathf.Lerp(angle0, angle1, k), part = Mathf.SmoothStep(0f, 1f, k / .18f), fin = Mathf.SmoothStep(0f, 1f, (k - .84f) / .16f);
            float r = Mathf.Lerp(Mathf.Lerp(rayon0, rayon, part), rayon1, fin), y = Mathf.Lerp(Mathf.Lerp(depart.y, centre.y + .09f * Mathf.Sin(k * 15f), part), objet.Repos.y, fin);
            return new Vector3(centre.x + Mathf.Cos(a) * r, y, centre.z + Mathf.Sin(a) * r);
        }

        void OnDisable() { vol = -1f; if (bruit) { bruit.Stop(); bruit.volume = 0f; } }

        void Update()
        {
            bool bouge = objet.Tenu || vol >= 0f; bruit.volume = Mathf.MoveTowards(bruit.volume, objet.Tenu ? .55f : bouge ? .35f : 0f, Time.deltaTime * 1.2f); bruit.pitch = vol >= 0f ? 1.15f : 1f;
            if (bruit.volume > 0f && !bruit.isPlaying) bruit.Play(); else if (bruit.volume <= 0f && bruit.isPlaying) bruit.Stop();
            if (objet.Tenu || !objet.Disponible) return;
            if (vol < 0f) { transform.position = objet.Repos + Vector3.up * (.012f * Mathf.Sin(Time.time * 1.3f)); return; }
            vol += Time.deltaTime / duree; float k = Mathf.Lerp(vol, Mathf.SmoothStep(0f, 1f, vol), .5f); var avant = transform.position;
            transform.position = Trajet(k); var v = transform.position - avant; v.y = 0f;
            var cap = v.sqrMagnitude > 1e-8f && k < .96f ? Quaternion.LookRotation(v) * Quaternion.Inverse(Quaternion.LookRotation(nez)) : repos; tour = Quaternion.Slerp(tour, cap, 1f - Mathf.Exp(-4f * Time.deltaTime)); transform.rotation = tour;
            if (vol >= 1f) { vol = -1f; objet.Replacer(); }
        }
        [Tooltip("Milieu du circuit : centre de la maquette, a la hauteur du vol.")] public Vector3 centre; public float rayon = .95f, tours = 1.5f;
        float angle0, angle1, rayon0, rayon1;
        [Tooltip("Sens de l'avant, dans le repere de l'objet.")] public Vector3 nez = Vector3.forward;
    }
}
