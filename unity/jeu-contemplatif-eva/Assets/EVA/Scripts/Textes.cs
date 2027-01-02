using System;
using System.Collections.Generic;
using TMPro;
using UnityEngine;

namespace Eva
{
    /// <summary>
    /// Repliques en bas de la vue, ecrites lettre par lettre. Joueur et ordinateur : texte seul. Figures de la
    /// civilisation : panneau avec portrait, et chaque lettre apparait d'abord comme un signe de leur ecriture.
    /// Toutes les repliques sont dans un seul fichier, Narration/Repliques.json.
    /// </summary>
    public class Textes : MonoBehaviour
    {
        public static Textes Instance { get; private set; }

        [Serializable] public class Replique { public string id, voix, texte; public bool importante, spontanee; }
        [Serializable] class Fichier { public Replique[] repliques; }
        [Serializable] public class Voix
        {
            public string nom;
            public Color couleur = Color.white;
            public AudioClip son;
            [Range(0, 1)] public float volume = .4f;
            [Header("Figure : laisser le portrait vide pour un texte seul")]
            public Texture2D portrait;
            public string titre;
        }

        public TextAsset fichier;
        public Voix[] voix;
        public AudioClip sonPanneau;

        [Header("Affichage")]
        public Transform racine;
        public TextMeshPro seul, nom, figure;
        [Tooltip("Petite ligne au-dessus des repliques : proposer de passer la video.")] public TextMeshPro invite; public Renderer inviteFond;
        public Transform panneau;
        public Renderer cadre, portrait;
        public MeshFilter signes;
        [Tooltip("Bandes sombres derriere un texte seul : lisible sur un decor clair.")] public MeshFilter surlignage;
        [Tooltip("Plans du panneau, du plus lointain au plus proche : ils glissent un peu quand la tete tourne. Le texte, lui, ne bouge jamais.")] public Transform etoiles, orbite;

        /// <summary>Lignes courtes : aux bords de la vue, les lentilles du casque sont floues.</summary>
        public const int LettresParLigne = 28, LignesMax = 3;
        /// <summary>Angle sous le regard, en degres. Reperes habituels en realite virtuelle : 1,5 a 2 m, a moins de 20 degres, la ou les lentilles sont nettes.</summary>
        public const float SousLeRegard = 14.5f, Distance = 1.8f;
        const float Vitesse = 25f, DureeSigne = .28f, Reference = 1.3f, Grandeur = 1.30f, EntrePensees = 20f, AttenteMax = 14f, Ouverture = .3f;
        const char Trou = '\u2026';      // entoure d'espaces : un mot qui manque, montre par des signes
        const int SignesParTrou = 4;
        const char Marque = '\u25CB', Vide = '\u00A0';      // Vide : espace insecable, deux par signe

        class Demande { public Replique r; public float quand; }
        readonly Dictionary<string, Replique> toutes = new Dictionary<string, Replique>();
        readonly List<Demande> file = new List<Demande>();
        Demande courante; Voix voixActive; TextMeshPro zone;
        float ecrit, pause, reste, derniere = -100f, ouvert, clignement, opacite;
        int lettres, montre, sonnees; string consigne = "";
        readonly HashSet<int> trous = new HashSet<int>();
        MaterialPropertyBlock bloc, blocCadre; Mesh maillage, bandes; MeshRenderer rendSignes, rendBandes;
        readonly List<Vector3> sommets = new List<Vector3>(); readonly List<Vector2> uv = new List<Vector2>(); readonly List<Color> couleurs = new List<Color>(); readonly List<int> triangles = new List<int>();
        static readonly int IdImage = Shader.PropertyToID("_Image"), IdCadrage = Shader.PropertyToID("_Image_ST"), IdCouleur = Shader.PropertyToID("_Couleur");

        /// <summary>Vrai pendant une replique, ecriture et lecture comprises.</summary>
        public bool Parle => courante != null;
        public bool EnAttente(string id) => file.Exists(d => d.r.id == id);
        public string Courante => courante?.r.id ?? "";
        public bool Complet => courante != null && ecrit >= lettres;
        public bool PanneauOuvert => ouvert > 0f;
        public IEnumerable<Replique> Toutes => toutes.Values;
        /// <summary>Une replique vient de finir ; faux si elle a ete interrompue.</summary>
        public event Action<string, bool> Finie;

