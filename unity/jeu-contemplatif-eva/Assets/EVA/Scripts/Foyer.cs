using UnityEngine;

namespace Eva
{
    /// <summary>
    /// Un petit feu, et sa fumee, sous un cable arrache de la capsule. Il ne s'etend pas et ne blesse pas : il donne une raison de prendre l'extincteur.
    /// La poudre l'etouffe en deux secondes ; si le joueur s'arrete trop tot, il reprend. Une fois eteint, il ne laisse qu'un filet de fumee.
    /// </summary>
    public class Foyer : MonoBehaviour
    {
        public Extincteur extincteur; public Interactif objet;
        [Tooltip("Flammes : chacune tourne vers le joueur et respire a son rythme.")] public Renderer[] flammes; public Renderer lueur; public ParticleSystem fumee;
        [Tooltip("Dite quand le feu meurt.")] public string replique = "C-16"; public AudioClip sonEteint;
        const float Portee = 3.2f, Large = .42f, Duree = 2f;
        static readonly int Intensite = Shader.PropertyToID("_Intensite");
        MaterialPropertyBlock bloc; Vector3[] tailles;
        /// <summary>1 : il brule ; 0 : eteint.</summary>
        public float Force { get; private set; } = 1f;
        public bool Eteint { get; private set; }

        void Awake() { bloc = new MaterialPropertyBlock(); tailles = System.Array.ConvertAll(flammes, f => f.transform.localScale); }

        /// <summary>La poudre atteint-elle le feu ? Le jet est un cone : plus il est loin, plus il est large.</summary>
        bool Touche()
        {
            if (!extincteur.Crache) return false; var j = extincteur.jet.transform; var d = transform.position - j.position; float l = Vector3.Dot(d, j.forward); return l > 0f && l < Portee && (d - j.forward * l).magnitude < Large * (.5f + l * .5f);
        }

        void Update()
        {
            var j = Joueur.Instance; if (!j) return;
            if (!Eteint)
            {
                Force = Mathf.Clamp01(Force + (Touche() ? -Time.deltaTime / Duree : Time.deltaTime / 6f)); var e = fumee.emission; e.rateOverTime = 7f + 12f * (1f - Force);
                if (Force <= 0f) { Eteint = true; objet.ouvert = false; e.rateOverTime = 1.6f; if (Sons.Instance) Sons.Instance.Jouer(sonEteint, transform.position, .6f, 10f); if (Textes.Instance) Textes.Instance.Dire(replique, .8f); }
            }
            if (Sons.Instance) Sons.Instance.Regler("Foyer", Force);
            var vers = Vector3.ProjectOnPlane(transform.position - j.tete.position, Vector3.up); var r = vers.sqrMagnitude > .001f ? Quaternion.LookRotation(vers) : transform.rotation;
            for (int k = 0; k < flammes.Length; k++)
            {
                // Deux ondes lentes, jamais de clignotement : la flamme respire.
                float t = Time.time * (1.9f + .37f * k) + k * 2.1f, h = 1f + .16f * Mathf.Sin(t * 2.3f) + .09f * Mathf.Sin(t * 4.1f); var f = flammes[k].transform; f.rotation = r * Quaternion.Euler(0f, 0f, 5f * Mathf.Sin(t * 1.7f)); f.localScale = Vector3.Scale(tailles[k], new Vector3(.55f + .45f * Force, h * Force, 1f)); Lueur(flammes[k], Mathf.Min(1f, Force * 1.6f));
            }
            Lueur(lueur, Force * (.80f + .10f * Mathf.Sin(Time.time * 4.3f) + .06f * Mathf.Sin(Time.time * 7.1f)));
        }
        void Lueur(Renderer r, float v) { if (r.forceRenderingOff) return; r.enabled = v > .002f; bloc.Clear(); bloc.SetFloat(Intensite, v); r.SetPropertyBlock(bloc); }
    }
}
