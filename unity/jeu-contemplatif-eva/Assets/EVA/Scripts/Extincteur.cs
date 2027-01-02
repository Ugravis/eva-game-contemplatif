using UnityEngine;

namespace Eva
{
    /// <summary>L'extincteur crache de la poudre tant que la gachette est pressee, dans le sens de la main.</summary>
    public class Extincteur : MonoBehaviour
    {
        public Interactif objet; public ParticleSystem jet; public AudioClip son;
        [Tooltip("Sortie du jet, dans le repere de l'objet.")] public Vector3 buse = new Vector3(0f, .24f, 0f);
        public bool Crache { get; private set; }
        AudioSource voix; float frisson;

        void LateUpdate()
        {
            Crache = objet.Tenu && objet.Actif; var e = jet.emission; if (e.enabled != Crache) e.enabled = Crache;
            if (Crache)
            {
                var m = objet.Tenant; var avant = m ? m.PoseTenue.rotation * Vector3.forward : Joueur.Instance.tete.forward; var p = transform.TransformPoint(buse) + avant * .05f;
                jet.transform.SetPositionAndRotation(p, Quaternion.LookRotation(avant)); if (!jet.isPlaying) jet.Play();
                if (!Joue && Sons.Instance) voix = Sons.Instance.Jouer(son, p, .9f, 18f); if (Joue) voix.transform.position = p;
                if (m && Time.time > frisson) { frisson = Time.time + .06f; m.Vibrer(.35f, .07f); }
            }
            else if (Joue) { voix.volume = Mathf.MoveTowards(voix.volume, 0f, Time.deltaTime * 6f); if (voix.volume <= 0f) { voix.Stop(); voix = null; } }
        }
        bool Joue => voix && voix.isPlaying && voix.clip == son;
        void OnDisable() { Crache = false; if (!jet || !gameObject.scene.isLoaded) return; var e = jet.emission; e.enabled = false; }
    }
}
