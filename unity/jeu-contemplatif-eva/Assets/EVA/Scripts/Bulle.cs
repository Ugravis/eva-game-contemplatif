using TMPro;
using UnityEngine;

namespace Eva
{
    /// <summary>
    /// Petite bulle qui dit quoi faire : « Prendre en main », « Tenir la poignée et tourner »... Une seule a la fois,
    /// pour l'objet que la main approche, sinon pour celui que le joueur regarde. Une petite planete porte l'icone du geste,
    /// un fil part du milieu de la plaque et finit sur l'objet. Deux appels de rendu.
    /// </summary>
    public class Bulle : MonoBehaviour
    {
        public TextMeshPro texte; public Renderer fond;
        /// <summary>Objet decrit en ce moment.</summary>
        public Interactif Objet { get; private set; }
        public float Opacite { get; private set; }

        const float Haut = .0235f, Astre = .028f, Retrait = .016f, Ecart = .036f, Fin = .020f, Hauteur = .046f, Attente = .2f, Portee = 2.6f, Angle = 17f, PresDeLaMain = .28f, Rappel = 8f, Pres = 1.1f, Loin = 7f, PetiteAuLoin = .52f;
        static readonly int IdTaille = Shader.PropertyToID("_Taille"), IdAstre = Shader.PropertyToID("_Astre"), IdFil = Shader.PropertyToID("_Fil"), IdCadre = Shader.PropertyToID("_Cadre"), IdOpacite = Shader.PropertyToID("_Opacite");
        static readonly RaycastHit[] touches = new RaycastHit[8];
        MaterialPropertyBlock bloc; Interactif vise; Interactif enMain; bool tenue; float depuis, prisDepuis, montree = -1f; Vector2 bout;

        void Awake() { bloc = new MaterialPropertyBlock(); Cacher(); }

        public void Cacher() { Objet = vise = null; Opacite = 0f; Montrer(); }

        /// <summary>Appele chaque image par Interactions. Les mains occupees ou invisibles valent null.</summary>
        public void Suivre(Transform tete, Main a, Main b)
        {
            var i = Choisir(tete, a, b);
            if (i != vise) { vise = i; depuis = 0f; } else depuis += Time.deltaTime;
            bool rester = Objet && Objet == vise && Objet.Tenu == tenue; float but = rester ? 1f : 0f;
            Opacite = Mathf.MoveTowards(Opacite, but, Time.deltaTime / .15f);
            if (Opacite <= 0f && vise && depuis > Attente) { Objet = vise; tenue = Objet.Tenu; Ecrire(tenue ? Commande(Objet) : Objet.action); } else if (Opacite <= 0f) Objet = null;
            Montrer(); if (!Objet) return;
            // Au-dessus du point, tournee vers le joueur ; le bout du fil reste sur l'objet. De pres, taille apparente constante ;
            // au loin elle rapetisse jusqu'a 52 %, et s'y arrete : les lettres gardent une hauteur lisible dans le casque.
            var p = Objet.PointMonde; float l = Vector3.Distance(p, tete.position), e = Mathf.Clamp(l, .45f, Objet.geste == Geste.Regarder ? 40f : 6f) * Mathf.Lerp(1f, PetiteAuLoin, Mathf.InverseLerp(Pres, Loin, l)); var avant = (p - tete.position) / Mathf.Max(l, .01f);
            var r = Quaternion.LookRotation(avant, Vector3.up); transform.SetPositionAndRotation(p - r * (Vector3)bout * e, r); transform.localScale = Vector3.one * e;
        }

        Interactif Choisir(Transform tete, Main a, Main b)
        {
            if (Livre.EnLecture) return Livre.EnLecture.objet.DejaActionne ? null : Livre.EnLecture.objet;      // en lecture, rien d'autre n'appelle
            Interactif r = null; float mieux = 2f; var regard = Interactions.Instance.Regarde;
            foreach (var i in Interactif.Tous)
            {
                if (!i.Disponible || i.Tenu || i.coince || i.action == "" || i.Eclat > .5f) continue;
                var d = i.PointMonde - tete.position; float l = d.magnitude, n = 2f; bool loin = i.geste == Geste.Regarder;
                if (loin && i != regard) continue;      // la bulle annonce exactement ce que le regard va declencher
                float angle = loin ? i.EcartRegard(tete.position, tete.forward) : Vector3.Angle(tete.forward, d), max = loin ? i.angleRegard * 1.5f : Angle;
                if (l < (loin ? Mathf.Max(20f, i.distanceRegard) : i.geste == Geste.Monter ? 3.5f : Portee) && angle < max) n = 1f + angle / max * .8f + (loin ? 0f : l * .05f);
                if (!loin && i.geste != Geste.Monter && angle < 50f) foreach (var m in new Mains(a, b)) { float h = Mathf.Min(i.Distance(m.Bout), i.Distance(m.Paume)); if (h < PresDeLaMain) n = Mathf.Min(n, h / PresDeLaMain); }
                if (i == vise) n -= .12f;      // ne papillonne pas entre deux voisins
                if (n < mieux && !Masque(i, tete.position)) { mieux = n; r = i; }
            }
            // En main : ce que fait la gachette, jusqu'au premier essai. Passe avant les objets regardes pendant quelques secondes, jamais avant celui que l'autre main approche.
            Interactif t = null; foreach (var i in Interactif.Tous) if (i.Tenu && i.actionTenue != "" && !i.DejaActionne) { t = i; break; }
            if (t != enMain) { enMain = t; prisDepuis = 0f; } else prisDepuis += Time.deltaTime;
            return t && (!r || mieux > .85f && prisDepuis < Rappel) ? t : r;
        }

