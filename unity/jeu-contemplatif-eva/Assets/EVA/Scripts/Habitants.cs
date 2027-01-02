using System;
using UnityEngine;
using UnityEngine.Rendering;

namespace Eva
{
    /// <summary>
    /// Personnes dessinees en images plates animees : habitants de la cite, silhouettes figees de la lune, cortege du temple des airs.
    /// Chacune est vue de face, de trois quarts, de profil ou de dos selon son sens et la place du joueur, et s'efface quand il la traverse.
    /// Leur image tremble comme un reflet dans l'eau (EVA/Habitant) : ils sont la sans etre la.
    /// Un seul maillage, donc un seul appel de rendu, par planche d'images.
    /// </summary>
    public class Habitants : MonoBehaviour
    {
        /// <summary>Une planche d'images. Mesures : scenes/_commun/scripts/passants.py.</summary>
        [Serializable]
        public class Planche
        {
            public Material materiau;
            public int colonnes = 20, lignes = 10;
            [Tooltip("Taille d'une case, en metres, et hauteur des pieds dans la case.")] public float largeur = .97f, hauteur = 1.94f, pieds = .029f;
            [Tooltip("Sommet du crane dans chaque case, de 0 a 1. Mesure par ConstruireScenes.Preparer.")] public float[] sommets = new float[0];
        }

        [Serializable]
        public struct Marcheur
        {
            public int planche;
            [Tooltip("Premiere case du personnage. Ensuite : 10 poses par vue, une vue toutes les 20 cases.")] public int debut;
            public int trajet;
            public float depart, vitesse, ecart;
            [Tooltip("Porte une lanterne : lueur douce autour.")] public bool lanterne;
        }

        public enum Jeu { Boucle, AllerRetour, Prosternation, Salut }

        [Serializable]
        public struct Installe
        {
            public int planche, debut;
            [Tooltip("Nombre de cases d'une vue a la suivante. 0 : une seule vue.")] public int pasVue;
            public int images; public float cadence; public Jeu jeu;
            public Vector3 position;
            [Tooltip("Ce que la personne regarde.")] public Vector3 regard;
            public float taille;
            public bool lanterne;
            [Tooltip("N'existe que pour le joueur : suit « apparition » et le regarde.")] public bool figure;
        }

        public Circulation circulation;
        public Planche[] planches = new Planche[0];
        public Marcheur[] marcheurs = new Marcheur[0];
        public Installe[] installes = new Installe[0];
        public Transform sonde;
        [Tooltip("Lueur des lanternes. Vide : aucune.")] public Material lueur;
        /// <summary>Presence des figures, de 0 a 1.</summary>
        [NonSerialized] public float apparition;
        /// <summary>Jeu Salut : de 0 (au repos) a 1 (tous saluent). Chacun part un peu apres son voisin.</summary>
        [NonSerialized] public float salut;

        const float Foulee = 1.25f, Traverse = .40f, Visible = 1.15f, Halo = .48f;
        // Hauteur d'une lame d'eau : elle grandit avec la distance pour rester large de quelques pixels, sinon elle scintille.
        const float LameMin = .019f, LameMax = .085f, LameParMetre = .0042f;

        class Lot { public Mesh mesh; public Vector3[] v; public Vector2[] uv; public Vector4[] cadre, corps; public Color32[] c; public int n; }
        Lot[] lots; Lot halos; int[] vues; bool[] miroirs;

        void Start()
        {
            int total = marcheurs.Length + installes.Length; vues = new int[total]; miroirs = new bool[total];
            var compte = new int[planches.Length]; int lumieres = 0;
            foreach (var m in marcheurs) { compte[m.planche]++; if (m.lanterne) lumieres++; }
            foreach (var i in installes) { compte[i.planche]++; if (i.lanterne) lumieres++; }
            lots = new Lot[planches.Length]; for (int k = 0; k < lots.Length; k++) lots[k] = Creer("Habitants_" + k, compte[k], planches[k].materiau);
            if (lueur && lumieres > 0) halos = Creer("Habitants_Lueurs", lumieres, lueur);
        }

