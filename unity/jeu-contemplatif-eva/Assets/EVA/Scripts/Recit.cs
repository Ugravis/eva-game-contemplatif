using System.Collections;
using UnityEngine;

namespace Eva
{
    /// <summary>Base des recits de scene : repliques, sons, temps passe dans chaque zone. Place hors des zones, il reste actif tout le temps.</summary>
    public abstract class Recit : MonoBehaviour
    {
        public Ambiance ambiance;
        /// <summary>Temps passe dans chaque zone, en secondes, transitions et menu exclus.</summary>
        protected readonly float[] temps = new float[2];
        protected static readonly int IdCouleur = Shader.PropertyToID("_Couleur"), IdIntensite = Shader.PropertyToID("_Intensite"), IdEmission = Shader.PropertyToID("_EmissionColor"), IdBase = Shader.PropertyToID("_BaseColor"), IdReglage = Shader.PropertyToID("_CapsuleReglage");
        protected MaterialPropertyBlock bloc;

        protected static Joueur J => Joueur.Instance;
        /// <summary>Tete du joueur dans la scene.</summary>
        protected static Vector3 Tete => J ? J.tete.position : Vector3.zero;
        protected static void Dire(string id, float delai = 0f) { if (Textes.Instance) Textes.Instance.Dire(id, delai); }
        protected static AudioSource Son(AudioClip c, Vector3 p, float v = 1f, float portee = 14f) => Sons.Instance ? Sons.Instance.Jouer(c, p, v, portee) : null;
        protected static void Regler(string source, float v) { if (Sons.Instance) Sons.Instance.Regler(source, v); }
        protected static float Plat(Vector3 a, Vector3 b) { a.y = b.y = 0f; return Vector3.Distance(a, b); }

        /// <summary>La scene part toujours d'une lumiere normale, quoi que la precedente ait laisse.</summary>
        protected virtual void Awake() { bloc = new MaterialPropertyBlock(); foreach (var n in new[] { "_CapsuleRouge", "_CapsuleReglage", "_LampePos" }) Shader.SetGlobalVector(n, Vector4.zero); }
        protected virtual void OnEnable() => Joueur.Depart += Partir;
        protected virtual void OnDisable() => Joueur.Depart -= Partir;
        void Partir(string scene) { if (!string.IsNullOrEmpty(scene)) Quitter(scene); }
        /// <summary>Le joueur prend un teleporteur majeur.</summary>
        protected virtual void Quitter(string scene) { }

        protected virtual void Update()
        {
            if (!J || !J.Pret || J.ZoneActive > 1) return; int z = J.ZoneActive; float avant = temps[z]; temps[z] += Time.deltaTime; Vivre(z, avant, temps[z]);
        }
        /// <summary>A chaque image, joueur present dans la zone. avant, t : temps passe ici.</summary>
        protected abstract void Vivre(int zone, float avant, float t);
        protected static bool Passe(float seuil, float avant, float t) => avant < seuil && t >= seuil;

        protected void Lueur(Renderer r, float v) { r.enabled = v > .002f; bloc.Clear(); bloc.SetFloat(IdIntensite, v); r.SetPropertyBlock(bloc); }
        protected void Teinter(Renderer r, Color c) { r.enabled = c.a > .002f; bloc.Clear(); bloc.SetColor(IdCouleur, c); r.SetPropertyBlock(bloc); }
        protected static IEnumerator Duree(float d, System.Action<float> f) { for (float t = 0f; t < d; t += Time.deltaTime) { f(t / d); yield return null; } f(1f); }
    }
}
