using System.Collections;
using UnityEngine;

namespace Eva
{
    /// <summary>
    /// Fin « rester » : la place de la cite avant le jour. Ceux qui ne voyaient pas le joueur sont tous tournes vers lui. Ils le saluent, il leur repond en levant la main, le noir, le menu.
    /// La foule attend son geste aussi longtemps qu'il le faut, et le salue de nouveau de temps en temps.
    /// </summary>
    public class RecitAube : Recit
    {
        public Habitants foule; public Interactif reponse; public AudioClip salut, motif; public Transform centre;
        const float Propose = 21f, Entre = 13f, Tenue = .6f;
        float leve, encore = Propose + Entre, perdu; int geste; bool droiteBasse, gaucheBasse;
        /// <summary>Vrai des que le joueur a salue.</summary>
        public bool Salue { get; private set; }

        void Start() { foule.apparition = 1f; reponse.ouvert = false; }

        protected override void Vivre(int zone, float avant, float t)
        {
            if (Passe(3f, avant, t)) StartCoroutine(Saluer(3.2f));
            if (Passe(4f, avant, t)) { Dire("E6-01"); Dire("E6-02", .4f); Dire("E6-03", .4f); }
            if (Salue) return;
            if (Passe(Propose, avant, t)) { Inviter(); reponse.ouvert = true; }
            if (t < Propose) return; if (t > encore) { encore = t + Entre; StartCoroutine(Saluer(3.2f)); }
            perdu = Vector3.Angle(J.tete.forward, reponse.transform.position - Tete) > 40f || Plat(Tete, reponse.transform.position) > 2.2f ? perdu + Time.deltaTime : 0f; if (perdu > 2.5f) { perdu = 0f; Inviter(); }      // l'invite revient devant le joueur
            leve = MainLevee(J.mainDroite, ref droiteBasse) | MainLevee(J.mainGauche, ref gaucheBasse) ? leve + Time.deltaTime : 0f;
            if (leve > Tenue || J.interagir.WasPressedThisFrame()) { Salue = true; reponse.ouvert = false; StartCoroutine(Fin()); }
        }

        void Inviter() { var d = Vector3.ProjectOnPlane(J.tete.forward, Vector3.up).normalized; reponse.transform.position = new Vector3(Tete.x, Tete.y - .22f, Tete.z) + d * 1.5f; }

        /// <summary>Main visible, a hauteur du visage ou plus haut. Elle doit d'abord avoir ete vue plus bas : une main deja en l'air, ou mal suivie, ne salue pas.</summary>
        static bool MainLevee(Transform m, ref bool basse)
        {
            if (!m.TryGetComponent<Main>(out var h) || !h.Visible) return basse = false; float y = h.PoseTenue.position.y - Tete.y;
            if (y < -.25f) basse = true; return basse && y > -.12f;
        }

        /// <summary>Un salut de la foule : il monte, tient, redescend.</summary>
        IEnumerator Saluer(float tenu)
        {
            int moi = ++geste; Son(salut, centre.position + Vector3.up * 1.2f, .7f, 14f); float de = foule.salut;
            for (float t = 0f; t < 1.6f; t += Time.deltaTime) { if (moi != geste) yield break; foule.salut = Mathf.Lerp(de, 1f, t / 1.6f); yield return null; }
            foule.salut = 1f; yield return new WaitForSeconds(tenu);
            for (float t = 0f; t < 2f; t += Time.deltaTime) { if (moi != geste) yield break; foule.salut = 1f - t / 2f; yield return null; } foule.salut = 0f;
        }

        IEnumerator Fin()
        {
            StartCoroutine(Saluer(30f)); Dire("E6-04", .3f); yield return new WaitForSeconds(1.2f); if (Sons.Instance) Sons.Instance.JouerTexte(motif, 1.6f);
            yield return new WaitForSeconds(4.5f); ambiance.Imposer("Fin", 5f); yield return J.Eteindre(4.5f); yield return new WaitForSeconds(1f); if (Menu.Instance) yield return Menu.Instance.Generique(); J.Recommencer();
        }
    }
}
