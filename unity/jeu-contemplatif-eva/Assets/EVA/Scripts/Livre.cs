using System.Collections;
using TMPro;
using UnityEngine;

namespace Eva
{
    /// <summary>
    /// Un livre a lire, pour qui veut aller plus loin. Il s'ouvre quand on le prend et garde sa page : lache, il se pose a plat la ou on le laisse, ouvert ou ferme comme il etait.
    /// En bas des pages, dans les coins, « Page precedente » et « Page suivante » ; en haut a droite, « Fermer » : on les touche du doigt.
    /// La gachette tourne aussi la page, ferme le livre apres la derniere, et le rouvre.
    /// Tenu, il passe devant les bulles et les textes : il marque l'image (pochoir) la ou il est, et l'interface s'efface a ces endroits.
    /// Repere : pages vers -z, reliure en x = 0, page de droite vers +x.
    /// </summary>
    public class Livre : MonoBehaviour
    {
        /// <summary>Livre ouvert dans une main en ce moment, ou rien.</summary>
        public static Livre EnLecture { get; private set; }

        public Interactif objet;
        [Tooltip("Moitie gauche et feuille qui tourne : elles pivotent autour de la reliure.")] public Transform couverture, feuille;
        public TextMeshPro gauche, droite, recto, verso;
        [Tooltip("Mots a toucher. Les deux derniers sont des copies sur la feuille qui tourne.")] public TextMeshPro precedente, suivante, fermer, precedenteFeuille, suivanteFeuille;
        [Tooltip("Couverture et feuille : toujours eclairees comme la page de droite, pour que rien ne change de lumiere en tournant.")] public Renderer[] mobiles = new Renderer[0];
        public Renderer[] corps = new Renderer[0]; public Material pose, tenu; public BoxCollider volume;
        [TextArea] public string[] pages = new string[0];
        public float largeur = .19f, hauteur = .26f, epaisseur = .019f;
        public AudioClip son, sonPose;

        const float Ouverture = .45f, Tour = .5f;
        static readonly Color Encre = new Color(.42f, .27f, .17f), Vive = new Color(.42f, .12f, .72f);
        static readonly int IdNormale = Shader.PropertyToID("_NormaleFixe");
        float ouvert, tourne = -1f; int vue, sens; bool dessus, voulu, marque; Vector3 normale; MaterialPropertyBlock bloc; Vector3 centreFerme, tailleFermee;
        /// <summary>Double page affichee, a partir de 0.</summary>
        public int Vue => vue;
        public bool Ouvert => ouvert > .99f;
        /// <summary>Vrai pendant qu'il se pose tout seul.</summary>
        public bool SePose { get; private set; }
        public int Dernier => (pages.Length + 1) / 2 - 1;
        /// <summary>Endroits a toucher, dans le repere du livre.</summary>
        public Vector3 Suivante => new Vector3(largeur - .045f, -hauteur * .5f + .02f, 0f);
        public Vector3 Precedente => new Vector3(-largeur + .045f, -hauteur * .5f + .02f, 0f);
        public Vector3 Fermeture => new Vector3(largeur - .03f, hauteur * .5f - .018f, 0f);

        void Awake()
        {
            bloc = new MaterialPropertyBlock(); centreFerme = volume.center; tailleFermee = volume.size;
            objet.Saisi += _ => { if (!voulu) Ouvrir(true); }; objet.pose = Poser; objet.revient = true;
            objet.Actionne += _ => { if (!voulu) Ouvrir(true); else if (vue < Dernier) Tourner(1); else Ouvrir(false); };
            Ecrire(); Placer(); Normale(true);
        }
        void OnDisable() { if (EnLecture == this) EnLecture = null; StopAllCoroutines(); if (SePose) { SePose = false; objet.Replacer(); } if (tourne >= 0f) { tourne = -1f; Ecrire(); } ouvert = voulu ? 1f : 0f; Marquer(false); Placer(); }

        string Page(int k) => k >= 0 && k < pages.Length ? pages[k] : "";
        void Bruit(AudioClip c, float v = .5f) { if (Sons.Instance) Sons.Instance.Jouer(c, transform.position, v); }
        void Ecrire() { gauche.text = Page(vue * 2); droite.text = Page(vue * 2 + 1); Coins(vue, vue); feuille.gameObject.SetActive(false); }
        void Coins(int vueGauche, int vueDroite) { precedente.gameObject.SetActive(vueGauche > 0); suivante.gameObject.SetActive(vueDroite < Dernier); }

