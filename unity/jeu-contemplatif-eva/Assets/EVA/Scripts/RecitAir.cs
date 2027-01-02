using System.Collections;
using UnityEngine;

namespace Eva
{
    /// <summary>Scene 4 : le cortege vers la lumiere, la rencontre avec les trois figures, et le choix entre deux portes.</summary>
    public class RecitAir : Recit
    {
        [Header("Rencontre")]
        public Interactif medaillon; public Renderer[] cercles;
        [Tooltip("Porte les trois figures.")] public Habitants recueillis; public AudioClip presence; [Tooltip("Musique de la revelation, jouee une fois.")] public AudioClip revelation;

        [Header("Portes")]
        public Teleporteur rentrer; public Teleporteur rester; public AudioClip promesseRentrer, promesseRester;

        [Header("Chemin suspendu")]
        public AudioClip motifComplet; public Interactif chemin;

        [Header("Vasques et vide")]
        public Interactif[] vasques; public Renderer[] flammes; public AudioClip sonFlamme;
        public Interactif vide; public ParticleSystem lueurs; public AudioClip sonVent;

        /// <summary>Secondes de crescendo avant que les figures soient la ; meme valeur dans jeu_sons.py (Revelation).</summary>
        const float Montee = 7f;
        bool rencontre, arme = true, armeRentrer = true, armeRester = true, armeChemin = true; float appel;
        /// <summary>Vrai quand les figures ont fini de parler : les deux portes appellent.</summary>
        public bool PortesOuvertes { get; private set; }

        void Start()
        {
            foreach (var r in cercles) Lueur(r, 0f); foreach (var f in flammes) Lueur(f, 0f);
            medaillon.Utilise += _ => StartCoroutine(Rencontre()); for (int k = 0; k < vasques.Length; k++) { int q = k; vasques[k].Utilise += _ => StartCoroutine(Flamme(q)); }
            vide.Utilise += _ => { Son(sonVent, Tete + J.tete.forward * 3f, .8f, 20f); lueurs.Play(); };
            chemin.Utilise += _ => { if (Sons.Instance) Sons.Instance.JouerTexte(motifComplet, 1.6f); };
        }

        protected override void Vivre(int zone, float avant, float t)
        {
            if (zone == 0) { if (Passe(8f, avant, t)) Dire("V-01"); if (Passe(20f, avant, t)) { Dire("J-01"); Dire("J-02", .1f); } return; }
            float m = Plat(Tete, medaillon.Centre);
            if (!PortesOuvertes && !rencontre && (m < 1.3f || t > 45f)) { arme = false; medaillon.Utiliser(); return; }
            if (m > 3f) arme = true; if (rencontre || !PortesOuvertes) return;
            // Elles n'appellent qu'apres la rencontre : le joueur sait alors ce qu'il choisit.
            if (arme && m < 1.0f) { arme = false; medaillon.Utiliser(); }
            appel = Mathf.MoveTowards(appel, 1f, Time.deltaTime / 4f); rentrer.appel = rester.appel = appel;
            Porte(rentrer, ref armeRentrer, promesseRentrer, "V-04"); Porte(rester, ref armeRester, promesseRester, "V-05");
            if (armeChemin && Tete.z > 148.3f) { armeChemin = false; chemin.Utiliser(); } else if (Tete.z < 145.5f) armeChemin = true;
        }

        void Porte(Teleporteur p, ref bool libre, AudioClip son, string replique)
        {
            float d = Plat(Tete, p.transform.position); if (d > 3f) libre = true; if (!libre || d > 1.9f) return; libre = false; Son(son, p.transform.position + Vector3.up * 1.4f, 1f, 12f); Dire(replique, 2.2f);
        }

        /// <summary>La musique se tait et la lumiere baisse, puis un grand accord se leve : les figures apparaissent a son sommet (Montee). Le cortege continue sans rien voir ; trois figures se tournent vers le joueur.</summary>
        IEnumerator Rencontre()
        {
            rencontre = true; ambiance.Imposer("Rencontre", 3.5f); Son(presence, medaillon.Centre + Vector3.up * 1.5f, .9f, 20f);
            bool grand = !PortesOuvertes; yield return null; yield return null; if (grand) StartCoroutine(Musique()); else if (Sons.Instance) Sons.Instance.LancerMusique(3f);
            float montee = grand ? Montee : 3f; for (float t = 0f; t < montee + 2.5f; t += Time.deltaTime)
            {
                if (t < montee || grand) { recueillis.apparition = Mathf.Max(recueillis.apparition, Mathf.SmoothStep(0f, 1f, (t - montee + 3f) / 3f)); for (int k = 0; k < cercles.Length; k++) Lueur(cercles[k], Mathf.Clamp01((t - k * montee * .25f) / 1.2f)); }
                if (grand) Shader.SetGlobalVector(IdReglage, new Vector4(.55f * Mathf.SmoothStep(0f, 1f, t / 2.5f) * (1f - Mathf.SmoothStep(0f, 1f, (t - montee + .6f) / 2f)), 0f, 0f, 0f)); else if (t >= montee) break; yield return null;
            }
            Shader.SetGlobalVector(IdReglage, Vector4.zero); recueillis.apparition = 1f; foreach (var id in new[] { "V-02", "V-03", "J-03", "J-04", "J-05" }) Dire(id, .2f);
            var x = Textes.Instance; yield return new WaitForSeconds(1f); for (float t = 0f; t < 60f && x && (x.Parle || x.EnAttente("J-05")); t += Time.deltaTime) yield return null;
            ambiance.Imposer("", 5f); PortesOuvertes = true; rencontre = false; yield return Duree(4f, k => { foreach (var r in cercles) Lueur(r, 1f - .6f * k); });
        }

        /// <summary>La revelation s'eteint au bout de 24 s, et les figures parlent plus longtemps : la boucle de la rencontre prend le relais avant, sur le meme accord. Il n'y a plus de trou.</summary>
        IEnumerator Musique()
        {
            if (!Sons.Instance) yield break; Sons.Instance.JouerMorceau(revelation, 1f); yield return new WaitForSeconds(15.5f); if (rencontre && ambiance.impose == "Rencontre") Sons.Instance.LancerMusique(6f);
        }

        IEnumerator Flamme(int k)
        {
            vasques[k].ouvert = false; Son(sonFlamme, vasques[k].Centre, .8f, 10f);
            for (float t = 0f; t < 6.5f; t += Time.deltaTime) { float v = Mathf.Clamp01(t / .7f) * Mathf.Clamp01((6.5f - t) / 1.6f); flammes[k].transform.localScale = new Vector3(1f, .8f + .2f * v + .08f * Mathf.Sin(t * 7f) + .05f * Mathf.Sin(t * 11f), 1f); Lueur(flammes[k], v * .9f); yield return null; }
            Lueur(flammes[k], 0f); vasques[k].ouvert = true;
        }
    }
}
