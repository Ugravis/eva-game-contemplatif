using UnityEngine;

namespace Eva
{
    /// <summary>Petit instrument a anneaux : dans la main, ils tournent et leur aiguille cherche toujours le temple.</summary>
    public class Boussole : MonoBehaviour
    {
        public Interactif objet; public Transform[] anneaux; public Transform aiguille; public Vector3 cible = new Vector3(0f, 6f, 30f);
        float elan; Quaternion libre = Quaternion.identity;

        void Update()
        {
            elan = Mathf.MoveTowards(elan, objet.Tenu ? 1f : 0f, Time.deltaTime / (objet.Tenu ? .8f : 3f));
            for (int k = 0; k < anneaux.Length; k++) anneaux[k].localRotation *= Quaternion.AngleAxis((22f + 17f * k) * elan * Time.deltaTime, k % 2 == 0 ? Vector3.up : Vector3.right);
            // Oscille un peu avant de se fixer, comme une vraie aiguille.
            var but = Quaternion.LookRotation(cible - transform.position) * Quaternion.Euler(0f, 9f * Mathf.Sin(Time.time * 2.1f) * (1.15f - elan), 0f);
            if (elan > .01f) aiguille.rotation = Quaternion.Slerp(aiguille.rotation, but, 1f - Mathf.Exp(-4f * elan * Time.deltaTime));
        }
    }
}
