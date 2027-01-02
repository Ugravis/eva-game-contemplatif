using System.Collections;
using UnityEngine;

namespace Eva
{
    /// <summary>Le parvis repond au joueur : la table et ses quatre lieux, le morceau d'anneau et le grand anneau.</summary>
    public class RecitParvis : MonoBehaviour
    {
        [Header("Table")]
        public TableSable table;
        public Renderer gravure;
        [Tooltip("Temple, cite, lune, temple dans les nuages. Le premier est net, les autres restent flous.")] public Renderer[] reliefs;
        [Tooltip("Marque doree au-dessus du lieu ou se trouve le joueur.")] public Transform repere;
        public AudioClip[] motif;

        [Header("Aide")]
        public Teleporteur mineur;

        [Header("Gardien")]
        public Interactif gardien; public AudioClip sonGardien; public ParticleSystem poussiere;

        [Header("Anneau")]
        public Interactif fragment;
        public Renderer lueurFragment, lueurEclats;
        public Transform eclats;
        public AudioClip sonAnneau;
        public Capsule capsule;

        static readonly int Emission = Shader.PropertyToID("_EmissionColor"), Intensite = Shader.PropertyToID("_Intensite");
        MaterialPropertyBlock bloc; Color violet; Vector3 repos, reposLueur, reperePos; float reponse, but, trait; bool aide, montre, recit; float dehors;

        void Start()
        {
            bloc = new MaterialPropertyBlock(); reperePos = repere.localPosition; violet = lueurFragment.sharedMaterial.GetColor(Emission); repos = eclats.position; reposLueur = lueurEclats.transform.position;
            Lueur(gravure, 0f); foreach (var r in reliefs) r.enabled = false; repere.gameObject.SetActive(false);
            gardien.Utilise += _ => { Son(sonGardien, gardien.Centre, 1f, 20f); poussiere.Emit(40); };
            table.Degagee += () => StartCoroutine(Table()); table.touche.Utilise += _ => { if (table.Finie && !montre) StartCoroutine(Table()); };      // une fois propre, la toucher rejoue tout
             fragment.Utilise += _ => { StopCoroutine(nameof(Reponse)); StartCoroutine(nameof(Reponse)); };
        }

        void Lueur(Renderer r, float v) { r.enabled = v > .002f; bloc.Clear(); bloc.SetFloat(Intensite, v); r.SetPropertyBlock(bloc); }
        void Emettre(Renderer r, float k) { bloc.Clear(); bloc.SetColor(Emission, violet * k); r.SetPropertyBlock(bloc); }
        void Son(AudioClip c, Vector3 p, float v, float portee) { if (Sons.Instance) Sons.Instance.Jouer(c, p, v, portee); }

        /// <summary>Trois notes, les traits s'allument, quatre petits lieux montent de la pierre.</summary>
        IEnumerator Table()
        {
            montre = true; table.touche.ouvert = false; yield return new WaitForSeconds(.7f);
            for (int k = 0; k < 3; k++) { Son(motif[k], table.transform.position, .8f, 14f); for (float t = 0f; t < .55f; t += Time.deltaTime) { trait = (k + t / .55f) / 3f; Lueur(gravure, trait); yield return null; } }
            if (Textes.Instance) { Textes.Instance.Dire("T-01", 1f); Textes.Instance.Dire("T-02", 1.1f); }
            for (float t = 0f; t < 15f; t += Time.deltaTime)
            {
                for (int k = 0; k < 4; k++)
                {
                    float m = Mathf.SmoothStep(0f, 1f, (t - k * .5f) / 1.4f) * Mathf.SmoothStep(0f, 1f, (15f - t) / 1.5f);
                    reliefs[k].transform.localScale = new Vector3(.6f + .4f * m, Mathf.Max(.01f, m), .6f + .4f * m);
                    reliefs[k].enabled = m > .01f; float f = k == 0 ? 1.15f + .25f * Mathf.Sin(Time.time * 2.2f) : .55f + .15f * Mathf.Sin(Time.time * 1.1f + k * 2f);      // le lieu present est en or et respire ; les autres attendent, en violet
                    bloc.Clear(); bloc.SetColor(Emission, reliefs[k].sharedMaterial.GetColor(Emission) * f); reliefs[k].SetPropertyBlock(bloc);
                    if (k == 0) { repere.gameObject.SetActive(m > .01f); repere.localScale = Vector3.one * Mathf.Max(.01f, m); repere.localPosition = reperePos + Vector3.up * (.012f * Mathf.Sin(Time.time * 2.2f)); }
                }
                yield return null;
            }
            foreach (var r in reliefs) r.enabled = false; repere.gameObject.SetActive(false);
            for (; trait > .3f; trait -= Time.deltaTime / 3f) { Lueur(gravure, trait); yield return null; }      // la gravure reste faiblement allumee
            table.touche.action = "Toucher la gravure"; table.touche.ouvert = true; montre = false;
        }

        /// <summary>Un petit geste, une reponse immense : sa ligne s'allume, puis celle du grand anneau, tres haut.</summary>
        IEnumerator Reponse()
        {
            for (float t = 0f; t < 1f; t += Time.deltaTime / .8f) { Emettre(lueurFragment, 1f + 2.5f * t); yield return null; }
            yield return new WaitForSeconds(.5f); Son(sonAnneau, new Vector3(0f, 22f, 20f), 1f, 90f); but = 1f; yield return new WaitForSeconds(6f); but = 0f;
            for (float t = 1f; t > 0f; t -= Time.deltaTime / 3f) { Emettre(lueurFragment, 1.4f + 2.1f * t); yield return null; }
        }

        void Update()
        {
            // Les eclats flottent toujours un peu ; ils montent quand l'anneau repond.
            reponse = Mathf.MoveTowards(reponse, but, Time.deltaTime / 2.6f); float r = Mathf.SmoothStep(0f, 1f, reponse); var d = new Vector3(0f, .22f * Mathf.Sin(Time.time * .45f) + 1.8f * r, 0f);
            eclats.position = repos + d; lueurEclats.transform.position = reposLueur + d; Emettre(lueurEclats, 1f + 3.2f * r);
            // Apres la phrase d'aide, la note du teleporteur monte et sa dalle respire, jusqu'au depart.
            if (aide && mineur.appel < 1f) { mineur.appel = Mathf.MoveTowards(mineur.appel, 1f, Time.deltaTime / 3f); if (Sons.Instance) Sons.Instance.Regler("Teleporteur", 1f + 2.2f * mineur.appel); }
            var j = Joueur.Instance; if (aide || !j || !j.Pret || !capsule.Libre) return;
            dehors += Time.deltaTime;
            // Le fil de l'histoire, dit a tous, meme a qui ne touche a rien.
            if (!recit && dehors > 12f && j.ZoneActive == 0 && Textes.Instance) { recit = true; Textes.Instance.Dire("H-01"); Textes.Instance.Dire("H-02", .1f); }
            if (dehors > 90f && Textes.Instance) aide = Textes.Instance.Dire("P-06");
        }
    }
}