        /// <summary>Ouvre ou ferme, sans changer de page.</summary>
        public void Ouvrir(bool oui) { if (oui == voulu) return; if (!oui && tourne >= 0f) { tourne = -1f; Ecrire(); } voulu = oui; Bruit(son); }

        /// <summary>Avance ou recule de n doubles pages.</summary>
        public void Tourner(int n)
        {
            int a = Mathf.Clamp(vue + n, 0, Dernier); if (!Ouvert || !voulu || tourne >= 0f || a == vue) return;
            sens = a > vue ? 1 : -1; int bas = Mathf.Min(a, vue), haut = Mathf.Max(a, vue); recto.text = Page(bas * 2 + 1); verso.text = Page(haut * 2);
            if (sens > 0) { droite.text = Page(a * 2 + 1); Coins(vue, a); } else { gauche.text = Page(a * 2); Coins(a, vue); }
            vue = a; tourne = 0f; feuille.gameObject.SetActive(true); Bruit(son);
        }

        void LateUpdate()
        {
            bool lit = objet.Tenu && voulu; if (lit) EnLecture = this; else if (EnLecture == this) EnLecture = null; Marquer(lit);
            float but = voulu ? 1f : 0f; bool bouge = ouvert != but || tourne >= 0f;
            if (bouge)
            {
                ouvert = Mathf.MoveTowards(ouvert, but, Time.deltaTime / Ouverture);
                if (tourne >= 0f) { tourne += Time.deltaTime / Tour; if (tourne >= 1f) { tourne = -1f; Ecrire(); } }
                Placer();
            }
            if (bouge || objet.Tenu || SePose) Normale(false); if (Ouvert || objet.Tenu) Doigt();
        }

        void Placer()
        {
            couverture.localRotation = Quaternion.Euler(0f, -179f * (1f - Mathf.SmoothStep(0f, 1f, ouvert)), 0f);
            bool lisible = ouvert > .05f; foreach (var t in new[] { gauche, droite, precedente, suivante, fermer }) t.enabled = lisible;
            volume.center = Vector3.Lerp(centreFerme, new Vector3(0f, 0f, epaisseur * .5f), ouvert); volume.size = Vector3.Lerp(tailleFermee, new Vector3(tailleFermee.x * 2f, tailleFermee.y, epaisseur + .004f), ouvert);
            if (tourne >= 0f) { float k = Mathf.SmoothStep(0f, 1f, tourne); feuille.localRotation = Quaternion.Euler(0f, 180f * (sens > 0 ? k : 1f - k), 0f); }
        }

        void Marquer(bool oui) { if (marque == oui) return; marque = oui; foreach (var r in corps) r.sharedMaterial = oui ? tenu : pose; }

        /// <summary>La feuille qui tourne et la couverture recoivent la lumiere de la page posee, quelle que soit leur inclinaison.</summary>
        void Normale(bool toujours)
        {
            var n = -transform.forward; if (!toujours && (n - normale).sqrMagnitude < 1e-7f) return; normale = n;
            bloc.SetVector(IdNormale, new Vector4(n.x, n.y, n.z, 1f)); foreach (var r in mobiles) r.SetPropertyBlock(bloc);
        }

        // ---------------------------------------------------------------- Poser

        /// <summary>Lache, il se pose a plat, pages vers le haut, sur ce qu'il y a dessous : le joueur le range ou il veut. Au-dessus du vide, il tombe, puis revient a sa premiere place.</summary>
        bool Poser()
        {
            var p = transform.position;
            // Le depart est au-dessus du livre : lache a moitie enfonce dans une table, il remonte dessus. Si ce depart est lui-meme pris dans un decor, on essaie plus bas.
            volume.enabled = false; RaycastHit h = default;
            bool Appui(Vector3 o, out RaycastHit r) { r = default; foreach (float haut0 in new[] { .32f, .16f, .08f }) { var d = o + Vector3.up * haut0; if (Physics.CheckSphere(d, .05f, ~0, QueryTriggerInteraction.Ignore)) continue; return Physics.SphereCast(d, .05f, Vector3.down, out r, 3.3f, ~0, QueryTriggerInteraction.Ignore) && r.normal.y > .6f; } return false; }
            bool sol = Appui(p, out h);
            // Lache juste au bord d'un meuble, la sphere ne touche que l'arete : on prend le plus haut des appuis voisins.
            if (!sol) { var p0 = p; for (int k = 0; k < 8; k++) { var o = p0 + Quaternion.Euler(0f, k * 45f, 0f) * Vector3.forward * .09f; if (Appui(o, out var r) && (!sol || r.point.y > h.point.y + .01f)) { sol = true; h = r; p = o; } } }
            volume.enabled = true; if (!sol) return false;
            // Sur l'arete d'un meuble, la sphere rend une normale penchee : on lit celle du dessus, un peu en retrait, et le livre s'y decale.
            var retrait = -Vector3.ProjectOnPlane(h.normal, Vector3.up); var n = Vector3.up; volume.enabled = false; if (Physics.Raycast(h.point + retrait.normalized * .01f + Vector3.up * .05f, Vector3.down, out var face, .15f, ~0, QueryTriggerInteraction.Ignore) && face.normal.y > .6f) n = face.normal; volume.enabled = true;
            if (Vector3.Angle(n, h.normal) > 5f) p += retrait.normalized * .05f;
            var haut = Vector3.ProjectOnPlane(transform.up, n); if (haut.sqrMagnitude < .05f) haut = Vector3.ProjectOnPlane(transform.forward, n);
            // Sur un dessus incline, la hauteur se lit au droit du livre, pas au point touche.
            float y = h.point.y - (n.x * (p.x - h.point.x) + n.z * (p.z - h.point.z)) / n.y;
            var but = new Vector3(p.x, y, p.z) + n * (epaisseur + .003f); var rot = Quaternion.LookRotation(-n, haut);
            StopAllCoroutines(); StartCoroutine(Descendre(transform.position, transform.rotation, but, rot)); return true;
        }