        void Awake()
        {
            if (Joueur.Instance && Joueur.Instance.gameObject != gameObject) return;      // joueur en double, detruit par Joueur
            Instance = this; bloc = new MaterialPropertyBlock(); blocCadre = new MaterialPropertyBlock(); blocInvite = new MaterialPropertyBlock();
            foreach (var r in JsonUtility.FromJson<Fichier>(fichier.text).repliques) toutes[r.id] = r;
            maillage = new Mesh { name = "Signes" }; maillage.MarkDynamic(); signes.sharedMesh = maillage; rendSignes = signes.GetComponent<MeshRenderer>();
            bandes = new Mesh { name = "Surlignage" }; bandes.MarkDynamic(); surlignage.sharedMesh = bandes; rendBandes = surlignage.GetComponent<MeshRenderer>(); rendBandes.enabled = false; LongueVue.HorsLunette(racine);
            // Fixe dans la vue : attache a la tete, sans aucun retard ni mouvement propre.
            rendEtoiles = etoiles.GetComponent<Renderer>(); rendOrbite = orbite.GetComponent<Renderer>(); placePortrait = portrait.transform.localPosition; Installer(); Inviter(""); Cacher();
        }

        // ---------------------------------------------------------------- Place

        /// <summary>
        /// Distance du texte, toujours la meme : il ne s'approche ni ne s'eloigne jamais, quoi que fasse le joueur. La taille suit la distance,
        /// pour garder la meme taille apparente. Il est dessine par-dessus le decor, et passe derriere le livre que l'on lit.
        /// </summary>
        public float Recul => racine.localPosition.magnitude;
        void Installer() { racine.SetParent(GetComponent<Joueur>().tete, false); racine.localRotation = Quaternion.Euler(SousLeRegard, 0f, 0f); racine.localPosition = racine.localRotation * Vector3.forward * Distance; racine.localScale = Vector3.one * (Distance / Reference * Grandeur); }

        /// <summary>Petite ligne au-dessus des repliques ; vide pour l'enlever.</summary>
        public void Inviter(string t) => Inviter(t, 0f);
        /// <summary>part : lettres deja eclairees, de 0 a 1. Montre combien de temps il reste a maintenir.</summary>
        public void Inviter(string t, float part)
        {
            if (!invite) return; int n = Mathf.Clamp(Mathf.RoundToInt(part * t.Length), 0, t.Length); if (t == inviteTexte && n == inviteLettres) return; inviteTexte = t; inviteLettres = n;
            invite.richText = n > 0; invite.text = n > 0 ? "<color=#FFFFFF>" + t.Substring(0, n) + "</color><color=#7A68B0>" + t.Substring(n) + "</color>" : t; invite.gameObject.SetActive(t != ""); if (!inviteFond) return; inviteFond.enabled = t != ""; if (t == "") return;
            string ecrit = invite.text; bool riche = invite.richText; invite.richText = false; Bulle.Plaque(invite, inviteFond, blocInvite, t, (int)Bulle.Icone.Passer, 1.15f, false, part > 0f ? part : 1f, 1f); invite.richText = riche; invite.text = ecrit; invite.transform.localPosition += inviteFond.transform.localPosition;
        }
        Renderer rendEtoiles, rendOrbite; string inviteTexte; int inviteLettres; MaterialPropertyBlock blocInvite;
        public string Invite => inviteTexte ?? "";

        void OnDestroy() { if (Instance == this) Instance = null; }

        // ---------------------------------------------------------------- Demandes

