using System;
using System.Collections;
using System.Collections.Generic;
using TMPro;
using UnityEngine;

namespace Eva
{
    /// <summary>
    /// Annonce d'une scene, sur le noir complet : trois coups, une carte du ciel avec « Scène 1/4 », « Le temple ancien » et « Zone 1 : le parvis »,
    /// la planete de la scene allumee sur l'orbite des quatre, trois secondes, et le decor s'ouvre en fondu. Joueur l'appelle a chaque arrivee ; Introduction, juste avant le reveil.
    /// </summary>
    public class Bandeau : MonoBehaviour
    {
        public static Bandeau Instance { get; private set; }
        [Serializable] public class Titre { public string scene, texte; public string[] zones = new string[0]; }

        public Titre[] titres = new Titre[0];
        public Renderer bande, orbites, etoiles, astre, halo; public TextMeshPro numero, texte, zone; public AudioClip coups;
        public float distance = 1.5f, duree = 3f, fondu = .45f;

        /// <summary>Presence du panneau, de 0 a 1.</summary>
        public float Ouvert { get; private set; }
        /// <summary>Une unite de dessin, en metres ; fond de 1200 x 750 unites (interface_astres.py).</summary>
        public const float U = .00116f;
        /// <summary>Profondeur des plans, en metres du texte : etoiles, brume, orbites, planete de la scene.</summary>
        public const float ZEtoiles = 1.3f, ZFond = .55f, ZOrbites = .22f, ZAstre = .06f;
        static readonly float[] Places = { 148f, 112f, 68f, 32f };      // degres, sur la premiere orbite
        bool scenes;
        static readonly int IdCouleur = Shader.PropertyToID("_Couleur");
        MaterialPropertyBlock bloc; string scene = ""; readonly HashSet<int> vues = new HashSet<int>();

        void Awake()
        {
            var j = GetComponentInParent<Joueur>(); if (Joueur.Instance && Joueur.Instance != j) return;
            Instance = this; bloc = new MaterialPropertyBlock(); LongueVue.HorsLunette(transform);
            transform.SetParent(j.tete, false); transform.SetLocalPositionAndRotation(Vector3.forward * distance, Quaternion.identity); Montrer(0f);
        }
        void OnDestroy() { if (Instance == this) Instance = null; }

        /// <summary>Texte annonce pour une scene ; vide si elle n'en a pas.</summary>
        public string Pour(string s) { var x = Array.Find(titres, q => q.scene == s); return x != null ? x.texte : ""; }

        /// <summary>Scene chargee : toutes ses zones sont de nouveau a annoncer.</summary>
        public void Oublier() => scene = "";

        /// <summary>A jouer dans le noir. Une zone deja annoncee ne l'est plus : les allers et retours restent courts.</summary>
        public IEnumerator Annoncer(string s, int z)
        {
            if (s != scene) { vues.Clear(); scene = s; }
            var x = Array.Find(titres, q => q.scene == s); if (x == null || !vues.Add(z)) yield break;
            int c = x.texte.IndexOf(" : "); numero.text = c < 0 ? "" : x.texte.Substring(0, c); texte.text = c < 0 ? x.texte : char.ToUpper(x.texte[c + 3]) + x.texte.Substring(c + 4);
            int k = Array.IndexOf(titres, x); scenes = k < Places.Length; if (scenes) astre.transform.localPosition = halo.transform.localPosition = new Vector3(300f * Mathf.Cos(Places[k] * Mathf.Deg2Rad), -255f + 170f * Mathf.Sin(Places[k] * Mathf.Deg2Rad), 0f) * U + Vector3.forward * ZAstre;
            zone.text = z < x.zones.Length ? $"Zone {z + 1} : {x.zones[z]}" : "";
            if (Sons.Instance) Sons.Instance.JouerTexte(coups, .55f);
            for (float t = 0f; t < 1f; t += Pas / fondu) { Montrer(t); yield return null; }
            Montrer(1f); for (float t = 0f; t < duree; t += Pas) yield return null;
            for (float t = 1f; t > 0f; t -= Pas / fondu) { Montrer(t); yield return null; }
            Montrer(0f);
        }
        static float Pas => Mathf.Min(Time.unscaledDeltaTime, .05f);      // un chargement long ne mange pas l'annonce

        void Montrer(float v)
        {
            Ouvert = v; bool oui = v > .001f; bande.enabled = orbites.enabled = etoiles.enabled = oui; texte.renderer.enabled = oui; zone.renderer.enabled = oui; numero.renderer.enabled = oui; astre.enabled = halo.enabled = oui && scenes; if (!oui) return;
            bloc.SetColor(IdCouleur, new Color(1, 1, 1, v)); bande.SetPropertyBlock(bloc); orbites.SetPropertyBlock(bloc); etoiles.SetPropertyBlock(bloc); astre.SetPropertyBlock(bloc); halo.SetPropertyBlock(bloc); texte.alpha = v; zone.alpha = v; numero.alpha = v;
        }
    }
}
