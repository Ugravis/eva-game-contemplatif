using System.Collections;
using UnityEngine;

namespace Eva
{
    /// <summary>Debut du jeu : ecrans en erreur, puis bouton qui ejecte la porte de la capsule.</summary>
    public class Capsule : MonoBehaviour
    {
        [Header("Ecrans en erreur")]
        public Renderer[] ecrans;

        [Header("Bouton")]
        public Transform bouton;
        public Renderer rendBouton;
        [Tooltip("Direction d'enfoncement, dans le monde.")]
        public Vector3 enfoncement = Vector3.down;
        public float distanceMain = .13f;

        [Header("Porte")]
        public Transform porte;
        public Vector3 poseEjectee;
        public Quaternion rotationEjectee = Quaternion.identity;
        public float dureeEjection = .9f;

        [Header("Limite tant que la porte est fermee (salle reelle)")]
        public Vector2 centre = new Vector2(0f, -6.1f);
        public float rayon = 1.1f;

        public bool Ouverte { get; private set; }

        MaterialPropertyBlock bloc;
        static readonly int Emission = Shader.PropertyToID("_EmissionColor");
        Color emissionEcran, emissionBouton;

        void Start()
        {
            bloc = new MaterialPropertyBlock();
            emissionEcran = ecrans[0].sharedMaterial.GetColor(Emission);
            emissionBouton = rendBouton.sharedMaterial.GetColor(Emission);
            Joueur.Instance.limiteCentre = centre;
            Joueur.Instance.limiteRayon = rayon;
        }

        void Update()
        {
            for (int i = 0; i < ecrans.Length; i++)
            {
                // Clignotement d'alarme regulier, avec de courtes coupures propres a chaque ecran.
                // Sous 3 Hz : au-dela, risque pour les personnes photosensibles.
                float alarme = Mathf.Repeat(Time.time * .9f + i * .25f, 1f) < .6f ? 1f : .25f;
                float panne = Mathf.PerlinNoise(Time.time * 1.7f, i * 7.3f) < .27f ? .1f : 1f;
                Emettre(ecrans[i], emissionEcran * (alarme * panne));
            }
            if (Ouverte) return;
            Emettre(rendBouton, emissionBouton * (1.2f + .8f * Mathf.Sin(Time.time * 4f)));
            var j = Joueur.Instance;
            if (!j.EnTransition && (Touche(j.mainGauche) || Touche(j.mainDroite) || (j.interagir.WasPressedThisFrame() && Vise(j.tete))))
                Ejecter();
        }

        bool Touche(Transform main) =>
            main && main.gameObject.activeInHierarchy && (Vector3.Distance(main.position, bouton.position) < distanceMain || BoutDuDoigt(main));

        bool BoutDuDoigt(Transform main) =>
            main.TryGetComponent<Main>(out var m) && m.Visible && Vector3.Distance(m.Bout, bouton.position) < .05f;

        bool Vise(Transform tete)
        {
            var d = bouton.position - tete.position;
            return d.magnitude < 2f && Vector3.Angle(tete.forward, d) < 35f;
        }

        void Emettre(Renderer r, Color c)
        {
            bloc.SetColor(Emission, c);
            r.SetPropertyBlock(bloc);
        }

        public void Ejecter()
        {
            if (Ouverte) return;
            Ouverte = true;
            StartCoroutine(Ejection());
        }

        IEnumerator Ejection()
        {
            Emettre(rendBouton, emissionBouton * .3f);
            var repos = bouton.position;
            for (float t = 0f; t < 1f; t += Time.deltaTime / .15f)
            {
                bouton.position = repos + enfoncement * (.02f * t);
                yield return null;
            }
            yield return new WaitForSeconds(.35f);

            var p0 = porte.position; var r0 = porte.rotation;
            for (float t = 0f; t < 1f; t += Time.deltaTime / dureeEjection)
            {
                var p = Vector3.Lerp(p0, poseEjectee, t);
                p.y += 1.6f * t * (1f - t);
                porte.SetPositionAndRotation(p, Quaternion.Slerp(r0, rotationEjectee, t));
                yield return null;
            }
            porte.SetPositionAndRotation(poseEjectee, rotationEjectee);
            Joueur.Instance.limiteRayon = 0f;
        }
    }
}
