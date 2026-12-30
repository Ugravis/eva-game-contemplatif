// Dalle au sol : le joueur s'y tient debout une seconde pour passer à la zone suivante de la salle ou à la
// salle suivante. Pas de physique : on compare la position de la tête à la dalle (rien à calculer ailleurs).
// La dalle n'est armée qu'après que le joueur en est sorti une fois (on peut arriver dessus sans repartir).
using UnityEngine;

namespace SallesVR
{
    public enum ActionDalle { ZoneSuivante, SalleSuivante }

    public class DeclencheurSol : MonoBehaviour
    {
        public ActionDalle action = ActionDalle.SalleSuivante;
        [Tooltip("Pour ZoneSuivante : index de la zone d'arrivée")]
        public int zoneCible = 1;
        public float rayon = 0.75f;
        [Tooltip("Temps à rester debout sur la dalle, en secondes")]
        public float delai = 1f;
        [Tooltip("Rendu de la dalle (matériau SallesVR/Aura) : sa lueur monte pendant l'attente")]
        public Renderer visuel;

        static readonly int IdRemplissage = Shader.PropertyToID("_Remplissage");
        MaterialPropertyBlock bloc;
        bool arme;
        float temps = -1f;

        void Update()
        {
            var g = GestionSalles.Instance;
            if (g == null || g.Tete == null) return;
            if (g.EnTransition) { arme = false; Afficher(0f); return; }

            Vector3 d = g.Tete.position - transform.position;
            bool dessus = d.x * d.x + d.z * d.z < rayon * rayon && d.y > 0.3f && d.y < 2.6f;
            if (!dessus)
            {
                arme = true;
                if (temps != 0f) { temps = 0f; Afficher(0f); }
                return;
            }
            if (!arme) return;
            temps += Time.deltaTime;
            Afficher(Mathf.Clamp01(temps / delai));
            if (temps < delai) return;
            arme = false;
            temps = 0f;
            if (action == ActionDalle.SalleSuivante) g.SalleSuivante();
            else g.AllerZone(zoneCible);
        }

        void Afficher(float r)
        {
            if (visuel == null) return;
            bloc ??= new MaterialPropertyBlock();
            bloc.SetFloat(IdRemplissage, r);
            visuel.SetPropertyBlock(bloc);
        }
    }
}