        IEnumerator Descendre(Vector3 p, Quaternion r, Vector3 but, Quaternion rot)
        {
            SePose = true; float d = Mathf.Clamp(Mathf.Sqrt(2f * Mathf.Abs(p.y - but.y) / 7f), .22f, .8f);
            for (float t = 0f; t < 1f && !objet.Tenu; t += Time.deltaTime / d)
            {
                float k = Mathf.SmoothStep(0f, 1f, t); var q = Vector3.Lerp(p, but, k); q.y = Mathf.Lerp(p.y, but.y, t * t); transform.SetPositionAndRotation(q, Quaternion.Slerp(r, rot, Mathf.Min(1f, k * 1.3f))); yield return null;
            }
            SePose = false; if (objet.Tenu) yield break; transform.SetPositionAndRotation(but, rot); Normale(false); Bruit(sonPose, .4f);
        }

        // ---------------------------------------------------------------- Toucher

        /// <summary>L'autre main touche un mot, puis doit s'en ecarter avant de recommencer. Ferme, un doigt sur la couverture le rouvre.</summary>
        void Doigt()
        {
            var j = Joueur.Instance; if (!j) return; bool touche = false; int pres = 0;
            foreach (var h in new DeuxMains(j))
            {
                if (!h || h == objet.Tenant || !h.Visible || h.Tient) continue; var p = transform.InverseTransformPoint(h.Bout); if (Mathf.Abs(p.z) > .09f) continue;
                int mot = Mot(p); if (mot == 0) continue; pres = mot; if (Mathf.Abs(p.z) > (dessus ? .05f : .020f)) continue;
                touche = true; if (dessus) continue; h.Vibrer(.25f, .04f); if (mot == 4) Ouvrir(true); else if (mot == 3) Ouvrir(false); else Tourner(mot == 1 ? 1 : -1);
            }
            dessus = touche; suivante.color = pres == 1 ? Vive : Encre; precedente.color = pres == 2 ? Vive : Encre; fermer.color = pres == 3 ? Vive : Encre;
        }

        /// <summary>1 : page suivante, 2 : page precedente, 3 : fermer, 4 : couverture d'un livre ferme, 0 : rien.</summary>
        int Mot(Vector3 p)
        {
            if (Mathf.Abs(p.y) > hauteur * .5f + .02f || Mathf.Abs(p.x) > largeur + .025f) return 0;
            if (!voulu) return objet.Tenu && ouvert <= 0f && p.x > .05f && Mathf.Abs(p.y) < hauteur * .35f ? 4 : 0; if (!Ouvert) return 0;
            if (p.y < -hauteur * .5f + .055f && Mathf.Abs(p.x) > .07f) return p.x > 0f ? vue < Dernier ? 1 : 0 : vue > 0 ? 2 : 0;
            return p.y > hauteur * .5f - .045f && p.x > .11f ? 3 : 0;
        }

        struct DeuxMains
        {
            readonly Joueur j; int k; public DeuxMains(Joueur j) { this.j = j; k = -1; } public DeuxMains GetEnumerator() => this; public bool MoveNext() => ++k < 2;
            public Main Current => (k == 0 ? j.mainGauche : j.mainDroite).TryGetComponent<Main>(out var m) ? m : null;
        }
    }
}
