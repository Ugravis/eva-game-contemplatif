using System.Collections;
using UnityEngine;

namespace Eva
{
    /// <summary>Lanterne laissee par une ame : elle s'eclaire dans la main et livre un souvenir ; lachee, elle monte vers la lumiere, puis une autre prend sa place.</summary>
    public class Lanterne : MonoBehaviour
    {
        public Interactif objet; public Renderer verre, halo; [Tooltip("Pend sous l'anse : reste droit quelle que soit la main.")] public Transform pendule;
        [ColorUsage(false, true)] public Color allumee = new Color(3f, 1.7f, .6f), veille = new Color(.35f, .2f, .08f);
        public AudioClip eveil, monte;
        [Tooltip("Vers ou elle s'en va.")] public Vector3 but;
        public string[] souvenirs; static int suivant;
        static readonly int Emission = Shader.PropertyToID("_EmissionColor"), Couleur = Shader.PropertyToID("_Couleur");
        MaterialPropertyBlock bloc; float lumiere = -1f; bool part; Vector3 balance, elan, avant; Vector3 echelle;

        void Awake() { bloc = new MaterialPropertyBlock(); echelle = transform.localScale; }
        void Start()
        {
            // Un souvenir different a chaque prise : jamais deux fois le meme de suite.
            objet.Saisi += _ => { if (Sons.Instance) Sons.Instance.Jouer(eveil, objet.Centre, .7f); if (Textes.Instance) Textes.Instance.Dire(souvenirs[suivant++ % souvenirs.Length], .9f); };
            objet.Lache += _ => { if (isActiveAndEnabled) StartCoroutine(Monter()); };
        }
        void OnDisable() { if (part) { part = false; transform.localScale = echelle; objet.Replacer(); } objet.ouvert = true; }

        void Update()
        {
            float v = Mathf.MoveTowards(Mathf.Max(lumiere, 0f), objet.Tenu || part ? 1f : 0f, Time.deltaTime / .7f); if (v == lumiere) return; lumiere = v;
            bloc.Clear(); bloc.SetColor(Emission, Color.Lerp(veille, allumee, v)); verre.SetPropertyBlock(bloc); bloc.Clear(); bloc.SetColor(Couleur, new Color(.62f, .36f, .12f, .15f + .5f * v)); halo.SetPropertyBlock(bloc);
        }
        void LateUpdate()
        {
            Pendre(); if (Joueur.Instance) halo.transform.rotation = Quaternion.LookRotation(halo.transform.position - Joueur.Instance.tete.position);
        }

        /// <summary>Tenue, elle pend a la verticale sous l'anse et se balance un peu quand la main bouge.</summary>
        void Pendre()
        {
            if (!objet.Tenu) { pendule.localRotation = Quaternion.RotateTowards(pendule.localRotation, Quaternion.identity, 240f * Time.deltaTime); balance = elan = Vector3.zero; avant = pendule.position; return; }
            float dt = Mathf.Min(Time.deltaTime, .03f); if (dt <= 0f) return; var v = (pendule.position - avant) / dt; avant = pendule.position; v.y = 0f;
            elan += (Vector3.ClampMagnitude(-v * .22f, .5f) - balance) * (70f * dt); elan *= Mathf.Exp(-5f * dt); balance += elan * dt;
            var d = transform.right; d.y = 0f; if (d.sqrMagnitude < .05f) { d = transform.up; d.y = 0f; }
            var but = Quaternion.FromToRotation(Vector3.down, (Vector3.down + balance).normalized) * Quaternion.LookRotation(Vector3.Cross(d.normalized, Vector3.up));
            pendule.rotation = Quaternion.Slerp(pendule.rotation, but, 1f - Mathf.Exp(-14f * dt));
        }

        IEnumerator Monter()
        {
            part = true; objet.ouvert = false; if (TryGetComponent<Rigidbody>(out var c)) c.isKinematic = true; if (Sons.Instance) Sons.Instance.Jouer(monte, objet.Centre, .8f, 20f);
            var p = transform.position; var r = transform.rotation; var sens = (but - p).normalized;
            for (float t = 0f; t < 4.5f; t += Time.deltaTime)      // moins que le retour automatique d'un objet perdu
            {
                float h = .28f * t * t; transform.SetPositionAndRotation(p + Vector3.up * h + sens * (h * .6f) + new Vector3(Mathf.Sin(t * 1.4f), 0f, Mathf.Cos(t * 1.1f) - 1f) * .05f, Quaternion.Slerp(r, Quaternion.Euler(0f, r.eulerAngles.y, 0f), t)); transform.localScale = echelle * Mathf.Clamp01((4.5f - t) / 1.2f); yield return null;
            }
            part = false; objet.Replacer(); transform.localScale = Vector3.zero; yield return new WaitForSeconds(1.5f);
            for (float t = 0f; t < 1f; t += Time.deltaTime / .8f) { transform.localScale = echelle * Mathf.SmoothStep(0f, 1f, t); yield return null; }
            transform.localScale = echelle; objet.ouvert = true;
        }
    }
}
