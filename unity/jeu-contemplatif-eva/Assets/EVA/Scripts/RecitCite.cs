using System.Collections;
using UnityEngine;

namespace Eva
{
    /// <summary>Scene 2 : la piece, le balcon et le grand anneau, puis la place. Les lignes importantes viennent seules ; le reste repond au joueur.</summary>
    public class RecitCite : Recit
    {
        [Header("Grand anneau")]
        public Interactif anneau;
        [Tooltip("Huit arcs, dans l'ordre d'allumage.")] public Renderer[] arcs;
        public AudioClip clameur;

        [Header("Maquette")]
        public Interactif maquette;
        [Tooltip("Coulee de lumiere : tour de la table, fixe, puis rues et anneau, qui tournent avec elle.")] public Renderer tour, rues; public Renderer faisceau; public Transform lune;

        [Header("Bibliotheque")]
        public Interactif globe, livres; public Transform objetGlobe, objetLivre; public AudioClip sonPage;

        [Header("Vaisseau qui passe")]
        public Transform navire; public Quaternion rotationNavire = Quaternion.identity; public AudioClip sonNavire;

        [Header("Place")]
        public Interactif medaillon, cafe; public Renderer[] cercles; public AudioClip vaisselle, sonMedaillon;
        public AudioClip quatrieme;
        [Tooltip("Jouee une fois, quand la ville se decouvre ; la musique du balcon prend la suite.")] public AudioClip decouverte;

        bool balcon, medaillonArme = true, cafeArme = true; float tempsBalcon, prochainNavire = float.MaxValue, suite = float.MaxValue, toupie, auCentre; Vector3 reposLivre;

        void Start()
        {
            foreach (var r in arcs) Lueur(r, 0f); Coulee(0f, 0f); foreach (var r in cercles) Lueur(r, 0f); Lueur(faisceau, 0f); lune.localScale = Vector3.zero; navire.gameObject.SetActive(false); reposLivre = objetLivre.position;
            anneau.Utilise += _ => Relancer(nameof(Anneau)); maquette.Utilise += _ => Relancer(nameof(Maquette)); globe.Utilise += _ => toupie = 260f; livres.Utilise += _ => Relancer(nameof(Livre));
            medaillon.Utilise += _ => { Son(sonMedaillon, medaillon.Centre, .8f); Relancer(nameof(Medaillon)); };
            cafe.Utilise += _ => { Son(vaisselle, cafe.Centre + Vector3.up, .7f, 16f); Relancer(nameof(Ecouter)); };
        }
        void Relancer(string nom) { StopCoroutine(nom); StartCoroutine(nom); }

        protected override void Vivre(int zone, float avant, float t)
        {
            if (zone == 0)
            {
                if (Passe(2f, avant, t)) Dire("B-01"); if (Passe(9f, avant, t)) { Dire("K-01"); Dire("K-02", .1f); }
                // La balustrade : la ville s'ouvre, la musique aussi. Elle ne s'arrete plus si l'on revient dans la piece.
                float z = Tete.z; bool dehors = balcon && ambiance.impose == "Balcon" ? z > .4f : z > 1.4f;
                bool premiere = dehors && suite == float.MaxValue; if (premiere || Passe(60f, avant, t)) { balcon = true; foreach (var l in ambiance.lieux) if (l.nom == "Piece") l.musiqueDesLArrivee = true; if (!dehors && Sons.Instance) Sons.Instance.LancerMusique(4f); prochainNavire = t + 5f; }
                string lieu = dehors ? "Balcon" : ""; if (ambiance.impose != lieu) ambiance.Imposer(lieu, 2f);
                if (premiere && Sons.Instance) { Sons.Instance.JouerMorceau(decouverte, 1f); suite = t + 14f; }
                if (t > suite) { suite = float.PositiveInfinity; if (Sons.Instance) Sons.Instance.LancerMusique(6f); }
                if (dehors) tempsBalcon += Time.deltaTime; if (!anneau.DejaUtilise && (tempsBalcon > 32f || t > 80f)) anneau.Utiliser();
                if (t > prochainNavire) { prochainNavire = t + 80f; StartCoroutine(Passer()); }
                if (toupie > 0f || globe.isActiveAndEnabled) { toupie = Mathf.MoveTowards(toupie, 0f, Time.deltaTime * 42f); objetGlobe.Rotate(Vector3.up, (4f + toupie) * Time.deltaTime, Space.World); }
                return;
            }
            if (ambiance.impose != "") ambiance.Imposer("");
            if (Passe(5f, avant, t)) { Dire("K-03"); Dire("K-04", .1f); } if (Passe(36f, avant, t)) Dire("K-05");
            float m = Plat(Tete, medaillon.Centre); auCentre = m < .8f ? auCentre + Time.deltaTime : 0f; if (medaillonArme && auCentre > .5f) { medaillonArme = false; medaillon.Utiliser(); } else if (m > 1.7f) medaillonArme = true;
            float c = Plat(Tete, cafe.Centre); if (cafeArme && c < 5.2f) { cafeArme = false; cafe.Utiliser(); } else if (c > 7f) cafeArme = true;
        }

