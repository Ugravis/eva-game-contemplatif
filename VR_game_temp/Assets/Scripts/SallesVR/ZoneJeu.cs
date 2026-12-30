// Zone de jeu d'une salle : sol plat et dégagé de 10 x 12,5 m qui contient l'aire physique EVA de 10 x 12 m.
// Le transform est le centre de la zone, au sol ; son axe Z (avant) suit la longueur de 12,5 m.
using UnityEngine;

namespace SallesVR
{
    public class ZoneJeu : MonoBehaviour
    {
        public static readonly Vector2 AirePhysique = new Vector2(10f, 12f);
        [Tooltip("Largeur (X) et longueur (Z) de la zone virtuelle, en mètres")]
        public Vector2 taille = new Vector2(10f, 12.5f);

        void OnDrawGizmos()
        {
            Gizmos.matrix = transform.localToWorldMatrix;
            Gizmos.color = new Color(0.2f, 1f, 0.4f, 1f);
            Gizmos.DrawWireCube(new Vector3(0f, 0.02f, 0f), new Vector3(AirePhysique.x, 0f, AirePhysique.y));
            Gizmos.color = new Color(1f, 0.75f, 0.2f, 0.7f);
            Gizmos.DrawWireCube(new Vector3(0f, 1.1f, 0f), new Vector3(taille.x, 2.2f, taille.y));
            Gizmos.DrawLine(Vector3.zero, Vector3.forward * 2f);
        }
    }
}
