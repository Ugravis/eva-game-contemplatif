using UnityEngine;

namespace Eva
{
    /// <summary>
    /// Lumiere d'un objet tenu, calculee par le shader du decor : aucune lumiere temps reel. La derniere prise gagne.
    /// La torche s'allume quand on la prend et le reste ; la pierre solaire ne luit que dans la main.
    /// </summary>
    public class Lampe : MonoBehaviour
    {
        public Interactif objet;
        [Tooltip("Place de la lumiere, dans le repere de l'objet. La torche eclaire vers y.")] public Vector3 place;
        [ColorUsage(false, true)] public Color couleur = Color.white;
        public float force = 1f, attenuation = 1f;
        [Tooltip("Demi-angle du cone. 0 : tout autour.")] public float angle;
        public bool resteAllumee;
        [Tooltip("Son de l'interrupteur, quand on l'allume ou l'eteint en main.")] public AudioClip clic;
        [Tooltip("Verre qui s'eclaire avec la lampe.")] public Renderer verre; [ColorUsage(false, true)] public Color couleurVerre;

        static Lampe active;
        static readonly int Pos = Shader.PropertyToID("_LampePos"), Dir = Shader.PropertyToID("_LampeDir"), Couleur = Shader.PropertyToID("_LampeCouleur"), Emission = Shader.PropertyToID("_EmissionColor");
        MaterialPropertyBlock bloc; float niveau; bool allumee;

        void Awake() { bloc = new MaterialPropertyBlock(); Verre(); objet.Saisi += _ => { active = this; allumee = true; }; objet.Lache += _ => allumee &= resteAllumee; objet.Actionne += _ => { allumee = !allumee; if (allumee) active = this; if (clic && Sons.Instance) Sons.Instance.Jouer(clic, transform.position, .6f); }; }
        void OnDisable() { niveau = 0f; allumee = false; Verre(); if (active == this) { active = null; Shader.SetGlobalVector(Pos, Vector4.zero); } }

        void LateUpdate()
        {
            float but = allumee && active == this ? 1f : 0f; if (niveau == 0f && but == 0f) return;
            niveau = Mathf.MoveTowards(niveau, but, Time.deltaTime / (angle > 0f ? .08f : .5f)); Verre(); if (active != this) return;
            var p = transform.TransformPoint(place); var d = transform.up;
            Shader.SetGlobalVector(Pos, new Vector4(p.x, p.y, p.z, niveau * force)); Shader.SetGlobalVector(Dir, new Vector4(d.x, d.y, d.z, angle > 0f ? Mathf.Cos(angle * Mathf.Deg2Rad) : -2f));
            Shader.SetGlobalVector(Couleur, new Vector4(couleur.r, couleur.g, couleur.b, attenuation));
        }
        void Verre() { if (!verre) return; bloc.SetColor(Emission, couleurVerre * niveau); verre.SetPropertyBlock(bloc); }
    }
}
