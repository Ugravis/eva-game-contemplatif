using System.Collections;
using UnityEngine;

namespace Eva
{
    /// <summary>
    /// La barque echouee flotte encore. Quand on la pousse, elle roule franchement, l'eau s'ecarte, et des lueurs violettes
    /// s'en echappent vers l'anneau : le chemin de ceux qui sont partis.
    /// </summary>
    public class Barque : MonoBehaviour
    {
        public Interactif objet; public Eau eau; public ParticleSystem lueurs; public AudioClip sonLueurs;
        [Tooltip("Bord de l'eau autour de la coque, dans le monde.")] public Vector3[] bords = new Vector3[0];
        /// <summary>Inclinaison due a la poussee, en degres.</summary>
        public float Angle => angle;
        float angle, vitesse, glisse, pousse; Quaternion repos; Vector3 place;

        void Awake() { repos = transform.rotation; place = transform.position; objet.Utilise += _ => { vitesse += 30f; pousse = 1f; StopAllCoroutines(); StartCoroutine(Reponse()); }; }
        void OnDisable() { StopAllCoroutines(); angle = vitesse = glisse = pousse = 0f; }

        IEnumerator Reponse()
        {
            foreach (var h in new[] { Joueur.Instance.mainGauche, Joueur.Instance.mainDroite }) if (h.TryGetComponent<Main>(out var m) && objet.Distance(m.Paume) < .3f) m.Vibrer(.6f, .25f);
            for (int k = 0; k < bords.Length; k++) { yield return new WaitForSeconds(.18f); eau.Rond(bords[k], 2.6f, k % 2 == 0); }
            if (Textes.Instance) Textes.Instance.Dire("N-09", 2.6f);
            yield return new WaitForSeconds(.4f); if (Sons.Instance) Sons.Instance.Jouer(sonLueurs, transform.position + Vector3.up, .9f, 25f);
            for (int k = 0; k < 14; k++) { lueurs.Emit(3); yield return new WaitForSeconds(.12f); }
            for (int k = 0; k < bords.Length; k++) { eau.Rond(bords[k], 1.8f, false); yield return new WaitForSeconds(.3f); }
        }

        void Update()
        {
            float dt = Mathf.Min(Time.deltaTime, .05f); vitesse += (-6f * angle - .6f * vitesse) * dt; angle += vitesse * dt;
            pousse = Mathf.MoveTowards(pousse, 0f, dt / 1.2f); glisse = Mathf.Lerp(glisse, pousse > 0f ? .10f : 0f, 1f - Mathf.Exp(-(pousse > 0f ? 2.5f : .6f) * dt));
            float t = Time.time; transform.SetPositionAndRotation(place + new Vector3(-glisse, .02f * Mathf.Sin(t * .7f) + .004f * angle * Mathf.Sin(t * 2.1f), 0f), Quaternion.AngleAxis(angle + 1.4f * Mathf.Sin(t * .55f), Vector3.right) * repos);
        }
    }
}
