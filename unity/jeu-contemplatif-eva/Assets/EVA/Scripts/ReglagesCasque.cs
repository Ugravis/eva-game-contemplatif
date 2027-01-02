using System.Collections.Generic;
using UnityEngine;
using UnityEngine.XR;

namespace Eva
{
    /// <summary>Reglages du casque au lancement : rendu fovee, qui allege les bords de l'image. Au niveau le plus fort, les textes du bas devenaient flous.</summary>
    public class ReglagesCasque : MonoBehaviour
    {
        [Range(0f, 1f)] public float fovee = .34f;

        System.Collections.IEnumerator Start()
        {
            var ecrans = new List<XRDisplaySubsystem>();
            for (int i = 0; i < 120; i++)
            {
                SubsystemManager.GetSubsystems(ecrans);
                if (ecrans.Count > 0 && ecrans[0].running)
                {
                    ecrans[0].foveatedRenderingLevel = fovee;
                    yield break;
                }
                yield return null;
            }
        }
    }
}