        /// <summary>
        /// Demande une replique. Une importante interrompt une facultative, jamais l'inverse. Rend faux si elle est
        /// refusee : identifiant inconnu, deja demandee, ou pensee spontanee trop proche de la precedente.
        /// </summary>
        public bool Dire(string id, float delai = 0f)
        {
            if (!toutes.TryGetValue(id, out var r)) { Debug.LogError("Replique inconnue : " + id); return false; }
            if (Courante == id || file.Exists(d => d.r.id == id)) return false;
            if (r.spontanee && (Parle || Time.time + delai - derniere < EntrePensees)) return false;
            if (r.spontanee) derniere = Time.time + delai;
            if (!r.importante) file.RemoveAll(d => !d.r.importante && d.quand <= Time.time);      // reponses en retard : seule la derniere compte
            var n = new Demande { r = r, quand = Time.time + delai };
            int i = r.importante ? file.FindIndex(d => !d.r.importante) : -1;      // passe devant les facultatives
            if (i < 0) file.Add(n); else file.Insert(i, n);
            return true;
        }

        /// <summary>Affiche d'un coup la fin de la replique.</summary>
        public void ToutAfficher() { if (courante != null && ecrit < lettres) { ecrit = lettres; pause = 0f; } }

        public void ToutEffacer() { file.Clear(); if (courante != null) Finir(false); Cacher(); }

        /// <summary>Texte qui reste affiche, sans ecriture, jusqu'a l'appel suivant ; vide pour l'enlever.</summary>
        public void Consigne(string t)
        {
            ToutEffacer(); consigne = t; if (t == "") return;
            seul.gameObject.SetActive(true); seul.color = voix[0].couleur; seul.alpha = 1f; seul.maxVisibleCharacters = 99999; seul.verticalAlignment = VerticalAlignmentOptions.Middle; seul.margin = Vector4.zero; seul.text = Preparer(t, false, null);
            // Sous le panneau du menu, jamais par-dessus : centre, le texte descend de la moitie de la marge.
            seul.ForceMeshUpdate(true); seul.margin = new Vector4(0f, 7.5f * seul.textInfo.lineInfo[0].lineHeight, 0f, 0f);
        }
        public bool ConsigneVisible => consigne != "";

        // ---------------------------------------------------------------- Deroulement

        void Update()
        {
            if (Instance != this || Time.timeScale == 0f) return;
            var j = Joueur.Instance;
            if (j && (Appui(j.mainGauche) || Appui(j.mainDroite))) ToutAfficher();
            if (consigne == "") Choisir();
            if (courante != null) Ecrire();
            Panneau_();
        }

        static bool Appui(Transform m) => m && m.TryGetComponent<Main>(out var x) && x.Gachette;

        void Choisir()
        {
            // Un livre ouvert dans la main cache le bas de la vue : les repliques attendent qu'il soit pose.
            if (Livre.EnLecture) { foreach (var d in file) if (!d.r.importante && d.quand <= Time.time) d.quand = Time.time; return; }
            // Une facultative qui a trop attendu n'a plus de sens.
            file.RemoveAll(d => !d.r.importante && Time.time - d.quand > AttenteMax);
            // Une facultative deja lue laisse sa place a la suivante : chaque geste a sa reponse sans attendre.
            bool lue = courante != null && !courante.r.importante && Complet && reste < .9f;
            int i = file.FindIndex(d => d.quand <= Time.time && (courante == null || lue || (d.r.importante && !courante.r.importante)));
            if (i < 0) return;
            var n = file[i]; file.RemoveAt(i);
            if (courante != null) Finir(false);
            Commencer(n);
        }

        void Commencer(Demande d)
        {
            courante = d; voixActive = Array.Find(voix, v => v.nom == d.r.voix) ?? voix[0];
            bool panneauVoulu = voixActive.portrait; zone = panneauVoulu ? figure : seul;
            if (panneauVoulu) panneau.gameObject.SetActive(true);
            seul.gameObject.SetActive(!panneauVoulu); if (panneauVoulu) seul.text = "";
            zone.color = voixActive.couleur; zone.text = Preparer(d.r.texte, panneauVoulu, trous); Caler();
            lettres = zone.textInfo.characterCount; ecrit = 0f; montre = -1; sonnees = 0; pause = panneauVoulu && ouvert < 1f ? Ouverture : 0f; opacite = 1f; zone.alpha = 1f;
            reste = 1.5f + .03f * d.r.texte.Length;
            if (!panneauVoulu) return;
            nom.text = voixActive.titre; bloc.SetTexture(IdImage, voixActive.portrait);
            if (ouvert <= 0f && Sons.Instance) Sons.Instance.JouerTexte(sonPanneau, .7f);
        }

