using UnityEngine;

namespace Eva
{
    /// <summary>La tete du colosse suit le joueur : lentement, par a-coups, dans un frottement de pierre.</summary>
    public class RegardStatue : MonoBehaviour
    {
        [Tooltip("Sens du visage dans le modele.")] public Vector3 face = Vector3.back;
        public float vitesse = 11f, cote = 62f, bas = 30f, haut = 4f, seuil = 5f;
        public AudioClip son; public int zone = 1;
        /// <summary>Ecart entre le visage et le joueur, en degres.</summary>
        public float Ecart { get; private set; }
        public bool Bouge { get; private set; }

        Quaternion repos; Vector2 angle; float allure; AudioSource voix;
        void Awake() => repos = transform.rotation;

        void Update()
        {
            var j = Joueur.Instance; if (!j || !j.Pret || j.ZoneActive != zone) { Bouge = false; Taire(); return; }
            var d = Quaternion.Inverse(Quaternion.LookRotation(face)) * (j.tete.position - transform.position);
            var but = new Vector2(Mathf.Clamp(Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg, -cote, cote), Mathf.Clamp(-Mathf.Atan2(d.y, new Vector2(d.x, d.z).magnitude) * Mathf.Rad2Deg, -haut, bas));
            Ecart = (but - angle).magnitude; Bouge = Ecart > (Bouge ? .4f : seuil);
            allure = Mathf.MoveTowards(allure, Bouge ? Mathf.Min(vitesse, 2f + Ecart * 1.5f) : 0f, Time.deltaTime * 16f); angle = Vector2.MoveTowards(angle, but, allure * Time.deltaTime);
            var q = Quaternion.LookRotation(face); transform.rotation = q * Quaternion.Euler(angle.y, angle.x, 0f) * Quaternion.Inverse(q) * repos;
            if (!Bouge) { Taire(); return; }
            if (!Joue && Sons.Instance) { voix = Sons.Instance.Jouer(son, transform.position, 0f, 75f); if (Joue) voix.minDistance = 8f; }
            if (Joue) voix.volume = Mathf.MoveTowards(voix.volume, .75f * allure / vitesse, Time.deltaTime * 1.5f);
        }
        bool Joue => voix && voix.isPlaying && voix.clip == son;
        void Taire() { if (!Joue) { voix = null; return; } voix.volume = Mathf.MoveTowards(voix.volume, 0f, Time.deltaTime); if (voix.volume <= 0f) { voix.Stop(); voix = null; } }
    }
}
