// Racine d'une salle VR (scène chargée par GestionSalles). Généré par Assets/Editor/SallesVR/ConstructeurSalles.cs.
// Lancer le jeu depuis la scène d'une salle (éditeur) ouvre la scène « Jeu » et démarre dans cette salle.
using UnityEngine;
using UnityEngine.SceneManagement;

namespace SallesVR
{
    public class SalleVR : MonoBehaviour
    {
        [Tooltip("Zones de jeu de 10 x 12,5 m, dans l'ordre de visite")]
        public ZoneJeu[] zones;
        [Tooltip("Distance d'affichage (plan de coupe lointain de la caméra), en mètres")]
        public float distanceVue = 300f;
        [Tooltip("Point de départ dans l'aire de jeu (position relative au centre de la première zone), pour le test sur PC")]
        public Vector3 departLocal = new Vector3(0f, 0f, -4.75f);

        void Start()
        {
            if (GestionSalles.Instance != null) return;
            GestionSalles.SalleDemandee = gameObject.scene.name;
            SceneManager.LoadScene(GestionSalles.SceneJeu);
        }
    }
}
