using System;
using UnityEngine;

namespace Eva
{
    /// <summary>La table du parvis, couverte de sable. La main l'ecarte ; quand la moitie est degagee, le reste glisse tout seul.</summary>
    public class TableSable : MonoBehaviour
    {
        public float rayon = .57f, hauteurMain = .10f, largeurMain = .10f;
        public Color couleur = new Color(.86f, .47f, .17f);
        public AudioClip son;
        public Interactif touche;
        public MeshFilter sable;

        public event Action Degagee;
        public float Part { get; private set; }
        public bool Finie { get; private set; }

        const int N = 25;      // points par cote
        Mesh m; Color[] c; float[] but; Vector3[] v; float prochain; readonly Vector3[] avant = new Vector3[2];

        void Awake()
        {
            v = new Vector3[N * N]; var uv = new Vector2[N * N]; c = new Color[N * N]; but = new float[N * N]; var t = new int[(N - 1) * (N - 1) * 6]; int k = 0;
            for (int i = 0; i < N * N; i++)
            {
                float x = (i % N / (N - 1f) * 2 - 1) * rayon, z = (i / N / (N - 1f) * 2 - 1) * rayon, b = Mathf.PerlinNoise(x * 9 + 20, z * 9 + 7), d = Mathf.Max(Mathf.Abs(z) / .866f, Mathf.Abs(x) + Mathf.Abs(z) * .577f);      // hexagone de la dalle
                but[i] = Mathf.Clamp01((rayon * .98f - d) / .09f + (b - .5f) * .5f); if (d > rayon) but[i] = 0f;
                v[i] = new Vector3(x, .004f + .012f * b * but[i], z); uv[i] = new Vector2(x, z) * 1.4f; float o = .82f + .36f * (b - .5f); c[i] = new Color(couleur.r * o, couleur.g * o, couleur.b * o, but[i] * .97f);
            }
            for (int y = 0; y < N - 1; y++) for (int x = 0; x < N - 1; x++) { int a = y * N + x; foreach (int q in new[] { a, a + N, a + 1, a + 1, a + N, a + N + 1 }) t[k++] = q; }
            m = new Mesh { name = "Sable_Table" }; m.MarkDynamic(); m.vertices = v; m.uv = uv; m.colors = c; m.triangles = t; m.RecalculateBounds(); sable.sharedMesh = m;
            touche.Utilise += _ => { if (!MainLa()) Finir(); };      // sur PC, sans mains
        }

        static bool MainLa() { foreach (var t in new[] { Joueur.Instance.mainGauche, Joueur.Instance.mainDroite }) if (t.TryGetComponent<Main>(out var h) && h.Visible) return true; return false; }

        void Update()
        {
            var j = Joueur.Instance; if (!j || !j.Pret) return;
            if (!Finie)
            {
                Balayer(0, j.mainGauche); Balayer(1, j.mainDroite); float tot = 0f, reste = 0f;
                for (int i = 0; i < c.Length; i++) { tot += v[i].y > .0041f ? 1f : 0f; reste += v[i].y > .0041f ? but[i] : 0f; }
                Part = 1f - reste / Mathf.Max(1f, tot * .85f); if (Part > .5f) Finir();
            }
            bool change = false;
            for (int i = 0; i < c.Length; i++) { float a = Mathf.MoveTowards(c[i].a, but[i] * .97f, Time.deltaTime * (Finie ? .7f + .5f * (i % 7) / 7f : 5f)); if (a != c[i].a) { c[i].a = a; change = true; } }
            if (change) m.colors = c; else if (Finie) { sable.gameObject.SetActive(false); enabled = false; }
        }

        void Balayer(int k, Transform t)
        {
            if (!t.TryGetComponent<Main>(out var h) || !h.Visible) return;
            var paume = transform.InverseTransformPoint(h.PoseTenue.position); var doigt = transform.InverseTransformPoint(h.Bout); bool touche = false; float vitesse = (doigt - avant[k]).magnitude / Mathf.Max(Time.deltaTime, 1e-4f); avant[k] = doigt;
            foreach (var p in new[] { paume, doigt, (paume + doigt) * .5f })
            {
                if (p.y > hauteurMain || p.y < -.25f || new Vector2(p.x, p.z).magnitude > rayon + .1f) continue;
                for (int i = 0; i < c.Length; i++) { if (but[i] <= 0f) continue; float x = v[i].x - p.x, z = v[i].z - p.z, d = x * x + z * z; if (d < largeurMain * largeurMain) { but[i] = 0f; touche = true; } }
            }
            if (!touche || Time.time < prochain) return;
            prochain = Time.time + .28f; h.Vibrer(.12f, .05f); if (Sons.Instance && vitesse > .02f) Sons.Instance.Jouer(son, transform.position, .5f, 6f);
        }

        public void Finir() { if (Finie) return; Finie = true; for (int i = 0; i < but.Length; i++) but[i] = 0f; touche.ouvert = false; Degagee?.Invoke(); }
        void OnDestroy() { if (m) Destroy(m); }
    }
}