        Lot Creer(string nom, int n, Material mat)
        {
            var q = new Lot { v = new Vector3[n * 4], uv = new Vector2[n * 4], c = new Color32[n * 4], mesh = new Mesh { name = nom } }; if (n == 0) return q; if (mat != lueur) { q.cadre = new Vector4[n * 4]; q.corps = new Vector4[n * 4]; }
            var t = new int[n * 6]; var normales = new Vector3[n * 4];
            for (int i = 0; i < n; i++)
            {
                int a = i * 4, b = i * 6; for (int k = 0; k < 4; k++) normales[a + k] = Vector3.up;
                t[b] = a; t[b + 1] = a + 1; t[b + 2] = a + 2; t[b + 3] = a; t[b + 4] = a + 2; t[b + 5] = a + 3;
            }
            q.mesh.MarkDynamic(); q.mesh.vertices = q.v; q.mesh.uv = q.uv; q.mesh.normals = normales; q.mesh.colors32 = q.c; q.mesh.triangles = t; q.mesh.bounds = new Bounds(Vector3.zero, Vector3.one * 4000f);
            var g = new GameObject(nom); g.transform.SetParent(transform, false); g.transform.SetPositionAndRotation(Vector3.zero, Quaternion.identity); g.AddComponent<MeshFilter>().sharedMesh = q.mesh;
            var r = g.AddComponent<MeshRenderer>(); r.sharedMaterial = mat; r.shadowCastingMode = ShadowCastingMode.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; r.probeAnchor = sonde; return q;
        }

        void Update()
        {
            var oeil = Joueur.Instance ? Joueur.Instance.tete.position : Vector3.zero;
            float t = Time.time; foreach (var q in lots) q.n = 0; if (halos != null) halos.n = 0;
            for (int i = 0; i < marcheurs.Length; i++)
            {
                var m = marcheurs[i]; float d = m.depart + t * m.vitesse;
                circulation.Lire(m.trajet, d, m.ecart, out var pos, out var dir); var droite = Orienter(i, oeil, pos, dir);
                int pose = Mathf.FloorToInt(Mathf.Repeat(d / Foulee, 1f) * 10f) % 10;
                Poser(m.planche, pos, droite, oeil, dir, m.debut + vues[i] * 20 + pose, miroirs[i], 1f + (i * 37 % 9 - 4) * .008f, 1f, circulation.Presence(m.trajet, d), m.lanterne);
            }
            for (int i = 0; i < installes.Length; i++)
            {
                var m = installes[i]; int j = marcheurs.Length + i; float la = m.figure ? apparition : 1f; var dir = (m.figure ? oeil : m.regard) - m.position; dir.y = 0f;
                var droite = Orienter(j, oeil, m.position, dir.normalized); float rythme = t * m.cadence * (1f + i % 5 * .04f) + i * 5.3f; int pose = 0;
                if (m.jeu == Jeu.Boucle) pose = Mathf.FloorToInt(rythme) % m.images;
                else if (m.jeu == Jeu.AllerRetour) { int n = Mathf.Max(1, m.images * 2 - 2); pose = Mathf.FloorToInt(rythme) % n; if (pose >= m.images) pose = n - pose; }
                else if (m.jeu == Jeu.Salut) pose = Mathf.RoundToInt(Mathf.Clamp01(salut * 1.7f - i * 7 % 10 * .07f) * (m.images - 1));
                else      // debout, descend, reste le front au sol, se releve
                {
                    float c = Mathf.Repeat(t + i * 3.7f, 17f); float f = c < 4f ? 0f : c < 6.4f ? (c - 4f) / 2.4f : c < 13f ? 1f : c < 15.8f ? 1f - (c - 13f) / 2.8f : 0f; pose = Mathf.RoundToInt(f * (m.images - 1));
                }
                // Respiration : a peine visible, mais l'image ne parait pas morte.
                Poser(m.planche, m.position, droite, oeil, dir.normalized, m.debut + (m.pasVue > 0 ? vues[j] * m.pasVue : 0) + pose, miroirs[j], m.taille, m.jeu == Jeu.Boucle && m.images > 1 ? 1f : 1f + .005f * Mathf.Sin(t * 1.3f + i * 2.1f), la, m.lanterne, m.jeu == Jeu.AllerRetour ? .022f * Mathf.Sin(t * .9f + i * 1.7f) : 0f);
            }
            foreach (var q in lots) Envoyer(q); if (halos != null) Envoyer(halos);
        }

