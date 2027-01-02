using System;
using UnityEngine;

namespace Eva
{
    /// <summary>Ce que l'on entend dans chaque lieu de la scene. Joue par <see cref="Sons"/>. Un seul par scene.</summary>
    public class Ambiance : MonoBehaviour
    {
        [Serializable]
        public class Source
        {
            public string nom;
            public Transform place;
            public AudioClip[] sons;
            [Range(0, 1)] public float volume = .5f;
            [Tooltip("Distance ou l'on n'entend plus rien, en metres.")] public float portee = 12f;
            public bool boucle = true;
            [Tooltip("Sans boucle : attente au hasard entre deux sons, en secondes.")] public Vector2 attente = new Vector2(8f, 15f);
            [Tooltip("Sans boucle : ecart au hasard autour de la place.")] public float dispersion;
        }

        [Serializable]
        public class Lieu
        {
            public string nom;
            [Tooltip("Zone de la scene ; -1 si le recit choisit ce lieu lui-meme.")] public int zone = -1;
            public AudioClip musique, fond;
            [Range(0, 1)] public float volumeMusique = .7f, volumeFond = .5f;
            [Tooltip("Decoche : la musique attend un evenement (Sons.LancerMusique).")] public bool musiqueDesLArrivee = true;
            public AudioReverbPreset salle = AudioReverbPreset.Off;
            public Source[] sources = new Source[0];
        }

        public Lieu[] lieux = new Lieu[0];
        /// <summary>Quand il est rempli, ce lieu remplace celui de la zone (capsule fermee, par exemple).</summary>
        [NonSerialized] public string impose = "";
        string actuel;

        void Update()
        {
            var j = Joueur.Instance; if (!j || !Sons.Instance || (impose == "" && !SceneEva.Active)) return;
            foreach (var l in lieux)
            {
                if (impose != "" ? l.nom != impose : l.zone != j.ZoneActive) continue;
                if (l.nom != actuel) { Sons.Instance.Aller(l); actuel = l.nom; }
                return;
            }
        }

        public void Imposer(string nom, float fondu = 4f)
        {
            impose = nom; if (nom == "" || !Sons.Instance) return;
            foreach (var l in lieux) if (l.nom == nom) { Sons.Instance.Aller(l, fondu); actuel = nom; }
        }
    }
}
