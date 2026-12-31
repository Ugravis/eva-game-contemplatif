using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.XR;
using UnityEngine.XR.Hands;

namespace Eva
{
    /// <summary>
    /// Une main du joueur. Manette en main : les doigts suivent la gachette, la poignee et le pouce.
    /// Manettes posees : la main suit les vrais doigts, vus par les cameras du casque.
    /// </summary>
    public class Main : MonoBehaviour
    {
        public bool gauche;
        [Tooltip("Main articulee, enfant de cet objet.")]
        public Transform modele;
        public SkinnedMeshRenderer rendu;
        [Tooltip("Place de la paume par rapport au centre de la poignee de la manette.")]
        public Vector3 decalagePaume = new Vector3(0f, .01f, 0f);

        /// <summary>Flexion de l'index et du reste de la main, de 0 a 1. Sert aux interactions.</summary>
        public float Index { get; private set; }
        public float Poing { get; private set; }
        /// <summary>Bout de l'index, pour toucher un bouton.</summary>
        public Vector3 Bout => bout ? bout.position : transform.position;
        public bool Visible => rendu && rendu.enabled;
        /// <summary>Vrai si la main suit les vrais doigts.</summary>
        public bool Suivie { get; private set; }

        // Flexion ajoutee a la pose du modele, en degres : premiere phalange, milieu, bout.
        static readonly Vector3 Tendu = new Vector3(-12f, -12f, -5f), Plein = new Vector3(60f, 78f, 46f), PoucePlein = new Vector3(14f, 26f, 44f);

        InputAction gachette, poignee, touchePouce, toucheIndex;
        readonly Transform[] os = new Transform[XRHandJointID.EndMarker.ToIndex()];
        Vector3[] positions; Quaternion[] rotations;      // pose d'origine du modele
        readonly float[] flexion = new float[5];
        Vector3 posModele; Quaternion rotModele;
        Transform bout, paume;
        TrackedPoseDriver suivi;
        static XRHandSubsystem mains;
        static readonly List<XRHandSubsystem> liste = new List<XRHandSubsystem>();

        void Awake()
        {
            suivi = GetComponent<TrackedPoseDriver>();
            string m = "<XRController>{" + (gauche ? "LeftHand" : "RightHand") + "}/";
            gachette = new InputAction("Gachette", InputActionType.Value, m + "{Trigger}");
            poignee = new InputAction("Poignee", InputActionType.Value, m + "{Grip}");
            toucheIndex = new InputAction("Index pose", InputActionType.Button, m + "triggerTouched");
            touchePouce = new InputAction("Pouce pose", InputActionType.Button);
            foreach (var b in new[] { "primaryTouched", "secondaryTouched", "thumbstickTouched", "thumbrestTouched" }) touchePouce.AddBinding(m + b);

            var parNom = new Dictionary<string, Transform>();
            foreach (var t in modele.GetComponentsInChildren<Transform>()) parNom[t.name] = t;
            positions = new Vector3[os.Length]; rotations = new Quaternion[os.Length];
            for (var id = XRHandJointID.BeginMarker; id < XRHandJointID.EndMarker; id++)
            {
                int i = id.ToIndex();
                if (!parNom.TryGetValue((gauche ? "L_" : "R_") + id, out os[i])) continue;
                positions[i] = os[i].localPosition; rotations[i] = os[i].localRotation;
            }
            bout = os[XRHandJointID.IndexTip.ToIndex()]; paume = os[XRHandJointID.Palm.ToIndex()];

            // Manette tenue : les doigts entourent la poignee, dont l'axe est l'axe z de la manette.
            var voulu = Quaternion.LookRotation(Vector3.down, gauche ? Vector3.left : Vector3.right);
            rotModele = voulu * Quaternion.Inverse(Quaternion.Inverse(modele.rotation) * paume.rotation);
            posModele = decalagePaume + (gauche ? Vector3.left : Vector3.right) * .028f - rotModele * modele.InverseTransformPoint(paume.position);
        }

        void OnEnable() { gachette.Enable(); poignee.Enable(); toucheIndex.Enable(); touchePouce.Enable(); Application.onBeforeRender += AvantRendu; }
        void OnDisable() { gachette.Disable(); poignee.Disable(); toucheIndex.Disable(); touchePouce.Disable(); Application.onBeforeRender -= AvantRendu; }

