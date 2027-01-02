using System.Collections;
using UnityEngine;

namespace Eva
{
    /// <summary>
    /// Les instruments de la capsule repondent a leurs boutons. AIR : l'aiguille tombe dans le rouge et la vapeur fuse. CAP : elle s'affole,
    /// puis montre la porte. TEMPS : elle court a l'envers et s'arrete net. SOL : toute la coque gemit et la poussiere tombe.
    /// </summary>
    public class Pupitre : MonoBehaviour
    {
        public Interactif air, cap, temps, sol;
        [Tooltip("Aiguilles AIR, CAP, TEMPS. Elles tournent autour de leur axe y.")] public Transform[] aiguilles;
        public Vector3 porte; public ParticleSystem vapeur, poussiere; public AudioClip sonVapeur, sonCoque;

        readonly float[] angle = { -35f, 40f, 130f }; readonly bool[] occupe = new bool[3]; Quaternion[] repos;

        void Start()
        {
            repos = System.Array.ConvertAll(aiguilles, a => a.localRotation);
            air.Utilise += _ => Lancer(0, Air()); cap.Utilise += _ => Lancer(1, Cap()); temps.Utilise += _ => Lancer(2, Temps());
            sol.Utilise += _ => StartCoroutine(Sol());
        }
        void Lancer(int k, IEnumerator e) { if (!occupe[k]) StartCoroutine(Tenir(k, e)); }
        IEnumerator Tenir(int k, IEnumerator e) { occupe[k] = true; yield return e; occupe[k] = false; }
        static void Son(AudioClip c, Vector3 p, float v) { if (Sons.Instance) Sons.Instance.Jouer(c, p, v, 14f); }

        void Update()
        {
            for (int k = 0; k < 3; k++) { float vie = k == 2 ? 0f : (k == 0 ? 2.5f : 5f) * (Mathf.PerlinNoise(Time.time * (k == 0 ? 3f : 1.3f), k * 5.1f) - .5f); aiguilles[k].localRotation = repos[k] * Quaternion.Euler(0f, angle[k] + vie, 0f); }
        }

        IEnumerator Aller(int k, float but, float d) { float de = angle[k]; for (float t = 0f; t < 1f; t += Time.deltaTime / d) { angle[k] = Mathf.Lerp(de, but, Mathf.SmoothStep(0f, 1f, t)); yield return null; } angle[k] = but; }

        IEnumerator Air()
        {
            yield return Aller(0, 95f, .35f); Son(sonVapeur, vapeur.transform.position, .8f); vapeur.Emit(26); yield return Aller(0, -112f, 1.1f);
            for (float t = 0f; t < .9f; t += .15f) { vapeur.Emit(3); yield return new WaitForSeconds(.15f); }
        }

        IEnumerator Cap()
        {
            var a = aiguilles[1]; var p = a.parent.rotation * repos[1]; float but = Vector3.SignedAngle(p * Vector3.forward, Vector3.ProjectOnPlane(porte - a.position, p * Vector3.up), p * Vector3.up);
            float de = angle[1], tours = but + 1080f - Mathf.Repeat(de, 360f); for (float t = 0f; t < 1f; t += Time.deltaTime / 1.7f) { float r = 1f - t; angle[1] = de + tours * (1f - r * r * r); yield return null; }
            angle[1] = but;
        }

        IEnumerator Temps() { float de = angle[2]; for (float t = 0f; t < 1.35f; t += Time.deltaTime) { angle[2] = de - 420f * t * (1f + t); yield return null; } angle[2] = Mathf.Repeat(angle[2], 360f); }

        IEnumerator Sol()
        {
            yield return new WaitForSeconds(.25f); Son(sonCoque, new Vector3(0f, 2.4f, -6.2f), 1f); foreach (var h in new[] { Joueur.Instance.mainGauche, Joueur.Instance.mainDroite }) if (h.TryGetComponent<Main>(out var m)) m.Vibrer(.4f, .5f);
            for (int k = 0; k < 7; k++) { poussiere.Emit(6); yield return new WaitForSeconds(.22f); }
        }
    }
}