        /// <summary>
        /// Centre le texte entier, puis le fixe par le haut : TextMeshPro ne centre que les lignes deja visibles,
        /// et tout remonterait d'une demi-ligne a la premiere lettre de la deuxieme.
        /// </summary>
        void Caler()
        {
            zone.margin = Vector4.zero; zone.verticalAlignment = VerticalAlignmentOptions.Middle; zone.maxVisibleCharacters = 99999; zone.ForceMeshUpdate(true);
            float centre = zone.textInfo.characterInfo[0].baseLine;
            zone.verticalAlignment = VerticalAlignmentOptions.Top; zone.maxVisibleCharacters = 0; zone.ForceMeshUpdate(true);
            zone.margin = new Vector4(0f, zone.textInfo.characterInfo[0].baseLine - centre, 0f, 0f); zone.ForceMeshUpdate(true);
        }

        /// <summary>Coupe en lignes equilibrees, trois au plus, avant l'ecriture : un mot ne saute jamais a la ligne. Prefere la fin d'une phrase.</summary>
        public static string Preparer(string t, bool figure, HashSet<int> trous)
        {
            trous?.Clear();
            if (figure) t = t.Replace(" " + Trou + " ", " " + new string(Marque, SignesParTrou) + " ");
            if (t.Length > LettresParLigne && t.IndexOf('\n') < 0)
            {
                // Coupures permises, et ce que chacune vaut : la fin d'une phrase, puis une virgule.
                var ou = new List<int>(); for (int i = 1; i < t.Length - 1; i++) if (t[i] == ' ' && "?!:;»–".IndexOf(t[i + 1]) < 0 && t[i - 1] != '«' && t[i - 1] != '–') ou.Add(i);
                int Prix(int i) => ".!?:\u2026".IndexOf(t[i - 1]) >= 0 ? 8 : t[i - 1] == ',' ? 5 : 0;
                int a = -1, b = -1, note = int.MaxValue, L = LettresParLigne, tout = t.Length;
                foreach (int i in ou) { int n = Mathf.Abs(i - tout / 2) * 2 - Prix(i); if (Mathf.Max(i, tout - i - 1) <= L && n < note) { note = n; a = i; } }
                if (a < 0) foreach (int i in ou) foreach (int k in ou) { if (k <= i || i > L || k - i - 1 > L || tout - k - 1 > L) continue; int m = tout / 3, n = Mathf.Abs(i - m) + Mathf.Abs(k - i - m) + Mathf.Abs(tout - k - m) - Prix(i) - Prix(k); if (n < note) { note = n; a = i; b = k; } }
                if (a > 0) { var q = t.ToCharArray(); q[a] = '\n'; if (b > 0) q[b] = '\n'; t = new string(q); }
            }
            var s = new System.Text.StringBuilder();
            foreach (char c in t) if (c == Marque) { trous?.Add(s.Length); s.Append(Vide).Append(Vide); } else s.Append(c);
            return s.ToString();
        }

        void Ecrire()
        {
            if (pause > 0f) pause -= Time.deltaTime;
            else if (ecrit < lettres)
            {
                int avant = (int)ecrit; ecrit = Mathf.Min(lettres, Mathf.Max(ecrit + Vitesse * Time.deltaTime, 0f));
                for (int i = avant; i < (int)ecrit; i++)
                {
                    char c = zone.textInfo.characterInfo[i].character;
                    if (char.IsLetterOrDigit(c) && sonnees++ % 3 == 0 && Sons.Instance) Sons.Instance.Ecrire(voixActive.son, voixActive.volume, UnityEngine.Random.Range(.92f, 1.08f));
                    bool fin = i + 1 >= lettres || char.IsWhiteSpace(zone.textInfo.characterInfo[i + 1].character);
                    if (!fin) continue;
                    if (",;:".IndexOf(c) >= 0) pause = .15f; else if (".!?\u2026".IndexOf(c) >= 0) pause = .3f; else continue;
                    ecrit = i + 1; break;
                }
            }
            else
            {
                reste -= Time.deltaTime;
                if (reste <= 0f && !voixActive.portrait) { opacite = Mathf.MoveTowards(opacite, 0f, Time.deltaTime / .3f); zone.alpha = opacite; }
                if (reste <= -.3f || (reste <= 0f && voixActive.portrait)) { Finir(true); return; }
            }
            Montrer();
        }

