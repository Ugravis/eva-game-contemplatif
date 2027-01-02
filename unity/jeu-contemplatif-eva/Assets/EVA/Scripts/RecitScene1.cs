using System.Collections;
using TMPro;
using UnityEngine;

namespace Eva
{
    /// <summary>Ce qui relie les interactions, les textes et les sons de la scene 1. Le deroule de l'introduction est dans Introduction.</summary>
    public class RecitScene1 : MonoBehaviour
    {
        public Ambiance ambiance;
        public Capsule capsule;
        public Interactif bouton, photo;
        public AudioClip sonBouton, sonEjection, sonPorte, ouverture;

        [Header("Ecrans de la capsule")]
        public Interactif ecranErreur;
        public Interactif ecranCoque;
        public GameObject annee, breche;
        public TextMeshPro chiffres;

        [Header("Parvis")]
        public Transform anneau;
        [Tooltip("Attente avant la musique si le joueur reste dans la capsule.")] public float attenteSeuil = 12f;
        [Tooltip("Moment ou la boucle du parvis prend la suite du morceau d'ouverture.")] public float relaisMusique = 39f;

        bool templeVu, devoile; float alarme = 1f;

        void Start()
        {
            annee.SetActive(false); breche.SetActive(false);
            bouton.Utilise += _ => capsule.Ejecter();
            // La photo en main : les alarmes s'eloignent.
            photo.Saisi += _ => { if (!capsule.Ouverte) Alarmes(.2f); }; photo.Lache += _ => { if (!capsule.Ouverte) Alarmes(alarme); };
            ecranErreur.Utilise += _ => { StopCoroutine(nameof(Annees)); StartCoroutine(nameof(Annees)); };
            ecranCoque.Utilise += _ => StartCoroutine(Breche());
            capsule.Enfoncee += () => { bouton.ouvert = false; bouton.coince = true; annee.SetActive(false); breche.SetActive(false); foreach (var e in capsule.touches) e.ouvert = false; Son(sonBouton, capsule.bouton.position, .9f); };
            // Les alarmes sonnent jusqu'au bout : c'est la porte, en sautant, qui les coupe.
            capsule.Partie += () => { Son(sonEjection, capsule.porte.position, 1f); ambiance.Imposer("Porte", .05f); };
            capsule.Posee += () => { foreach (var e in capsule.touches) e.ouvert = true; Son(sonPorte, capsule.porte.position, .9f); ambiance.Imposer("", 2f); if (!devoile) { devoile = true; StartCoroutine(Musique()); StartCoroutine(Pensees()); } };
        }

        // ---------------------------------------------------------------- Capsule

        /// <summary>Le joueur est reveille et libre : l'alarme baisse de moitie apres 20 s, elle a fait son travail.</summary>
        public void CommencerCapsule() { alarme = 1f; StopCoroutine(nameof(Usure)); StartCoroutine(nameof(Usure)); }
        public void ReprendreAlarme() { StopCoroutine(nameof(Usure)); alarme = 1f; if (!photo.Tenu) Alarmes(1f); }
        IEnumerator Usure() { yield return new WaitForSeconds(20f); alarme = .5f; if (!photo.Tenu && !capsule.Ouverte) Alarmes(alarme); }

        public void Alarmes(float f) { if (Sons.Instance) foreach (var n in new[] { "Alarme", "Gresillement", "Fuite" }) Sons.Instance.Regler(n, n == "Alarme" ? f : Mathf.Max(f, .4f)); }
        static void Son(AudioClip c, Vector3 p, float v) { if (Sons.Instance) Sons.Instance.Jouer(c, p, v, 40f); }

        /// <summary>L'annee defile de plus en plus lentement, puis revient a « ---- ».</summary>
        IEnumerator Annees()
        {
            annee.SetActive(true);
            for (float t = 0f, pas = .06f; t < 1.7f; t += pas, pas *= 1.13f) { chiffres.text = Random.Range(0, 10000).ToString("0000"); yield return new WaitForSeconds(pas); }
            annee.SetActive(false);
        }

        IEnumerator Breche() { yield return new WaitForSeconds(.35f); if (!capsule.Ouverte || capsule.Libre) breche.SetActive(true); }

        // ---------------------------------------------------------------- Parvis

        /// <summary>Deux secondes sans musique. La premiere note attend que le joueur franchisse le seuil, ou douze secondes.</summary>
        IEnumerator Musique()
        {
            yield return new WaitForSeconds(2f);
            var j = Joueur.Instance; for (float t = 2f; t < attenteSeuil && j.PositionSalle.z < -4.3f; t += Time.deltaTime) yield return null;
            bool ici = Sons.Instance.LieuActif == "Parvis"; if (ici) Sons.Instance.JouerMorceau(ouverture, .75f);
            for (float t = 0f; ici && t < relaisMusique && Sons.Instance.LieuActif == "Parvis"; t += Time.deltaTime) yield return null;
            foreach (var l in ambiance.lieux) if (l.nom == "Parvis") l.musiqueDesLArrivee = true;      // au retour du temple, la boucle reprend tout de suite
            if (Sons.Instance.LieuActif == "Parvis") Sons.Instance.LancerMusique(6f);
        }

        /// <summary>Deux pensees, seulement si le regard s'y prete : l'anneau, puis la capsule derriere soi.</summary>
        IEnumerator Pensees()
        {
            bool un = false, deux = false; float vuA = 0f, vuC = 0f, t = 0f; var j = Joueur.Instance;
            while (!un || !deux)
            {
                yield return null; if (!j.Pret || j.ZoneActive != 0) continue;
                t += Time.deltaTime; var p = j.PositionSalle; bool dehors = p.z > -4.3f;
                vuA = dehors && Vector3.Angle(j.tete.forward, anneau.position - j.tete.position) < 15f ? vuA + Time.deltaTime : 0f;
                var c = new Vector3(capsule.centre.x, 1.6f, capsule.centre.y);
                vuC = p.z > -3.2f && Vector3.Angle(j.tete.forward, c - j.tete.position) < 22f ? vuC + Time.deltaTime : 0f;
                if (!un && vuA > 2f) un = Textes.Instance.Dire("P-01");
                else if (!deux && vuC > 1f && (un || t > 40f)) deux = Textes.Instance.Dire("P-02");
            }
        }

        // ---------------------------------------------------------------- Temple

        void Update()
        {
            var j = Joueur.Instance; if (templeVu || !j || !j.Pret || j.ZoneActive != 1) return;
            templeVu = true; StartCoroutine(Arrivee());
        }

        IEnumerator Arrivee() { yield return new WaitForSeconds(1.5f); if (!Textes.Instance) yield break; Textes.Instance.Dire("N-01"); yield return new WaitForSeconds(4.5f); Textes.Instance.Dire("H-03"); Textes.Instance.Dire("H-04", .1f); }
    }
}
