using UnityEngine;

namespace Eva
{
    /// <summary>
    /// Dalle de passage. S'active si le joueur y reste ; en sortir annule. Apres une arrivee,
    /// il faut quitter la dalle avant de pouvoir s'en servir.
    /// </summary>
    public class Teleporteur : MonoBehaviour
    {
        [Tooltip("Scene a charger. Vide : passage vers une autre zone de cette scene.")]
        public string scene = "";
        public int zoneDepart;
        public int zoneArrivee;
        public float rayon = .7f;
        public float duree = 2f;
        [Tooltip("Effet de la dalle (shader EVA/Teleporteur).")]
        public Renderer lueur;
        [Tooltip("Simple point d'arrivee : l'effet se dissipe, la dalle n'emmene nulle part.")]
        public bool arriveeSeule;

        /// <summary>Appelle le joueur : la dalle respire plus fort. De 0 a 1.</summary>
        [System.NonSerialized] public float appel;

        /// <summary>Avancement de la charge, de 0 a 1.</summary>
        public float Charge { get; private set; }

        const float DureeArrivee = 1.8f;
        bool arme, part;
        float arrivee, affiche = -1f;
        MaterialPropertyBlock bloc;
        static readonly int IdCharge = Shader.PropertyToID("_Charge"), IdArrivee = Shader.PropertyToID("_Arrivee"), IdRayon = Shader.PropertyToID("_Rayon"), IdVeille = Shader.PropertyToID("_Veille");

        void Awake()
        {
            bloc = new MaterialPropertyBlock();
            Eclairer();
        }

        void Update()
        {
            Avancer();
            Eclairer();
        }

        void Avancer()
        {
            var j = Joueur.Instance;
            if (!j || j.ZoneActive != zoneDepart) { arme = part = false; Charge = arrivee = 0f; return; }

            var e = j.tete.position - transform.position;
            float d = new Vector2(e.x, e.z).magnitude;
            if (j.EnTransition)
            {
                // Au depart la colonne reste pleine pendant le fondu ; a l'arrivee elle attend le joueur puis se dissipe.
                arme = false;
                if (!part) { Charge = 0f; arrivee = d < rayon + .3f ? 1f : 0f; }
                return;
            }
            part = false;
            arrivee = Mathf.Max(0f, arrivee - Time.deltaTime / DureeArrivee);
            if (arriveeSeule) return;
            if (!arme) { arme = d > rayon + .15f; Charge = 0f; return; }

            Charge = d < rayon ? Charge + Time.deltaTime / duree : Mathf.Max(0f, Charge - 2f * Time.deltaTime / duree);
            if (Charge < 1f) return;
            Charge = 1f; arme = false; part = true;
            j.Partir(scene, zoneArrivee);
        }

        void Eclairer()
        {
            if (!lueur) return;
            bool ici = Joueur.Instance && Joueur.Instance.ZoneActive == zoneDepart && (!arriveeSeule || arrivee > 0f);
            if (lueur.enabled != ici) lueur.enabled = ici;
            float souffle = appel * (.9f + .9f * Mathf.Sin(Time.time * 2.4f)); float etat = Charge + arrivee * 2f + souffle * 10f;
            if (!ici || etat == affiche) return;
            affiche = etat;
            bloc.SetFloat(IdCharge, Charge); bloc.SetFloat(IdArrivee, arrivee); bloc.SetFloat(IdRayon, rayon); bloc.SetFloat(IdVeille, arriveeSeule ? 0f : 1f + souffle);
            lueur.SetPropertyBlock(bloc);
        }

        void OnDrawGizmos()
        {
            Gizmos.color = new Color(.7f, .3f, 1f);
            Gizmos.DrawWireSphere(transform.position, rayon);
        }
    }
}