        void Update()
        {
            if (mains == null || !mains.running)
            {
                SubsystemManager.GetSubsystems(liste); mains = null;
                foreach (var s in liste) if (s.running) { mains = s; break; }
            }
            bool avant = Suivie;
            Suivie = mains != null && (gauche ? mains.leftHand : mains.rightHand).isTracked;
            if (suivi) suivi.enabled = !Suivie;
            var manette = gauche ? XRController.leftHand : XRController.rightHand;
            rendu.enabled = Suivie || manette != null;
            if (Suivie) { SuivreDoigts(); return; }
            if (avant) Reposer();
            if (manette != null) PoserSelonManette(Time.deltaTime);
        }

        void AvantRendu() { if (Suivie) SuivreDoigts(); }

        void PoserSelonManette(float dt)
        {
            float g = gachette.ReadValue<float>(), p = poignee.ReadValue<float>();
            // Index leve de la gachette : on pointe du doigt. Pose dessus : il se plie, puis presse.
            float index = toucheIndex.IsPressed() || g > .02f ? Mathf.Lerp(.32f, 1f, g) : p > .5f ? 0f : .16f;
            float pouce = touchePouce.IsPressed() ? .8f : p > .5f ? .0f : .3f;
            Plier(pouce, index, Mathf.Lerp(.24f, 1f, p), dt * 14f);
        }

        /// <summary>Plie les doigts vers une pose, de 0 (tendu) a 1 (ferme). vitesse : part du chemin parcourue.</summary>
        public void Plier(float pouce, float index, float autres, float vitesse = 1f)
        {
            float k = Mathf.Clamp01(vitesse);
            for (int d = 0; d < 5; d++)
            {
                // Les doigts ne se ferment pas tous en meme temps : l'auriculaire part le premier.
                float but = d == 0 ? pouce : d == 1 ? index : Mathf.Clamp01(autres + (d - 3) * .05f * Mathf.Sin(autres * Mathf.PI));
                flexion[d] = Mathf.Lerp(flexion[d], but, k);
                var a = d == 0 ? PoucePlein * flexion[d] : Vector3.Lerp(Tendu, Plein, flexion[d]);
                Os(d, 0, a.x); Os(d, 1, a.y); Os(d, 2, a.z);
            }
            Index = flexion[1]; Poing = flexion[3];
            modele.SetLocalPositionAndRotation(posModele, rotModele);
        }

        void Os(int doigt, int rang, float angle)
        {
            // Premier os de chaque doigt : le metacarpe. Le pouce n'a que trois articulations.
            var premier = doigt == 0 ? XRHandJointID.ThumbMetacarpal : (XRHandJointID)((int)XRHandJointID.IndexProximal + (doigt - 1) * 5);
            int i = (premier + rang).ToIndex();
            if (os[i]) os[i].localRotation = rotations[i] * Quaternion.Euler(angle, 0f, 0f);
        }

        void SuivreDoigts()
        {
            var main = gauche ? mains.leftHand : mains.rightHand; var o = transform.parent;
            if (main.GetJoint(XRHandJointID.Palm).TryGetPose(out var p)) transform.SetPositionAndRotation(o.TransformPoint(p.position), o.rotation * p.rotation);
            for (int i = 0; i < os.Length; i++)      // du poignet vers les bouts : les parents d'abord
                if (os[i] && main.GetJoint(XRHandJointIDUtility.FromIndex(i)).TryGetPose(out p))
                    os[i].SetPositionAndRotation(o.TransformPoint(p.position), o.rotation * p.rotation);
            var poignet = os[XRHandJointID.Wrist.ToIndex()];
            float Plie(XRHandJointID a, XRHandJointID b) => Mathf.InverseLerp(20f, 150f, Quaternion.Angle(os[a.ToIndex()].rotation, os[b.ToIndex()].rotation));
            if (!poignet) return;
            Index = Plie(XRHandJointID.IndexMetacarpal, XRHandJointID.IndexDistal); Poing = Plie(XRHandJointID.MiddleMetacarpal, XRHandJointID.MiddleDistal);
        }

        void Reposer()
        {
            for (int i = 0; i < os.Length; i++) if (os[i]) { os[i].localPosition = positions[i]; os[i].localRotation = rotations[i]; }
            transform.localRotation = Quaternion.identity;
        }
    }
}
