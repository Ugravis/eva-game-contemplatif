using System.Collections;
using UnityEngine;

namespace Eva
{
    /// <summary>Debut du jeu : ecrans en erreur, puis porte de la capsule ejectee.
    /// Le bouton est un <see cref="Interactif"/>, pose par ConstruireNarration.</summary>
    public class Capsule : MonoBehaviour
    {
        [Header("Ecrans en erreur")]
        public Renderer[] ecrans;

        [Tooltip("Bouton de chaque ecran, dans le meme ordre. Peut etre vide.")]
        public Interactif[] touches;

        [Header("Bouton")]
        public Transform bouton;
        public Renderer rendBouton;
        [Tooltip("Direction d'enfoncement, dans le monde.")]
        public Vector3 enfoncement = Vector3.down;

        [Header("Porte")]
        public Transform porte;
        public Vector3 poseEjectee;
        public Quaternion rotationEjectee = Quaternion.identity;
        [Tooltip("Attente entre le bouton et le depart de la porte : verrous, air, silence.")]
        public float attente = 8.5f;
        public float dureeEjection = 1.6f;

        [Header("Limite tant que la porte est fermee (salle reelle)")]
        public Vector2 centre = new Vector2(0f, -6.1f);
        public float rayon = 1.1f;

        public bool Ouverte { get; private set; }
        /// <summary>Vrai une fois la porte au sol : le passage est libre.</summary>
        public bool Libre { get; private set; }
        /// <summary>Force du battement du bouton ; montee quand le joueur n'avance pas.</summary>
        [System.NonSerialized] public float insistance = 1f;
        /// <summary>Etapes de l'ejection, pour les sons et la suite du recit.</summary>
        public event System.Action Enfoncee, Partie, Posee;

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
            // Coupes pendant l'ejection seulement : une fois la porte au sol, la capsule garde un reste de courant.
            for (int i = 0; i < ecrans.Length && (!Ouverte || Libre); i++)
            {
                // Clignotement d'alarme regulier, avec de courtes coupures propres a chaque ecran.
                // Sous 3 Hz : au-dela, risque pour les personnes photosensibles.
                float alarme = Mathf.Repeat(Time.time * .9f + i * .25f, 1f) < .6f ? 1f : .25f;
                float panne = Mathf.PerlinNoise(Time.time * 1.7f, i * 7.3f) < .27f ? .1f : 1f;
                // Un ecran touche reste plein et plus vif pendant sa reponse.
                float touche = touches != null && i < touches.Length && touches[i] ? touches[i].Eclat : 0f;
                Emettre(ecrans[i], emissionEcran * (Mathf.Lerp(alarme * panne, 1f, touche) * (1f + touche)));
            }
            if (Ouverte) return;
            Emettre(rendBouton, emissionBouton * (insistance * (1.2f + .8f * Mathf.Sin(Time.time * 4f))));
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
            Eteindre(); Enfoncee?.Invoke();
            yield return new WaitForSeconds(attente);      // le bouton reste enfonce, voir RecitScene1

            Partie?.Invoke();
            var p0 = porte.position; var r0 = porte.rotation;
            for (float t = 0f; t < 1f; t += Time.deltaTime / dureeEjection)
            {
                var p = Vector3.Lerp(p0, poseEjectee, t);
                p.y += 2.2f * t * (1f - t);
                porte.SetPositionAndRotation(p, Quaternion.Slerp(r0, rotationEjectee, t));
                yield return null;
            }
            Liberer(); Posee?.Invoke();
        }

        void Eteindre() { foreach (var e in ecrans) Emettre(e, Color.black); Emettre(rendBouton, emissionBouton * .3f); }
        void Liberer() { Libre = true; porte.SetPositionAndRotation(poseEjectee, rotationEjectee); Joueur.Instance.limiteRayon = 0f; }

        /// <summary>Etat d'apres l'ejection, sans la jouer : pour lancer seul le devoilement.</summary>
        public void Ouvrir() { if (Libre) return; StopAllCoroutines(); Ouverte = true; Eteindre(); Liberer(); Posee?.Invoke(); }
    }
}