        protected override void Quitter(string scene) { if (!scene.StartsWith("S3")) return; if (Sons.Instance) Sons.Instance.JouerTexte(quatrieme, 1.4f); Dire("B-03", .6f); }

        /// <summary>Sa ligne s'allume arc par arc, une note chacun. Puis la ville acclame.</summary>
        IEnumerator Anneau()
        {
            foreach (var a in arcs) Lueur(a, 0f); yield return new WaitForSeconds(.15f);
            for (float t = 0f; t < 5f; t += Time.deltaTime) { for (int k = 0; k < arcs.Length; k++) Lueur(arcs[k], Mathf.Clamp01((t - k * .5f) / .45f)); yield return null; }
            Son(clameur, new Vector3(0f, -25f, 60f), 1f, 160f); yield return new WaitForSeconds(14f);
            yield return Duree(5f, k => { foreach (var a in arcs) Lueur(a, 1f - .65f * k); });
        }

        void Coulee(float avance, float v) { foreach (var r in new[] { tour, rues }) { r.enabled = v > .002f; bloc.Clear(); bloc.SetFloat(IdIntensite, v); bloc.SetFloat(IdAvance, avance); r.SetPropertyBlock(bloc); } }
        static readonly int IdAvance = Shader.PropertyToID("_Avance");
        /// <summary>Secondes que met la lumiere pour aller de la pierre a l'anneau de la maquette, et le remplir.</summary>
        public const float DureeCoulee = 6.4f;

        /// <summary>La lumiere part de la main, fait le tour de la table, remonte les avenues, grimpe a l'anneau et le remplit ; alors seulement il tire vers la lune.</summary>
        IEnumerator Maquette()
        {
            Lueur(faisceau, 0f); lune.localScale = Vector3.zero;
            for (float t = 0f; t < DureeCoulee; t += Time.deltaTime) { Coulee(t, 1f); lune.localScale = Vector3.one * Mathf.SmoothStep(0f, 1f, (t - 4.2f) / 1.4f); yield return null; }
            Coulee(50f, 1f); yield return Duree(.9f, k => Lueur(faisceau, k)); yield return new WaitForSeconds(11f);
            yield return Duree(2f, k => { Coulee(50f, 1f - k); Lueur(faisceau, 1f - k); lune.localScale = Vector3.one * (1f - Mathf.SmoothStep(0f, 1f, k)); });
        }

        IEnumerator Livre() { var de = objetLivre.position; var a = reposLivre + Vector3.left * .09f; yield return Duree(.9f, k => objetLivre.position = Vector3.Lerp(de, a, Mathf.SmoothStep(0f, 1f, k))); yield return new WaitForSeconds(5f); Son(sonPage, reposLivre, .4f); yield return Duree(.9f, k => objetLivre.position = Vector3.Lerp(a, reposLivre, Mathf.SmoothStep(0f, 1f, k))); }

        IEnumerator Passer()
        {
            navire.gameObject.SetActive(true); navire.rotation = Quaternion.LookRotation(Vector3.right) * rotationNavire; Vector3 P(float t) => new Vector3((t - 4.6f) * 15f, 15f + .6f * Mathf.Sin(t * .8f), 27f); var s = Son(sonNavire, P(0f), 1f, 120f);
            for (float t = 0f; t < 13f; t += Time.deltaTime) { navire.position = P(t); if (s && s.clip == sonNavire) s.transform.position = P(t); yield return null; }
            navire.gameObject.SetActive(false);
        }

        IEnumerator Medaillon()
        {
            for (float t = 0f; t < 9f; t += Time.deltaTime) { for (int k = 0; k < cercles.Length; k++) Lueur(cercles[k], Mathf.Clamp01((t - k * .35f) / .8f) * Mathf.Clamp01((9f - t) / 2f)); yield return null; }
            foreach (var r in cercles) Lueur(r, 0f);
        }

        IEnumerator Ecouter() { Regler("Cafe", 2f); yield return new WaitForSeconds(9f); Regler("Cafe", 1f); }
    }
}
