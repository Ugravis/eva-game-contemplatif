using System;
using UnityEngine;
using UnityEngine.Rendering;

namespace Eva
{
    /// <summary>
    /// Habitants de la cite : images plates animees. Chaque marcheur est vu de face, de trois quarts,
    /// de profil ou de dos selon son sens de marche et la place du joueur. Trois appels de rendu au
    /// total : un maillage par planche d'images (Marche_A, Marche_B, Gestes), refait a chaque image.
    /// </summary>
    public class Habitants : MonoBehaviour
    {
        [Serializable]
        public struct Marcheur
        {
            [Tooltip("Personnage, de 0 a 7 : quatre par planche.")]
            public int personnage;
            public int trajet;
            public float depart, vitesse, ecart;
        }

        [Serializable]
        public struct Installe
        {
            [Tooltip("Ligne de la planche des gestes.")]
            public int geste;
            public Vector3 position;
            [Tooltip("Ce que la personne regarde.")]
            public Vector3 regard;
        }

        public Circulation circulation;
        public Marcheur[] marcheurs;
        public Installe[] installes;
        [Tooltip("Marche_A, Marche_B, Gestes.")]
        public Material[] planches = new Material[3];
        public Transform sonde;

        // Mesures des planches, voir scenes/_commun/scripts/passants.py.
        const float Largeur = .97f, Hauteur = 1.94f, Pieds = .029f, Foulee = 1.25f;
        const float ImagesGeste = 5f;

        class Planche { public Mesh mesh; public Vector3[] v; public Vector2[] uv; public int n; }
        readonly Planche[] p = new Planche[3];
        int[] vues; bool[] miroirs;

        void Start()
        {
            vues = new int[marcheurs.Length]; miroirs = new bool[marcheurs.Length + installes.Length];
            int[] compte = { 0, 0, installes.Length };
            foreach (var m in marcheurs) compte[m.personnage / 4]++;
            for (int k = 0; k < 3; k++)
            {
                int n = compte[k]; var q = p[k] = new Planche { v = new Vector3[n * 4], uv = new Vector2[n * 4], mesh = new Mesh { name = "Habitants_" + k } };
                var t = new int[n * 6]; var normales = new Vector3[n * 4]; var c = new Color32[n * 4];
                for (int i = 0; i < n; i++)
                {
                    int a = i * 4, b = i * 6;
                    t[b] = a; t[b + 1] = a + 1; t[b + 2] = a + 2; t[b + 3] = a; t[b + 4] = a + 2; t[b + 5] = a + 3;
                }
                for (int i = 0; i < n * 4; i++) { normales[i] = Vector3.up; c[i] = new Color32(255, 255, 255, 255); }
                q.mesh.MarkDynamic(); q.mesh.vertices = q.v; q.mesh.uv = q.uv; q.mesh.normals = normales; q.mesh.colors32 = c; q.mesh.triangles = t;
                q.mesh.bounds = new Bounds(circulation.transform.position, Vector3.one * 4000f);
                var g = new GameObject(q.mesh.name); g.transform.SetParent(transform, false);
                g.AddComponent<MeshFilter>().sharedMesh = q.mesh;
                var r = g.AddComponent<MeshRenderer>(); r.sharedMaterial = planches[k]; r.shadowCastingMode = ShadowCastingMode.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; r.probeAnchor = sonde;
            }
        }

        void Update()
        {
            var oeil = Joueur.Instance ? Joueur.Instance.tete.position : Vector3.zero;
            float t = Time.time; p[0].n = p[1].n = p[2].n = 0;
            for (int i = 0; i < marcheurs.Length; i++)
            {
                var m = marcheurs[i]; float d = m.depart + t * m.vitesse;
                circulation.Lire(m.trajet, d, m.ecart, out var pos, out var dir);
                var vers = oeil - pos; vers.y = 0f; dir.y = 0f;
                var droite = Vector3.Cross(Vector3.up, -vers).normalized;
                float cote = Vector3.Dot(dir, droite), angle = Mathf.Atan2(Mathf.Abs(cote), Vector3.Dot(dir, vers.normalized)) * Mathf.Rad2Deg;
                // Marge autour des seuils : l'image ne doit pas hesiter entre deux angles.
                if (Mathf.Abs(angle - vues[i] * 45f) > 27f) vues[i] = Mathf.Clamp(Mathf.RoundToInt(angle / 45f), 0, 4);
                if (Mathf.Abs(cote) > .08f) miroirs[i] = cote < 0f;
                int h = m.personnage % 4, pose = Mathf.FloorToInt(Mathf.Repeat(d / Foulee, 1f) * 10f) % 10;
                Poser(p[m.personnage / 4], pos, droite, (h % 2 * 10 + pose) / 20f, 1f / 20f, h / 2 * 5 + vues[i], 10, miroirs[i], 1f + (i * 37 % 9 - 4) * .008f);
            }
            for (int i = 0; i < installes.Length; i++)
            {
                var m = installes[i]; int j = marcheurs.Length + i;
                var vers = oeil - m.position; vers.y = 0f; var droite = Vector3.Cross(Vector3.up, -vers).normalized;
                float cote = Vector3.Dot((m.regard - m.position).normalized, droite);
                if (Mathf.Abs(cote) > .08f) miroirs[j] = cote < 0f;
                int pose = Mathf.FloorToInt(t * ImagesGeste * (1f + i % 5 * .04f) + i * 5.3f) % 16;
                Poser(p[2], m.position, droite, pose / 16f, 1f / 16f, m.geste, 8, miroirs[j], 1f);
            }
            foreach (var q in p) { q.mesh.SetVertices(q.v, 0, q.v.Length, MeshUpdateFlags.DontRecalculateBounds); q.mesh.SetUVs(0, q.uv, 0, q.uv.Length, MeshUpdateFlags.DontRecalculateBounds); }
        }

        static void Poser(Planche q, Vector3 pos, Vector3 droite, float u0, float du, int ligne, int lignes, bool miroir, float taille)
        {
            const float bord = .0008f;
            int a = q.n++ * 4; var x = droite * (Largeur * .5f * taille); var bas = pos + Vector3.down * Pieds; var haut = bas + Vector3.up * (Hauteur * taille);
            q.v[a] = bas - x; q.v[a + 1] = haut - x; q.v[a + 2] = haut + x; q.v[a + 3] = bas + x;
            float g = u0 + bord, d = u0 + du - bord, v1 = 1f - (float)ligne / lignes - bord, v0 = 1f - (ligne + 1f) / lignes + bord;
            if (miroir) (g, d) = (d, g);
            q.uv[a] = new Vector2(g, v0); q.uv[a + 1] = new Vector2(g, v1); q.uv[a + 2] = new Vector2(d, v1); q.uv[a + 3] = new Vector2(d, v0);
        }
    }
}