        void Finir(bool jusquAuBout)
        {
            string id = courante.r.id; courante = null; zone.text = ""; maillage.Clear(); rendSignes.enabled = rendBandes.enabled = false; if (zone == seul) seul.gameObject.SetActive(false);
            Finie?.Invoke(id, jusquAuBout);
        }

        // ---------------------------------------------------------------- Signes et panneau

        float finEcriture;
        void Montrer()
        {
            if (!voixActive.portrait) { if ((int)ecrit != montre) { montre = (int)ecrit; zone.maxVisibleCharacters = montre; Surligner(); } else if (opacite < 1f) Surligner(); return; }
            // Les signes precedent les lettres de DureeSigne secondes ; quand tout est ecrit, les derniers se changent a leur tour.
            finEcriture = ecrit < lettres ? 0f : finEcriture + Time.deltaTime;
            float lisible = Mathf.Min(lettres, ecrit - Vitesse * Mathf.Max(0f, DureeSigne - finEcriture)); int n = Mathf.Max(0, (int)lisible);
            if (n != montre) { montre = n; zone.maxVisibleCharacters = n; }
            sommets.Clear(); uv.Clear(); couleurs.Clear(); triangles.Clear(); var ti = zone.textInfo;
            for (int i = 0; i < (int)ecrit && i < ti.characterCount; i++)
            {
                bool trou = trous.Contains(i); if (!trou && (i < n || char.IsWhiteSpace(ti.characterInfo[i].character))) continue;
                var c = ti.characterInfo[i]; float h = zone.fontSize * .1f * .74f; var m = new Vector3(trou ? c.xAdvance : (c.origin + c.xAdvance) * .5f, c.baseLine + h * .42f, 0f);
                int g = (i * 7 + courante.r.id.GetHashCode() & 0x7fffffff) % 16, k = sommets.Count; float r = h * .62f;
                float a = trou ? .55f + .25f * Mathf.Sin(Time.time * 1.6f + i) : Mathf.Clamp01((ecrit - i) / 2f);
                for (int q = 0; q < 4; q++) { float x = q & 1, y = q >> 1; sommets.Add(m + new Vector3((x * 2 - 1) * r, (y * 2 - 1) * r)); uv.Add(new Vector2((g % 4 + x) / 4f, 1f - (g / 4 + 1 - y) / 4f)); couleurs.Add(new Color(.78f, .62f, 1f, a)); }
                triangles.AddRange(new[] { k, k + 2, k + 1, k + 1, k + 2, k + 3 });
            }
            maillage.Clear(); rendSignes.enabled = sommets.Count > 0; if (sommets.Count == 0) return;
            maillage.SetVertices(sommets); maillage.SetUVs(0, uv); maillage.SetColors(couleurs); maillage.SetTriangles(triangles, 0);
        }