        static string Commande(Interactif i) => i.Tenant && i.consigneTenue != "" ? i.consigneTenue : (!i.Tenant ? "Espace" : i.Tenant.Suivie ? "Plier l'index" : "Gâchette") + " : " + i.actionTenue;

        /// <summary>Vrai si un decor cache le point : la bulle est dessinee par-dessus tout, elle passerait a travers les murs.</summary>
        public static bool Masque(Interactif i, Vector3 oeil)
        {
            var d = i.PointMonde - oeil; float l = d.magnitude - .10f; if (l <= 0f) return false;
            int n = Physics.RaycastNonAlloc(oeil, d.normalized, touches, l, ~0, QueryTriggerInteraction.Ignore);
            for (int k = 0; k < n; k++) if (!touches[k].collider.TryGetComponent<Interactif>(out _)) return true;
            return false;
        }

        /// <summary>Les mains presentes, sans rien allouer.</summary>
        struct Mains
        {
            readonly Main a, b; int k; public Mains(Main a, Main b) { this.a = a; this.b = b; k = -1; }
            public Mains GetEnumerator() => this; public Main Current => k == 0 ? a : b;
            public bool MoveNext() { while (++k < 2) if (k == 0 ? a : b) return true; return false; }
        }

        void Ecrire(string s)
        {
            bout = Plaque(texte, fond, bloc, s, (int)IconeDe(s, Objet ? Objet.geste : Geste.Toucher), 1f, true, 1f, 1f);
        }

        /// <summary>Icones, dans l'ordre des cases de Interface_Gestes (interface_astres.py).</summary>
        public enum Icone { Paume, Index, Tape, Saisir, Tourner, Lire, Oeil, Pas, Jumelles, Passer }

        /// <summary>L'icone suit le verbe de la bulle ; sans verbe connu, le geste.</summary>
        public static Icone IconeDe(string s, Geste g)
        {
            bool D(string d) => s.StartsWith(d);
            if (s.Contains("œil")) return Icone.Jumelles; if (D("Gâchette") || D("Plier") || D("Espace") || D("Appuyer sur le bouton") || D("Afficher")) return Icone.Index; if (s.Contains("lire")) return Icone.Lire;
            if (D("Poser") || D("Appuyer") || D("Balayer") || D("Passer") || D("Pousser") || D("Lever")) return Icone.Paume; if (D("Pincer") || D("Tapoter")) return Icone.Tape; if (D("Tenir")) return Icone.Tourner; if (D("Prendre")) return Icone.Saisir;
            return g == Geste.Regarder ? Icone.Oeil : g == Geste.Monter ? Icone.Pas : g == Geste.Saisir ? Icone.Saisir : g == Geste.Tourner ? Icone.Tourner : Icone.Paume;
        }

        /// <summary>Regle une plaque a la longueur de son texte. Rend le bout du fil, dans le repere de la plaque. Sert aussi a l'invite de Textes.</summary>
        public static Vector2 Plaque(TextMeshPro texte, Renderer fond, MaterialPropertyBlock bloc, string s, int icone, float k, bool fil, float charge, float opacite)
        {
            float l = texte.GetPreferredValues(s).x, x = (Retrait + Ecart + l / k + Fin) * .5f, c = Retrait - x; texte.text = s; texte.transform.localPosition = new Vector3((c + Ecart) * k + l * .5f, 0f, -.0005f);
            var b = new Vector2(.020f, -Haut - Hauteur); var bas = new Vector2(c - Astre - .002f, fil ? b.y - .008f : -Astre - .002f);
            bloc.SetVector(IdTaille, new Vector4(x * k, Haut * k, icone % 4, icone / 4)); bloc.SetVector(IdAstre, new Vector4(c * k, 0f, Astre * k, charge)); bloc.SetVector(IdFil, new Vector4(b.x * k, b.y * k, fil ? 1f : 0f, 0f));
            bloc.SetVector(IdCadre, new Vector4(bas.x * k, bas.y * k, (x + .002f) * k, (Astre + .002f) * k)); bloc.SetFloat(IdOpacite, opacite); fond.SetPropertyBlock(bloc); return b * k;
        }

        void Montrer()
        {
            bool oui = Opacite > .01f || Objet; if (fond.enabled != oui) fond.enabled = texte.renderer.enabled = oui; if (Opacite == montree) return; montree = Opacite;
            texte.alpha = Opacite; bloc.SetFloat(IdOpacite, Opacite); fond.SetPropertyBlock(bloc);
        }
    }
}
