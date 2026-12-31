using System;
using UnityEngine;

namespace Eva
{
    /// <summary>Un espace de 15 x 8 m. Son origine correspond toujours au centre de la salle reelle.</summary>
    [Serializable]
    public class Zone
    {
        public string nom;
        public Transform origine;
        [Tooltip("Objets affiches seulement quand le joueur est dans cette zone.")]
        public GameObject[] objets;
    }

    /// <summary>Decrit la scene au jeu : ses zones et le point de depart. Un seul par scene.</summary>
    public class SceneEva : MonoBehaviour
    {
        public static SceneEva Active { get; private set; }

        public GameObject prefabJoueur;
        [Tooltip("Position de depart dans la salle reelle (x, z), quand le jeu est lance sur cette scene.")]
        public Vector2 depart = new Vector2(0f, -6.1f);
        public Zone[] zones;

        void Awake()
        {
            Active = this;
            // Permet de lancer n'importe quelle scene directement depuis l'editeur.
            if (Joueur.Instance == null) Instantiate(prefabJoueur).name = prefabJoueur.name;
        }

        void Start()
        {
            // Au premier lancement ; ensuite c'est Joueur.Partir qui place le joueur.
            if (!Joueur.Instance.EnTransition) Joueur.Instance.EntrerDansZone(0);
        }

        public void Afficher(int index)
        {
            for (int i = 0; i < zones.Length; i++)
                foreach (var o in zones[i].objets) if (o) o.SetActive(i == index);
        }

        void OnDrawGizmos()
        {
            if (zones == null) return;
            Gizmos.color = new Color(.6f, .3f, 1f);
            foreach (var z in zones)
            {
                if (!z.origine) continue;
                Gizmos.matrix = z.origine.localToWorldMatrix;
                Gizmos.DrawWireCube(Vector3.up * 1.25f, new Vector3(Joueur.Largeur, 2.5f, Joueur.Longueur));
            }
        }
    }
}
