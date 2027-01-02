using UnityEngine;

namespace Eva
{
    /// <summary>Des oiseaux tournent au-dessus de la place, entre battements et vol plane. Ceux qui sont poses s'envolent a l'approche du joueur, puis reviennent quand il s'eloigne.</summary>
    public class Oiseaux : MonoBehaviour
    {
        [System.Serializable] public class Oiseau { public Transform corps, aileG, aileD; [Tooltip("Tourne en l'air, sans jamais se poser.")] public bool vole; public Vector3 centre; public float rayon, vitesse, depart; [System.NonSerialized] public Vector3 sol, but; [System.NonSerialized] public float vol, cap, saut, attente; }
        public Oiseau[] tous; public AudioClip envol; public float peur = 1.7f, calme = 3.2f;
        float bruit;

        void Start() { int k = 0; foreach (var o in tous) { o.sol = o.corps.position; if (o.vole) { o.cap = o.depart; Ailes(o, true); k++; continue; } o.cap = k * 77f; o.attente = .6f * k; k++; } }

        void Update()
        {
            if (!Joueur.Instance) return; var tete = Joueur.Instance.tete.position; float t = Time.time; bruit -= Time.deltaTime;
            for (int k = 0; k < tous.Length; k++)
            {
                var o = tous[k]; if (o.vole) { Planer(o, k, t); continue; } float d = Vector2.Distance(new Vector2(tete.x, tete.z), new Vector2(o.sol.x, o.sol.z)); bool fuit = d < (o.vol > 0f ? calme : peur + .25f * (k % 3));
                if (fuit && o.vol <= 0f) { var v = o.sol - tete; v.y = 0f; o.but = o.sol + Quaternion.Euler(0, (k % 3 - 1) * 35f, 0) * v.normalized * 9f + Vector3.up * (5f + k % 3); if (bruit <= 0f && Sons.Instance) { bruit = .5f; Sons.Instance.Jouer(envol, o.sol, .5f, 12f); } }
                o.vol = Mathf.MoveTowards(o.vol, fuit ? 1f : 0f, Time.deltaTime / (fuit ? 2.4f : 4.5f));
                if (o.vol > 0f)
                {
                    var avant = o.corps.position; float q = o.vol; o.corps.position = Vector3.Lerp(o.sol, o.but, q * q * .6f + q * .4f) + Vector3.up * (.5f * Mathf.Sin(q * Mathf.PI)); var v = o.corps.position - avant;
                    if (v.sqrMagnitude > 1e-7f) o.corps.rotation = Quaternion.Slerp(o.corps.rotation, Quaternion.LookRotation(v), 1f - Mathf.Exp(-9f * Time.deltaTime)); o.cap = o.corps.eulerAngles.y;
                    float a = Mathf.Sin(t * 26f + k) * 55f; o.aileG.localRotation = Quaternion.Euler(0, 0, -a); o.aileD.localRotation = Quaternion.Euler(0, 0, a); Ailes(o, q < .99f); o.corps.gameObject.SetActive(q < .99f); continue;
                }
                // Au sol : il picore, puis fait un petit saut et change de cap.
                Ailes(o, false); o.attente -= Time.deltaTime; if (o.attente <= 0f) { o.attente = 1.6f + (k * 37 + (int)t) % 5 * .5f; o.saut = 1f; o.cap += ((k + (int)t) % 3 - 1) * 48f; }
                o.saut = Mathf.Max(0f, o.saut - Time.deltaTime * 4f); float bec = Mathf.Max(0f, Mathf.Sin(t * 5.2f + k * 1.9f)) * (Mathf.Sin(t * .9f + k) > 0f ? 1f : 0f);
                o.corps.SetPositionAndRotation(o.sol + Vector3.up * (.05f * Mathf.Sin(o.saut * Mathf.PI)), Quaternion.Euler(bec * 34f, Mathf.LerpAngle(o.corps.eulerAngles.y, o.cap, 1f - Mathf.Exp(-10f * Time.deltaTime)), 0));
            }
        }
        /// <summary>Large cercle qui respire, penche vers l'interieur ; quelques coups d'aile, puis une longue glissade.</summary>
        static void Planer(Oiseau o, int k, float t)
        {
            o.cap += o.vitesse / o.rayon * Mathf.Rad2Deg * Time.deltaTime; float a = o.cap * Mathf.Deg2Rad, s = Mathf.Sign(o.vitesse), r = o.rayon + 1.4f * Mathf.Sin(t * .23f + k * 1.7f), h = .9f * Mathf.Sin(t * .31f + k * 2.3f); var p = o.centre + new Vector3(Mathf.Cos(a) * r, h, Mathf.Sin(a) * r);
            var v = new Vector3(-Mathf.Sin(a), .06f * Mathf.Cos(t * .31f + k * 2.3f), Mathf.Cos(a)) * s; o.corps.SetPositionAndRotation(p, Quaternion.LookRotation(v) * Quaternion.Euler(0, 0, 20f * s));
            float bat = Mathf.SmoothStep(0f, 1f, (Mathf.Sin(t * .62f + k * 2.1f) + .15f) * 2.5f), w = Mathf.Lerp(7f, Mathf.Sin(t * 11f + k) * 34f, bat); o.aileG.localRotation = Quaternion.Euler(0, 0, -w); o.aileD.localRotation = Quaternion.Euler(0, 0, w);
        }
        static void Ailes(Oiseau o, bool oui) { if (o.aileG.gameObject.activeSelf != oui) { o.aileG.gameObject.SetActive(oui); o.aileD.gameObject.SetActive(oui); } }
    }
}