        /// <summary>Une bande sombre par ligne, qui avance avec l'ecriture. Les bandes se touchent sans se recouvrir.</summary>
        void Surligner()
        {
            sommets.Clear(); uv.Clear(); couleurs.Clear(); triangles.Clear(); var ti = zone.textInfo; float em = zone.fontSize * .1f, pas = ti.lineCount > 1 ? ti.lineInfo[0].baseline - ti.lineInfo[1].baseline : em * 1.2f;
            for (int l = 0; l < ti.lineCount; l++)
            {
                var li = ti.lineInfo[l]; int n = Mathf.Min(li.lastVisibleCharacterIndex, montre - 1); if (n < li.firstVisibleCharacterIndex) continue;
                float x0 = ti.characterInfo[li.firstVisibleCharacterIndex].origin - em * .34f, x1 = ti.characterInfo[n].xAdvance + em * .34f, y0 = ti.characterInfo[li.firstVisibleCharacterIndex].baseLine - (pas - em * .62f) * .5f, y1 = y0 + pas; int k = sommets.Count;
                for (int q = 0; q < 4; q++) { sommets.Add(new Vector3((q & 1) == 0 ? x0 : x1, q < 2 ? y0 : y1)); uv.Add(Vector2.zero); couleurs.Add(new Color(1f, 1f, 1f, opacite)); } triangles.AddRange(new[] { k, k + 2, k + 1, k + 1, k + 2, k + 3 });
            }
            bandes.Clear(); rendBandes.enabled = sommets.Count > 0; if (sommets.Count == 0) return; bandes.SetVertices(sommets); bandes.SetUVs(0, uv); bandes.SetColors(couleurs); bandes.SetTriangles(triangles, 0);
        }

        /// <summary>Legere profondeur, comme au menu : les plans du fond suivent la tete avec un peu de retard, et reviennent. Le texte et la plaque restent fixes.</summary>
        void Glisser()
        {
            var r = racine.parent.rotation; var d = Quaternion.Inverse(r) * traine; traine = Quaternion.Slerp(traine, r, 1f - Mathf.Exp(-4.5f * Time.deltaTime));
            var v = d * Vector3.forward; var b = Vector2.ClampMagnitude(new Vector2(v.x, v.y) * .045f, .010f); etoiles.localPosition = new Vector3(b.x, b.y, etoiles.localPosition.z); orbite.localPosition = new Vector3(b.x * .5f, b.y * .5f, orbite.localPosition.z);
            var p = portrait.transform; p.localPosition = new Vector3(placePortrait.x - b.x * .3f, placePortrait.y - b.y * .3f, placePortrait.z);
        }
        Quaternion traine = Quaternion.identity; Vector3 placePortrait;

        void Panneau_()
        {
            // Reste ouvert si la meme figure parle encore ensuite.
            bool voulu = courante != null ? voixActive.portrait : ouvert > 0f && file.Exists(d => d.r.voix == voixActive.nom && d.quand <= Time.time + 1f);
            ouvert = Mathf.MoveTowards(ouvert, voulu ? 1f : 0f, Time.deltaTime / Ouverture);
            if (panneau.gameObject.activeSelf != ouvert > 0f) panneau.gameObject.SetActive(ouvert > 0f);
            if (ouvert <= 0f) { traine = racine.parent.rotation; return; } Glisser();
            float k = 1f - (1f - ouvert) * (1f - ouvert); panneau.localScale = new Vector3(Mathf.Lerp(.25f, 1f, k), Mathf.Lerp(.7f, 1f, k), 1f);
            blocCadre.SetColor(IdCouleur, new Color(1, 1, 1, k)); cadre.SetPropertyBlock(blocCadre); rendEtoiles.SetPropertyBlock(blocCadre); rendOrbite.SetPropertyBlock(blocCadre); nom.alpha = k;
            // Portrait : 0 repos, 1 bouche ouverte, 2 yeux fermes.
            clignement -= Time.deltaTime; if (clignement < -.13f) clignement = UnityEngine.Random.Range(2.5f, 5f);
            bool parle = courante != null && ecrit < lettres && pause <= 0f; int image = clignement < 0f ? 2 : parle && Mathf.Repeat(Time.time, .3f) < .16f ? 1 : 0;
            bloc.SetVector(IdCadrage, new Vector4(.5f, .5f, image % 2 * .5f, image < 2 ? .5f : 0f)); bloc.SetColor(IdCouleur, new Color(1, 1, 1, k)); portrait.SetPropertyBlock(bloc);
        }

        void Cacher() { ouvert = 0f; panneau.gameObject.SetActive(false); seul.text = figure.text = ""; seul.gameObject.SetActive(false); rendSignes.enabled = rendBandes.enabled = false; }
    }
}
