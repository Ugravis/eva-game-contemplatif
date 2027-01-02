using System.Collections;
using UnityEngine;

namespace Eva
{
    /// <summary>L'interieur du temple : le pupitre et sa revelation, les miroirs et le cristal, le depart vers la cite.</summary>
    public class RecitTemple : MonoBehaviour
    {
        public Interactif pupitre;
        public Interactif[] fresques;
        public Miroirs miroirs;
        public Renderer cristal, anneauColosse;
        public AudioClip choeur, quatrieme;
        [Tooltip("Coupes de l'autel, dans l'ordre du motif.")] public Interactif[] coupes;

        [Range(0, 1), Tooltip("Part de lumiere retiree a la nef quand le cristal n'est plus nourri.")] public float obscurite = .74f; public AudioClip extinction;

        static readonly int Emission = Shader.PropertyToID("_EmissionColor"), Reglage = Shader.PropertyToID("_CapsuleReglage");
        MaterialPropertyBlock bloc; Color violet; float lueur = 1f; bool dit, perdu; float dernier = -100f;

        void Start()
        {
            bloc = new MaterialPropertyBlock(); violet = cristal.sharedMaterial.GetColor(Emission);
            pupitre.Utilise += _ => { dit = true; Phrases(.5f); Textes.Instance.Dire("N-04", .6f); };
            for (int k = 0; k < coupes.Length; k++) { int c = k; coupes[k].Tape += _ => Note(c); }
            // Le cristal est nourri au depart : le choeur ne salue que son retour.
            miroirs.Change += oui => { if (!oui) { perdu = true; if (Sons.Instance) Sons.Instance.Jouer(extinction, cristal.transform.position, .6f, 40f); } else if (perdu) { perdu = false; StartCoroutine(Allumer()); } };
            Emettre(cristal, 2.6f); Emettre(anneauColosse, 2.4f);
        }
        void OnEnable() => Joueur.Depart += Partir;
        void OnDisable() => Joueur.Depart -= Partir;

        /// <summary>Les trois coupes jouees dans l'ordre du motif : un choeur repond, tres loin.</summary>
        void Note(int k)
        {
            suite = k == suite ? suite + 1 : k == 0 ? 1 : 0; if (suite < coupes.Length) return;
            suite = 0; StartCoroutine(Repondre());
        }
        int suite;
        IEnumerator Repondre() { yield return new WaitForSeconds(1.4f); if (Sons.Instance) Sons.Instance.Jouer(choeur, new Vector3(0f, 12f, 185f), .55f, 70f); foreach (var c in coupes) c.Briller(4f); if (Textes.Instance) Textes.Instance.Dire("N-08", 1.5f); }

        static void Phrases(float d) { if (!Textes.Instance) return; Textes.Instance.Dire("N-02", d); Textes.Instance.Dire("N-03", d); }

        IEnumerator Allumer()
        {
            if (Time.time - dernier < 12f) yield break;      // jouer avec les miroirs ne relance pas le choeur sans arret
            dernier = Time.time;
            if (Sons.Instance) Sons.Instance.Jouer(choeur, cristal.transform.position, .9f, 60f);
            yield return new WaitForSeconds(1.2f);
            foreach (var f in fresques) { f.Briller(6f); yield return new WaitForSeconds(.35f); }
            if (Textes.Instance) Textes.Instance.Dire("N-05", 1f);
        }

        /// <summary>Le cristal eclaire la nef. Apres Introduction, qui remet ce reglage a zero chaque image hors de la capsule.</summary>
        void LateUpdate() { var j = Joueur.Instance; if (lueur < 1f && j && j.ZoneActive == 1) Shader.SetGlobalVector(Reglage, new Vector4(obscurite * Mathf.SmoothStep(0f, 1f, 1f - lueur), 0f)); }

        void Update()
        {
            float v = Mathf.MoveTowards(lueur, miroirs.Atteint ? 1f : 0f, Time.deltaTime / 1.5f); if (v == lueur) return; lueur = v;
            Emettre(cristal, Mathf.Lerp(.10f, 2.6f, v)); Emettre(anneauColosse, Mathf.Lerp(.08f, 2.4f, Mathf.Clamp01(v * 2f - 1f)));
        }
        void Emettre(Renderer r, float k) { bloc.SetColor(Emission, violet * k); r.SetPropertyBlock(bloc); }

        /// <summary>Passage vers la cite. L'appel entendu par le cristal ne doit pas etre manque : si le pupitre n'a pas servi, elle est dite ici.</summary>
        void Partir(string scene)
        {
            if (string.IsNullOrEmpty(scene) || !scene.StartsWith("S2") || !Textes.Instance) return;
            if (Sons.Instance) Sons.Instance.JouerTexte(quatrieme, 1.4f);
            if (!dit) { dit = true; Phrases(.6f); Textes.Instance.Dire("N-04", .65f); }
            Textes.Instance.Dire("N-07", .7f);
        }
    }
}
