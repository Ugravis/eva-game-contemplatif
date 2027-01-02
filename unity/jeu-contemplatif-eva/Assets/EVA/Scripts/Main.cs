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
        /// <summary>Vrai tant que la main tient quelque chose : poignee de la manette, poing ferme ou pincement.</summary>
        public bool Prise { get; private set; }
        /// <summary>Vrai quand un objet est dans la main : les doigts l'entourent au lieu de se fermer a travers lui.</summary>
        public bool Tient { get; set; }
        /// <summary>Peau de la paume, pour appuyer a plat.</summary>
        public Vector3 Paume => paume ? paume.position - paume.up * .02f : transform.position;
        /// <summary>Vrai l'image ou la gachette est pressee.</summary>
        public bool Gachette => gachette.WasPressedThisFrame();
        /// <summary>Validation dans un menu, l'image ou elle a lieu : gachette, ou pouce contre index a mains nues.</summary>
        public bool Clic => simulee ? simuleClic : !Suivie ? Gachette : clicPince;
        /// <summary>Vrai tant que la validation est maintenue : gachette, ou pouce contre index.</summary>
        public bool Maintenu => simulee ? simuleAction : Suivie ? pinceFermee : gachette.ReadValue<float>() > .5f;
        /// <summary>Vrai tant que le pouce touche l'index, a mains nues.</summary>
        public bool Pince => Suivie && pinceFermee;
        /// <summary>L'index actionne ce qui est tenu : gachette en plus de la poignee, ou index replie apres avoir ete leve.</summary>
        public bool Action { get; private set; }
        /// <summary>Repere de ce qui est tenu, le meme pour les deux mains : z vers les doigts, y vers le pouce, centre dans la paume.</summary>
        public Pose PoseTenue
        {
            get
            {
                if (!paume) return new Pose(transform.position, transform.rotation);
                return new Pose(paume.position - paume.up * .035f + paume.forward * .015f, Quaternion.LookRotation(paume.forward, gauche ? paume.right : -paume.right));
            }
        }
        /// <summary>Essais automatiques seulement : place la main et ferme les doigts sans manette.</summary>
        [System.NonSerialized] public bool simulee, simulePrise, simuleAction, simuleClic;

        // Flexion ajoutee a la pose du modele, en degres : premiere phalange, milieu, bout.
        static readonly Vector3 Tendu = new Vector3(-12f, -12f, -5f), Plein = new Vector3(60f, 78f, 46f), PoucePlein = new Vector3(14f, 26f, 44f);

        readonly float[] serrage = new float[5];      // flexion de chaque doigt autour de l'objet tenu
        Pose? ancre; float pince = 1f; bool pinceFermee, clicPince, indexLeve;

        InputAction gachette, poignee, touchePouce, toucheIndex;
        readonly Transform[] os = new Transform[XRHandJointID.EndMarker.ToIndex()];
        Vector3[] positions; Quaternion[] rotations;      // pose d'origine du modele
        readonly float[] flexion = new float[5];
        Vector3 posModele; Quaternion rotModele;
        Transform bout, paume, pouceBout;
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
            bout = os[XRHandJointID.IndexTip.ToIndex()]; paume = os[XRHandJointID.Palm.ToIndex()]; pouceBout = os[XRHandJointID.ThumbTip.ToIndex()];

            // Manette tenue : les doigts entourent la poignee, dont l'axe est l'axe z de la manette.
            var voulu = Quaternion.LookRotation(Vector3.down, gauche ? Vector3.left : Vector3.right);
            rotModele = voulu * Quaternion.Inverse(Quaternion.Inverse(modele.rotation) * paume.rotation);
            posModele = decalagePaume + (gauche ? Vector3.left : Vector3.right) * .028f - rotModele * modele.InverseTransformPoint(paume.position);
        }

        void OnEnable() { gachette.Enable(); poignee.Enable(); toucheIndex.Enable(); touchePouce.Enable(); Application.onBeforeRender += AvantRendu; }
        void OnDisable() { gachette.Disable(); poignee.Disable(); toucheIndex.Disable(); touchePouce.Disable(); Application.onBeforeRender -= AvantRendu; }

        void Update()
        {
            if (simulee) { ancre = null; if (suivi) suivi.enabled = false; rendu.enabled = true; Prise = simulePrise; Action = simuleAction; Plier(.6f, Prise ? 1f : 0f, Prise ? 1f : .3f); return; }
            Suivre();
            // Deux seuils : la prise ne tremble pas quand les doigts sont a moitie fermes.
            if (!Visible) Prise = false;
            else if (!Suivie) Prise = Mathf.Max(poignee.ReadValue<float>(), gachette.ReadValue<float>()) > (Prise ? .3f : .5f);      // poignee ou gachette
            else Prise = Poing > (Prise ? .33f : .5f) || pince < (Prise ? .055f : .03f);
            bool ferme = Suivie && pince < (pinceFermee ? .032f : .018f); clicPince = ferme && !pinceFermee; pinceFermee = ferme;
            if (!Tient) { indexLeve = false; Action = false; }
            else if (!Suivie) Action = poignee.ReadValue<float>() > .4f && gachette.ReadValue<float>() > (Action ? .3f : .5f);
            else { if (Index < .3f) indexLeve = true; Action = indexLeve && Index > (Action ? .4f : .55f); }
        }

        /// <summary>Legere vibration de la manette ; sans effet a mains nues.</summary>
        public void Vibrer(float force, float duree)
        {
            if (!Suivie && (gauche ? XRController.leftHand : XRController.rightHand) is XRControllerWithRumble m) m.SendImpulse(force, duree);
        }

        void Suivre()
        {
            ancre = null;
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

        void AvantRendu() { if (Suivie) SuivreDoigts(); if (ancre != null) Poser(ancre.Value); }

        /// <summary>Pose la main visible sur un objet fixe, le temps de cette image. La vraie main continue de le piloter.</summary>
        public void Ancrer(Pose p) { ancre = p; Poser(p); }

        /// <summary>Place le modele pour que sa paume tienne cette pose (meme repere que PoseTenue).</summary>
        void Poser(Pose p)
        {
            var z = p.rotation * Vector3.forward; var r = Quaternion.LookRotation(z, Vector3.Cross(z, p.rotation * (gauche ? Vector3.up : Vector3.down)));
            PoserPaume(p.position + r * new Vector3(0f, .035f, -.015f), r);
        }
        void PoserPaume(Vector3 pos, Quaternion rot)
        {
            modele.rotation = rot * Quaternion.Inverse(Quaternion.Inverse(modele.rotation) * paume.rotation); modele.position += pos - paume.position;
        }

        /// <summary>
        /// Ferme chaque doigt jusqu'a ce qu'il touche l'objet, place comme il sera tenu. serre impose une flexion : anses et manches.
        /// Calcule une seule fois, a la prise.
        /// </summary>
        public void Entourer(Collider forme, Vector3 pos, Quaternion rot, float serre)
        {
            const float Peau = .009f;
            for (int d = 0; d < 5; d++)
            {
                if (serre > 0f || !forme) { serrage[d] = serre > 0f ? d == 0 ? serre * .8f : serre : .55f; continue; }
                int n = d == 0 ? 3 : 4, bas = (d == 0 ? XRHandJointID.ThumbProximal : (XRHandJointID)((int)XRHandJointID.IndexIntermediate + (d - 1) * 5)).ToIndex(); float f = 0f;
                for (; f < .85f; f += .035f)
                {
                    Flechir(d, f); bool touche = false;
                    for (int k = 0; k < n - 1 && !touche; k++)
                    {
                        if (!os[bas + k]) continue; var a = os[bas + k].position; touche = Pres(a) || (k + 1 < n - 1 && os[bas + k + 1] && Pres((a + os[bas + k + 1].position) * .5f));
                    }
                    if (touche) break;
                }
                serrage[d] = f; Flechir(d, flexion[d]);
            }
            bool Pres(Vector3 p) => (Physics.ClosestPoint(p, forme, pos, rot) - p).sqrMagnitude < Peau * Peau;
        }

        void Flechir(int d, float f) { var a = d == 0 ? PoucePlein * f : Vector3.Lerp(Tendu, Plein, f); Os(d, 0, a.x); Os(d, 1, a.y); Os(d, 2, a.z); }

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
                flexion[d] = Mathf.Lerp(flexion[d], Tient ? serrage[d] : but, k); Flechir(d, flexion[d]);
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
            pince = bout && pouceBout ? Vector3.Distance(bout.position, pouceBout.position) : 1f;      // mesure sur les vrais doigts, avant la pose de prise
            Index = Plie(XRHandJointID.IndexMetacarpal, XRHandJointID.IndexDistal); Poing = Plie(XRHandJointID.MiddleMetacarpal, XRHandJointID.MiddleDistal);
            if (!Tient) return;
            // Un objet en main : la paume reste celle du joueur, les doigts prennent la pose de l'objet.
            Vector3 pp = paume.position; var rp = paume.rotation;
            for (int i = 0; i < os.Length; i++) if (os[i]) { os[i].localPosition = positions[i]; os[i].localRotation = rotations[i]; }
            for (int d = 0; d < 5; d++) Flechir(d, serrage[d]);
            PoserPaume(pp, rp);
        }

        void Reposer()
        {
            for (int i = 0; i < os.Length; i++) if (os[i]) { os[i].localPosition = positions[i]; os[i].localRotation = rotations[i]; }
            transform.localRotation = Quaternion.identity;
        }
    }
}
