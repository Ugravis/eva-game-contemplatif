using UnityEngine;

namespace Eva
{
    /// <summary>L'eau au bord des dalles : une main qui la frole fait des ronds et un clapotis.</summary>
    public class Eau : MonoBehaviour
    {
        public float niveau = -.095f; public Renderer[] ronds; public AudioClip[] sons;
        static readonly int Intensite = Shader.PropertyToID("_Intensite");
        MaterialPropertyBlock bloc; float[] ages, tailles; int suivant; readonly float[] prochain = new float[2]; readonly Vector3[] avant = new Vector3[2];
        /// <summary>Nombre de ronds lances, pour les essais.</summary>
        public int Lances { get; private set; }

        void Awake() { bloc = new MaterialPropertyBlock(); ages = new float[ronds.Length]; tailles = new float[ronds.Length]; for (int k = 0; k < ages.Length; k++) { ages[k] = 9f; ronds[k].enabled = false; } }

        void Update()
        {
            var j = Joueur.Instance; if (!j || !j.Pret) return;
            Froler(0, j.mainGauche); Froler(1, j.mainDroite);
            for (int k = 0; k < ages.Length; k++)
            {
                if (ages[k] > 1.8f) { ronds[k].enabled = false; continue; }
                ages[k] += Time.deltaTime; float a = ages[k] / 1.8f; ronds[k].enabled = true; ronds[k].transform.localScale = Vector3.one * ((.08f + .55f * Mathf.Sqrt(a)) * tailles[k]); bloc.SetFloat(Intensite, (1f - a) * (1f - a) * .8f); ronds[k].SetPropertyBlock(bloc);
            }
        }

        void Froler(int k, Transform t)
        {
            if (!t.TryGetComponent<Main>(out var m) || !m.Visible) return;
            var p = m.Bout; float v = (p - avant[k]).magnitude / Mathf.Max(Time.deltaTime, 1e-4f); avant[k] = p;
            if (p.y > niveau + .07f || p.y < niveau - .25f || Time.time < prochain[k] || v < .03f) return;
            if (Physics.Raycast(new Vector3(p.x, .4f, p.z), Vector3.down, out var h, 1f) && h.point.y > niveau + .02f) return;      // une dalle, pas l'eau
            prochain[k] = Time.time + Mathf.Lerp(.5f, .18f, v); Lancer(p, 1f);
            m.Vibrer(.1f, .04f); if (Sons.Instance) Sons.Instance.Jouer(sons[Random.Range(0, sons.Length)], p, Mathf.Clamp(.25f + v * .4f, .25f, .8f), 6f);
        }

        void Lancer(Vector3 p, float taille) { ages[suivant] = 0f; tailles[suivant] = taille; ronds[suivant].transform.position = new Vector3(p.x, niveau + .006f, p.z); suivant = (suivant + 1) % ronds.Length; Lances++; }

        /// <summary>Rond demande par un autre objet (la barque), avec ou sans clapotis.</summary>
        public void Rond(Vector3 p, float taille, bool bruit) { Lancer(p, taille); if (bruit && Sons.Instance) Sons.Instance.Jouer(sons[Random.Range(0, sons.Length)], p, .8f, 10f); }
    }
}
