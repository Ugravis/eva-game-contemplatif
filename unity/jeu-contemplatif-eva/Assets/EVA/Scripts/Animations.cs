using System;
using UnityEngine;

namespace Eva
{
    /// <summary>Rotations lentes du decor, regroupees dans un seul Update.</summary>
    public class Animations : MonoBehaviour
    {
        [Serializable]
        public struct Rotation
        {
            public Transform objet;
            public Vector3 axe;
            public float degresParSeconde;
            [Tooltip("Balancement vertical, en metres.")]
            public float flottement;
        }

        [Serializable]
        public struct Lueur
        {
            public Renderer rendu;
            public float dephasage, minimum, vitesse;
        }

        public Rotation[] rotations = new Rotation[0];
        public Lueur[] lueurs = new Lueur[0];

        float[] hauteurs;
        MaterialPropertyBlock bloc;
        static readonly int Emission = Shader.PropertyToID("_EmissionColor");

        void Awake()
        {
            bloc = new MaterialPropertyBlock();
            hauteurs = Array.ConvertAll(rotations, r => r.objet.position.y);
        }

        void Update()
        {
            float dt = Time.deltaTime, t = Time.time;
            for (int i = 0; i < rotations.Length; i++)
            {
                var r = rotations[i];
                r.objet.Rotate(r.axe, r.degresParSeconde * dt, Space.World);
                if (r.flottement <= 0f) continue;
                var p = r.objet.position;
                p.y = hauteurs[i] + Mathf.Sin(t * .8f + i) * r.flottement;
                r.objet.position = p;
            }
            foreach (var l in lueurs)
            {
                float v = Mathf.Lerp(l.minimum, 1f, .5f + .5f * Mathf.Sin(t * l.vitesse - l.dephasage));
                bloc.SetColor(Emission, l.rendu.sharedMaterial.GetColor(Emission) * v);
                l.rendu.SetPropertyBlock(bloc);
            }
        }
    }
}
