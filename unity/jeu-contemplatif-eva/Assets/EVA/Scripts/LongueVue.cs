using UnityEngine;

namespace Eva
{
    /// <summary>
    /// Longue-vue : on la prend, on la porte a l'oeil, et l'on voit vraiment au loin. Une seconde camera, tres serree, ne travaille que pendant ce temps.
    /// L'un ou l'autre bout convient. L'image se resserre en s'ouvrant, comme un vrai grossissement ; le verre la courbe, et tout le reste est noir (EVA/Lunette). La gachette fait la meme chose, pour qui ne veut pas lever le bras.
    /// </summary>
    [DefaultExecutionOrder(60)]      // apres les mains et Interactions
    public class LongueVue : MonoBehaviour
    {
        /// <summary>Couche vue par les seules longues-vues : images nettes de ce qui est tres loin.</summary>
        public const int Couche = 30;
        /// <summary>Couche de l'image : jamais filmee par la longue-vue elle-meme.</summary>
        public const int CoucheEcran = 29;
        /// <summary>Textes, points, bulles et menus : la longue-vue ne les filme pas. Sans cela, la replique affichee sous le regard apparaissait une seconde fois, enorme, en visant vers le bas.</summary>
        public const int CoucheInterface = 28;
        public static void HorsLunette(Transform t) { foreach (var x in t.GetComponentsInChildren<Transform>(true)) x.gameObject.layer = CoucheInterface; }
        public Interactif objet; public Camera vue; public Renderer image; public float demi = .15f; public int definition = 1024;
        [Tooltip("Ce qu'il faut trouver : direction dans le monde, et demi-angle admis, en degres.")] public Vector3 cible; public float marge = 4f;
        [Tooltip("Dite en portant la longue-vue a l'oeil : quoi viser.")] public string replique = ""; [Tooltip("Dite quand la cible est trouvee : ce que l'on voit.")] public string decouverte = ""; public AudioClip son, sonPose;

        /// <summary>Distance de l'image, en metres. Un seul plan pour le rond et le noir : les deux yeux voient la meme chose.</summary>
        public const float Recul = 2f;
        const float ChampOuvert = 46f, DureeZoom = 1.1f, Entree = .15f, Sortie = .23f, PresDuPied = .55f, Viser = .9f;
        static readonly int Part_ = Shader.PropertyToID("_Part"), Decentre = Shader.PropertyToID("_Decentre"), Image_ = Shader.PropertyToID("_Image");
        MaterialPropertyBlock bloc; RenderTexture toile; bool dedans, range; float centre; float part, portee, champ, zoom; Vector2 ecart; Camera principale; Quaternion visee = Quaternion.identity;
        public bool Ouverte => part > .9f;
        /// <summary>La cible a ete trouvee depuis que la longue-vue est a l'oeil.</summary>
        public bool Trouvee { get; private set; }

        void Awake() { objet.pose = Ranger; objet.revient = true; bloc = new MaterialPropertyBlock(); champ = vue.fieldOfView; vue.cullingMask &= ~(1 << CoucheInterface | 1 << CoucheEcran); vue.enabled = false; Montrer(); }
        void Start() { var c = Joueur.Instance ? Joueur.Instance.tete.GetComponent<Camera>() : null; if (c) { c.cullingMask &= ~(1 << Couche); principale = c; portee = c.farClipPlane; } }

        /// <summary>Lachee pres de son pied, elle y retourne seule, couchee et du bon cote. Ailleurs, elle tombe.</summary>
        bool Ranger()
        {
            var v = transform.position - objet.Repos; if (new Vector2(v.x, v.z).magnitude > PresDuPied || v.y < -.45f || v.y > .8f) return false;
            StopAllCoroutines(); StartCoroutine(Revenir()); return true;
        }
        System.Collections.IEnumerator Revenir()
        {
            range = true; var p = transform.position; var r = transform.rotation; var haut = objet.Repos + Vector3.up * .07f;
            for (float t = 0f; t < 1f && !objet.Tenu; t += Time.deltaTime / .38f) { float k = Mathf.SmoothStep(0f, 1f, t); transform.SetPositionAndRotation(Vector3.Lerp(Vector3.Lerp(p, haut, Mathf.Min(1f, k * 1.6f)), objet.Repos, Mathf.InverseLerp(.6f, 1f, k)), Quaternion.Slerp(r, objet.RotationRepos, Mathf.Min(1f, k * 1.4f))); yield return null; }
            range = false; if (objet.Tenu) yield break; transform.SetPositionAndRotation(objet.Repos, objet.RotationRepos); if (Sons.Instance) Sons.Instance.Jouer(sonPose, objet.Repos, .5f);
        }
        /// <summary>Vrai pendant le court retour sur le pied.</summary>
        public bool SeRange => range;

