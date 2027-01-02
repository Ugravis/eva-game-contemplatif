using System.Collections;
using UnityEngine;

namespace Eva
{
    /// <summary>
    /// Maquette de lumiere de l'esplanade : elle rejoue en dix secondes a quoi ont servi les abris. La planete cede, chacun court, les pierres tombent ;
    /// ceux qui sont sous les domes vivent, les autres deviennent cendre. Puis les vrais abris s'eclairent au loin.
    /// </summary>
    public class Abris : MonoBehaviour
    {
        public Interactif pierre; public AudioClip son;
        [Tooltip("Sol et cratere, toujours visibles.")] public Renderer sol;
        public Renderer[] domes; public Renderer[] gens; [Tooltip("Ou chacun court. Ceux qui n'arrivent pas s'arretent en chemin.")] public Vector3[] buts; public bool[] sauves;
        public Renderer planeteA, planeteB, onde; public Renderer[] debris;
        [Tooltip("Lueurs des vrais abris, au loin.")] public Renderer[] vrais;

        static readonly int IdCouleur = Shader.PropertyToID("_Couleur"), IdIntensite = Shader.PropertyToID("_Intensite");
        static readonly Color Violet = new Color(.62f, .34f, 1.7f), Or = new Color(1f, .56f, .20f), Cendre = new Color(.34f, .32f, .40f);
        MaterialPropertyBlock bloc; Vector3[] departs; Vector3 a0, b0; bool joue;

        void Awake() { bloc = new MaterialPropertyBlock(); departs = System.Array.ConvertAll(gens, g => g.transform.localPosition); a0 = planeteA.transform.localPosition; b0 = planeteB.transform.localPosition; pierre.Utilise += _ => { if (!joue) StartCoroutine(Jouer()); }; Repos(); foreach (var v in vrais) Lueur(v, Or, 0f); }
        void OnDisable() { joue = false; if (bloc == null) return; Repos(); foreach (var v in vrais) Lueur(v, Or, 0f); }

        void Lueur(Renderer r, Color c, float v) { r.enabled = v > .002f; bloc.SetColor(IdCouleur, c); bloc.SetFloat(IdIntensite, Mathf.Clamp01(v)); r.SetPropertyBlock(bloc); }
        void Repos() { Lueur(sol, Violet, .45f); foreach (var d in domes) Lueur(d, Violet, .45f); for (int k = 0; k < gens.Length; k++) { gens[k].transform.localPosition = departs[k]; Lueur(gens[k], Or, 0f); } Planete(0f, .35f); Lueur(onde, Violet, 0f); foreach (var d in debris) Lueur(d, Or, 0f); }
        void Planete(float ecart, float v) { planeteA.transform.localPosition = a0 + new Vector3(-.045f, .012f, 0) * ecart; planeteB.transform.localPosition = b0 + new Vector3(.045f, -.008f, 0) * ecart; planeteA.transform.localRotation = Quaternion.Euler(0, 0, 12f * ecart); planeteB.transform.localRotation = Quaternion.Euler(0, 0, -12f * ecart); var c = Color.Lerp(Violet, Or, ecart); Lueur(planeteA, c, v); Lueur(planeteB, c, v); }

        IEnumerator Jouer()
        {
            joue = true; pierre.ouvert = false; if (Sons.Instance) Sons.Instance.Jouer(son, sol.transform.position + Vector3.up * .3f, 1f, 14f);
            for (float t = 0f; t < 12.5f; t += Time.deltaTime)
            {
                float vie = Mathf.Clamp01(t / .8f), choc = Mathf.SmoothStep(0f, 1f, (t - 2f) / .9f), fin = Mathf.Clamp01((12.5f - t) / 1.2f);
                Lueur(sol, Violet, .45f + .25f * vie * fin); Planete(choc * fin, .35f + .65f * vie * fin);
                float o = (t - 2f) / 1.7f; onde.transform.localScale = Vector3.one * Mathf.Max(.01f, o); Lueur(onde, Or, o > 0f && o < 1f ? Mathf.Sin(o * Mathf.PI) * .9f : 0f);
                for (int k = 0; k < gens.Length; k++)
                {
                    float court = Mathf.Clamp01((t - 2.35f - k % 3 * .14f) / (sauves[k] ? 1.9f : 2.6f)), flane = t < 2.35f ? t : 2.35f; var p = departs[k] + new Vector3(Mathf.Sin(flane * 1.1f + k), 0, Mathf.Cos(flane * .9f + k * 2f)) * .012f;
                    gens[k].transform.localPosition = Vector3.Lerp(p, buts[k], court) + Vector3.up * (Mathf.Abs(Mathf.Sin(t * 11f + k)) * .006f * (court > 0f && court < 1f ? 1f : 0f));
                    float gris = sauves[k] ? 0f : Mathf.Clamp01((t - 4.9f) / .9f); Lueur(gens[k], Color.Lerp(Or, Cendre, gris), vie * fin * (sauves[k] && court >= 1f ? .45f : 1f));
                }
                for (int k = 0; k < debris.Length; k++) { float q = (t - 2.9f - k * .24f) / 1.15f; var d = debris[k].transform; if (q <= 0f || q >= 1f) { Lueur(debris[k], Or, 0f); continue; } float x = (k * 37 % 23 / 11.5f - 1f) * .27f, z = (k * 53 % 19 / 9.5f - 1f) * .22f; d.localPosition = new Vector3(Mathf.Lerp(.02f, x, q), Mathf.Lerp(.50f, Hauteur(x, z), q * q), Mathf.Lerp(0f, z, q)); d.localRotation = Quaternion.Euler(t * 210f, k * 50f, t * 160f); Lueur(debris[k], Or, 1f - q * .4f); }
                float abri = Mathf.Clamp01((t - 3.4f) / 1.2f); foreach (var d in domes) Lueur(d, Color.Lerp(Violet, Or, abri * fin * .55f), .45f + .55f * abri * fin);
                float loin = Mathf.Clamp01((t - 6.2f) / 1.6f); foreach (var v in vrais) Lueur(v, Or, loin * Mathf.Clamp01((12.5f - t) / 2.5f) * .7f); yield return null;
            }
            Repos(); foreach (var v in vrais) Lueur(v, Or, 0f); joue = false; pierre.ouvert = true;
        }
        /// <summary>Une pierre s'arrete sur le dome qu'elle rencontre, sinon sur le sol.</summary>
        float Hauteur(float x, float z) { float h = .01f; foreach (var d in domes) { var p = d.transform.localPosition; float r = d.transform.localScale.x, e = (p.x - x) * (p.x - x) + (p.z - z) * (p.z - z); if (e < r * r) h = Mathf.Max(h, Mathf.Sqrt(r * r - e) * .8f); } return h; }
    }
}
