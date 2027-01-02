using UnityEngine;

namespace Eva
{
    /// <summary>
    /// Plan roule : pris en main, il se deroule du cote oppose a la main qui le tient ; lache, il se referme. La feuille est un simple rectangle
    /// etire, son dessin suit ; un baton reste dans la main, l'autre s'eloigne et maigrit a mesure que le papier en sort.
    /// </summary>
    [DefaultExecutionOrder(60)]      // apres les mains
    public class Rouleau : MonoBehaviour
    {
        public Interactif objet; public Renderer feuille; public Transform baton; public AudioClip son; public float longueur = .46f, rayon = .020f, fin = .010f;
        const float Duree = 1.1f; static readonly int IdImage = Shader.PropertyToID("_Image_ST"); MaterialPropertyBlock bloc; float ouvert, montre = -1f, sens = -1f;
        /// <summary>De 0, roule, a 1, entierement deroule.</summary>
        public float Ouverture => ouvert;

        void Awake() { bloc = new MaterialPropertyBlock(); objet.revient = true; objet.Saisi += _ => { sens = objet.Tenant && objet.Tenant.gauche ? 1f : -1f; montre = -1f; if (Sons.Instance) Sons.Instance.Jouer(son, objet.Centre, .8f); }; Poser(); }

        void LateUpdate() { ouvert = Mathf.MoveTowards(ouvert, objet.Tenu ? 1f : 0f, Time.deltaTime / (objet.Tenu ? Duree : .35f)); if (ouvert != montre) Poser(); }

        void Poser()
        {
            montre = ouvert; float k = Mathf.SmoothStep(0f, 1f, ouvert), l = longueur * k, r = Mathf.Sqrt(Mathf.Lerp(rayon * rayon, fin * fin, k)); feuille.enabled = k > .01f;
            baton.localPosition = new Vector3(sens * (l + r * .5f), 0f, r * .6f); baton.localRotation = Quaternion.Euler(0f, sens * l / Mathf.Max(r, .005f) * Mathf.Rad2Deg, 0f); baton.localScale = new Vector3(r, 1f, r);
            var t = feuille.transform; t.localPosition = new Vector3(sens * l * .5f, 0f, 0f); t.localScale = new Vector3(Mathf.Max(l, .001f), 1f, 1f);
            // On voit d'abord la partie proche de la main ; le dessin n'est jamais en miroir.
            bloc.SetVector(IdImage, new Vector4(k, 1f, sens < 0f ? 1f - k : 0f, 0f)); feuille.SetPropertyBlock(bloc);
        }
    }
}