        /// <summary>A l'oeil, le cache couvre toute la vue : inutile de dessiner aussi le decor lointain derriere lui.</summary>
        void Alleger(bool oui) { if (principale) principale.farClipPlane = oui ? 3f : portee; }
        void OnDisable() { Alleger(false); dedans = false; part = 0f; vue.enabled = false; Montrer(); if (toile) { vue.targetTexture = null; toile.Release(); Destroy(toile); toile = null; } }

        void LateUpdate()
        {
            var j = Joueur.Instance; if (!j) return; var t = j.tete; bool avant = dedans; var sens = -transform.up; dedans = false;
            if (objet.Tenu && j.Pret)
            {
                var oeil = t.position + t.forward * .03f; float a = Vector3.Distance(oeil, transform.position - sens * demi), b = Vector3.Distance(oeil, transform.position + sens * demi); if (b < a) { sens = -sens; a = b; }
                if (objet.Actif && Vector3.Dot(sens, t.forward) < 0f) sens = -sens;
                dedans = objet.Actif || a < (avant ? Sortie : Entree) && Vector3.Angle(sens, t.forward) < (avant ? 60f : 42f);
            }
            // La visee suit a la fois la tete et le tube, avec un leger retard : a ce grossissement, la main tremble toujours un peu.
            var but = Quaternion.LookRotation(dedans && !objet.Actif ? Vector3.Slerp(sens, t.forward, .5f) : t.forward, t.up);
            if (dedans && !avant)
            {
                if (part <= 0f) visee = but; if (Sons.Instance) Sons.Instance.Jouer(son, t.position + t.forward * .1f, .6f); objet.Apprendre();
                Trouvee = false; centre = zoom = 0f; if (replique != "" && Textes.Instance) Textes.Instance.Dire(replique, .7f);
            }
            if (!dedans && part <= 0f) return;
            part = Mathf.MoveTowards(part, dedans ? 1f : 0f, Time.deltaTime / .3f); visee = Quaternion.Slerp(visee, but, 1f - Mathf.Exp(-9f * Time.deltaTime)); Chercher();
            if (!toile) { toile = new RenderTexture(definition, definition, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { name = "Longue_Vue", antiAliasing = 2 }; vue.targetTexture = toile; }
            zoom = Mathf.MoveTowards(zoom, dedans ? 1f : 0f, Time.deltaTime / DureeZoom); vue.fieldOfView = Mathf.Lerp(ChampOuvert, champ, 1f - (1f - zoom) * (1f - zoom) * (1f - zoom));
            var de = Quaternion.Inverse(t.rotation) * (visee * Vector3.forward); ecart = Vector2.Lerp(ecart, Vector2.ClampMagnitude(new Vector2(de.x, de.y) * 1.4f, .22f), 1f - Mathf.Exp(-10f * Time.deltaTime));
            vue.enabled = part > 0f; Alleger(part >= 1f); vue.transform.SetPositionAndRotation(t.position, visee);
            image.transform.SetPositionAndRotation(t.position + t.forward * Recul, t.rotation); Montrer();
        }

        /// <summary>La cible tenue un instant au milieu de l'image : on raconte ce que l'on voit.</summary>
        void Chercher()
        {
            if (!dedans || Trouvee || decouverte == "" || cible == Vector3.zero) return;
            centre = Vector3.Angle(visee * Vector3.forward, cible) < marge ? centre + Time.deltaTime : 0f; if (centre < Viser) return;
            Trouvee = true; if (objet.Tenant) objet.Tenant.Vibrer(.3f, .06f); if (Textes.Instance) { if (Textes.Instance.Courante == replique) Textes.Instance.ToutAfficher(); Textes.Instance.Dire(decouverte, .3f); }
        }

        void Montrer()
        {
            image.enabled = part > .002f; if (!image.enabled) return;
            bloc.Clear(); bloc.SetFloat(Part_, part); bloc.SetVector(Decentre, ecart); if (toile) bloc.SetTexture(Image_, toile); image.SetPropertyBlock(bloc);
        }
    }
}
