using System.Collections;
using UnityEngine;

namespace Eva
{
    /// <summary>
    /// Fin « rentrer » : la capsule reparee, de nuit, sous la pluie. Un livre de la cite, une radio qui appelle, une reponse, le noir, le menu.
    /// La radio appelle aussi longtemps qu'il le faut : rien ne se passe tant que le joueur ne l'a pas prise en main.
    /// </summary>
    public class RecitRetour : Recit
    {
        public Interactif livre, radio; public Renderer voyant;
        [Tooltip("Gouttes sur la vitre : fixes, puis qui coulent.")] public Renderer[] gouttes;
        public AudioClip appel, voix, motif;
        [Tooltip("La capsule est fermee : limite du joystick, dans la salle.")] public Vector2 centre = new Vector2(2.7f, 1.2f); public float rayon = 1.1f;
        const float Premier = 8f, Entre = 7f;
        static readonly int IdImage = Shader.PropertyToID("_Image_ST");
        float prochain = Premier, bip = -9f; bool lu;
        /// <summary>Vrai des que le joueur a pris la radio : la fin est en route.</summary>
        public bool Repond { get; private set; }

        void Start()
        {
            J.limiteCentre = centre; J.limiteRayon = rayon; Lueur(voyant, .25f);
            radio.Saisi += _ => Repondre(); livre.Saisi += _ => { if (!lu) { lu = true; Dire("E5-02", 1.2f); } };
        }

        protected override void Update()
        {
            base.Update(); for (int k = 0; k < gouttes.Length; k++) { bloc.Clear(); bloc.SetColor(IdCouleur, new Color(1f, 1f, 1f, k == 0 ? .30f : .55f)); bloc.SetVector(IdImage, new Vector4(1f, 1f, k * .37f, Mathf.Repeat(Time.time * (k == 0 ? .004f : .05f), 1f))); gouttes[k].SetPropertyBlock(bloc); }
            float v = Time.time - bip; Lueur(voyant, Repond ? 1f : v < 1.3f ? .35f + .65f * Mathf.Abs(Mathf.Sin(v * 7f)) : .25f);
        }

        protected override void Vivre(int zone, float avant, float t)
        {
            if (Passe(2f, avant, t)) Dire("E5-01"); if (Repond) return;
            if (t >= prochain) { prochain = t + Entre; bip = Time.time; Son(appel, radio.Centre, .8f, 9f); radio.Briller(1.3f); }
        }

        void Repondre() { if (Repond) return; Repond = true; radio.Apprendre(); StartCoroutine(Fin()); }

        IEnumerator Fin()
        {
            yield return new WaitForSeconds(.9f); Son(voix, radio.Centre, 1f, 9f); Dire("E5-03", .2f); Dire("E5-04", .9f);
            var x = Textes.Instance; yield return new WaitForSeconds(1f); for (float t = 0f; t < 25f && x && (x.Parle || x.EnAttente("E5-03") || x.EnAttente("E5-04")); t += Time.deltaTime) yield return null;
            if (Sons.Instance) Sons.Instance.JouerTexte(motif, 1.2f); yield return new WaitForSeconds(.8f);
            ambiance.Imposer("Fin", 4f); yield return J.Eteindre(4f); yield return new WaitForSeconds(1f); if (Menu.Instance) yield return Menu.Instance.Generique(); J.Recommencer();
        }
    }
}
