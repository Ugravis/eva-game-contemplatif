// Fondu au noir devant les yeux (quad collé à la caméra, shader SallesVR/Fondu, compatible stéréo).
// Le rendu est coupé quand l'écran est clair : aucun coût hors des transitions.
using System.Collections;
using UnityEngine;

namespace SallesVR
{
    [RequireComponent(typeof(MeshFilter), typeof(MeshRenderer))]
    public class FonduEcran : MonoBehaviour
    {
        static readonly int IdCouleur = Shader.PropertyToID("_Couleur");
        MeshRenderer rendu;
        MaterialPropertyBlock bloc;
        float alpha = -1f;

        void Awake()
        {
            rendu = GetComponent<MeshRenderer>();
            var mf = GetComponent<MeshFilter>();
            if (mf.sharedMesh == null)
            {
                var m = new Mesh { name = "Fondu" };
                m.vertices = new[] { new Vector3(-2f, -2f, 0f), new Vector3(2f, -2f, 0f), new Vector3(-2f, 2f, 0f), new Vector3(2f, 2f, 0f) };
                m.triangles = new[] { 0, 2, 1, 2, 3, 1 };
                m.bounds = new Bounds(Vector3.zero, Vector3.one * 100f);
                mf.sharedMesh = m;
            }
            if (alpha < 0f) Regler(1f);
        }

        public void Regler(float a)
        {
            if (rendu == null) Awake();
            alpha = a;
            bloc ??= new MaterialPropertyBlock();
            bloc.SetColor(IdCouleur, new Color(0f, 0f, 0f, a));
            rendu.SetPropertyBlock(bloc);
            rendu.enabled = a > 0.002f;
        }

        public IEnumerator Fondre(float cible, float duree)
        {
            float depart = Mathf.Max(alpha, 0f);
            for (float t = 0f; t < duree; t += Time.unscaledDeltaTime)
            {
                Regler(Mathf.Lerp(depart, cible, t / duree));
                yield return null;
            }
            Regler(cible);
        }
    }
}