        static void Envoyer(Lot q)
        {
            if (q.v.Length == 0) return; const MeshUpdateFlags f = MeshUpdateFlags.DontRecalculateBounds;
            q.mesh.SetVertices(q.v, 0, q.v.Length, f); q.mesh.SetUVs(0, q.uv, 0, q.uv.Length, f); q.mesh.SetColors(q.c, 0, q.c.Length, f);
            if (q.cadre != null) { q.mesh.SetUVs(1, q.cadre, 0, q.cadre.Length, f); q.mesh.SetUVs(2, q.corps, 0, q.corps.Length, f); }
        }

        /// <summary>Choisit la vue et le cote ; rend la droite de l'image, face au joueur.</summary>
        Vector3 Orienter(int i, Vector3 oeil, Vector3 pos, Vector3 dir)
        {
            var vers = oeil - pos; vers.y = 0f; dir.y = 0f; var droite = Vector3.Cross(Vector3.up, -vers).normalized;
            float cote = Vector3.Dot(dir, droite), angle = Mathf.Atan2(Mathf.Abs(cote), Vector3.Dot(dir, vers.normalized)) * Mathf.Rad2Deg;
            // Marge autour des seuils : l'image ne doit pas hesiter entre deux angles.
            if (Mathf.Abs(angle - vues[i] * 45f) > 27f) vues[i] = Mathf.Clamp(Mathf.RoundToInt(angle / 45f), 0, 4);
            if (Mathf.Abs(cote) > .08f) miroirs[i] = cote < 0f; return droite;
        }

        void Poser(int planche, Vector3 pos, Vector3 droite, Vector3 oeil, Vector3 dir, int image, bool miroir, float taille, float souffle, float presence, bool lanterne, float balance = 0f)
        {
            const float bord = .0008f; var p = planches[planche]; var q = lots[planche]; int a = q.n++ * 4;
            // Le joueur n'est pas la pour eux : il les traverse, et ils s'effacent a son passage.
            var e = oeil - pos; e.y = 0f; presence *= Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(Traverse, Visible, e.magnitude));
            var x = droite * (p.largeur * .5f * taille); var bas = pos + Vector3.down * (p.pieds * taille); var haut = bas + Vector3.up * (p.hauteur * taille * souffle) + droite * balance;
            if (presence <= .01f) x = Vector3.zero;
            q.v[a] = bas - x; q.v[a + 1] = haut - x; q.v[a + 2] = haut + x; q.v[a + 3] = bas + x;
            int col = image % p.colonnes, lig = image / p.colonnes; float g = (float)col / p.colonnes + bord, d = (col + 1f) / p.colonnes - bord, v1 = 1f - (float)lig / p.lignes - bord, v0 = 1f - (lig + 1f) / p.lignes + bord;
            if (miroir) (g, d) = (d, g);
            q.uv[a] = new Vector2(0, 0); q.uv[a + 1] = new Vector2(0, 1); q.uv[a + 2] = new Vector2(1, 1); q.uv[a + 3] = new Vector2(1, 0);
            var cadre = new Vector4(g, v0, d - g, v1 - v0); float lame = Mathf.Clamp((oeil - pos).magnitude * LameParMetre, LameMin, LameMax) / p.hauteur;
            var corps = new Vector4(image < p.sommets.Length ? p.sommets[image] : .9f, lame, a * .37f % 6.28f, p.largeur); for (int k = 0; k < 4; k++) { q.cadre[a + k] = cadre; q.corps[a + k] = corps; }
            var c = new Color32(255, 255, 255, (byte)(255 * presence)); for (int k = 0; k < 4; k++) q.c[a + k] = c;
            if (!lanterne || halos == null) return;
            // La lanterne est tenue devant : sur l'image, elle se decale du cote de la marche.
            var l = pos + Vector3.up * (1.18f * taille) + droite * (Vector3.Dot(dir, droite) * .34f) + e.normalized * .08f; a = halos.n++ * 4; x = droite * Halo; var y = Vector3.up * Halo;
            halos.v[a] = l - x - y; halos.v[a + 1] = l - x + y; halos.v[a + 2] = l + x + y; halos.v[a + 3] = l + x - y; halos.uv[a] = new Vector2(0, 0); halos.uv[a + 1] = new Vector2(0, 1); halos.uv[a + 2] = new Vector2(1, 1); halos.uv[a + 3] = new Vector2(1, 0);
            c.a = (byte)(255 * presence * (.82f + .18f * Mathf.Sin(Time.time * 2.3f + a))); for (int k = 0; k < 4; k++) halos.c[a + k] = c;
        }
    }
}
