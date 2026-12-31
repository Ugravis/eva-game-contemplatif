using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.SceneManagement;

namespace Eva
{
    /// <summary>
    /// Le joueur, conserve d'une scene a l'autre. Fait correspondre la salle reelle (15 x 8 m)
    /// a la zone active : un teleporteur change la zone, jamais la place du joueur dans la salle.
    /// </summary>
    public class Joueur : MonoBehaviour
    {
        public const float Largeur = 8f, Longueur = 15f;
        public static Joueur Instance { get; private set; }

        [Header("Corps")]
        public Transform tete;
        public Transform mainGauche, mainDroite;

        [Header("Deplacement au joystick")]
        [Tooltip("Pour tester dans un petit espace. A DECOCHER pour la salle EVA : la marche reelle suffit.")]
        public bool joystickActif = true;
        public float vitesse = 1.8f;
        public float angleRotation = 30f;

        [Header("Calibrage")]
        [Tooltip("Repere au sol de la salle reelle (x, z) ou se placer pour calibrer, face a la longueur.")]
        public Vector2 pointCalibrage = new Vector2(0f, -6.1f);

        [Header("Fondu")]
        public Renderer ecranFondu;
        public float dureeFondu = .6f;

        [Header("Commandes")]
        public InputAction deplacer, tourner, calibrerGauche, calibrerDroite, interagir;

        /// <summary>Limite provisoire plus petite que la zone (capsule fermee). Rayon nul : aucune.</summary>
        [HideInInspector] public Vector2 limiteCentre;
        [HideInInspector] public float limiteRayon;

        public bool EnTransition { get; private set; }
        /// <summary>Vrai quand le joueur est place et peut bouger.</summary>
        public bool Pret => cale && !EnTransition && SceneEva.Active;
        public int ZoneActive { get; private set; }
        public Transform Origine => SceneEva.Active ? SceneEva.Active.zones[ZoneActive].origine : null;
        /// <summary>Position de la tete dans la salle reelle, en metres depuis son centre.</summary>
        public Vector3 PositionSalle => Origine.InverseTransformPoint(tete.position);

        MaterialPropertyBlock bloc;
        bool tournePret = true, cale;
        float tempsCalibrage;
        static readonly int Intensite = Shader.PropertyToID("_Intensite");

        void Awake()
        {
            if (Instance) { Destroy(gameObject); return; }
            Instance = this;
            DontDestroyOnLoad(gameObject);
            bloc = new MaterialPropertyBlock();
            Fondre(1f);
        }

        void OnEnable() { foreach (var a in Actions) a?.Enable(); }
        void OnDisable() { foreach (var a in Actions) a?.Disable(); }
        InputAction[] Actions => new[] { deplacer, tourner, calibrerGauche, calibrerDroite, interagir };

        void OnDestroy() { if (Instance == this) Instance = null; }

        // ---------------------------------------------------------------- Zones et scenes

        /// <summary>Place le joueur dans une zone de la scene active, au depart ou apres chargement.</summary>
        public void EntrerDansZone(int index)
        {
            ZoneActive = index;
            SceneEva.Active.Afficher(index);
            StartCoroutine(PremiereArrivee());
        }

        IEnumerator PremiereArrivee()
        {
            EnTransition = true;
            transform.SetPositionAndRotation(Origine.position, Origine.rotation);
            // Le casque met quelques images a donner sa position.
            for (int i = 0; i < 10; i++) yield return null;
#if UNITY_EDITOR
            // Le casque simule part de 0 au lieu du sol : on lui donne une hauteur d'yeux.
            if (tete.localPosition.y < .5f)
            {
                var xr = GetComponent<Unity.XR.CoreUtils.XROrigin>();
                xr.RequestedTrackingOriginMode = Unity.XR.CoreUtils.XROrigin.TrackingOriginMode.Device;
                xr.CameraFloorOffsetObject.transform.localPosition = Vector3.up * xr.CameraYOffset;
            }
#endif
            Calibrer(SceneEva.Active.depart);
            yield return Fondu(1f, 0f);
            EnTransition = false;
        }

        /// <summary>Change de zone, ou de scene si un nom est donne, sans changer la place dans la salle.</summary>
        public void Partir(string scene, int zone)
        {
            if (!EnTransition) StartCoroutine(Passage(scene, zone));
        }

        IEnumerator Passage(string scene, int zone)
        {
            EnTransition = true;
            yield return Fondu(0f, 1f);
            // Pose du rig par rapport a la salle : c'est elle que l'on conserve.
            var pos = Origine.InverseTransformPoint(transform.position);
            var rot = Quaternion.Inverse(Origine.rotation) * transform.rotation;
            if (!string.IsNullOrEmpty(scene))
            {
                limiteRayon = 0f;
                yield return SceneManager.LoadSceneAsync(scene);
            }
            ZoneActive = zone;
            transform.SetPositionAndRotation(Origine.TransformPoint(pos), Origine.rotation * rot);
            SceneEva.Active.Afficher(zone);
            yield return null;
            yield return Fondu(1f, 0f);
            EnTransition = false;
        }

        // ---------------------------------------------------------------- Calibrage

        /// <summary>
        /// Le joueur se tient sur un point connu de la salle reelle, face a sa longueur :
        /// on aligne le jeu sur sa position. Refaire en maintenant les deux joysticks enfonces 2 s.
        /// </summary>
        public void Calibrer(Vector2 d)
        {
            var avant = Vector3.ProjectOnPlane(tete.forward, Vector3.up);
            if (avant.sqrMagnitude > .001f)
                transform.Rotate(0f, Vector3.SignedAngle(avant, Origine.forward, Vector3.up), 0f, Space.World);
            var ecart = Origine.TransformPoint(new Vector3(d.x, 0f, d.y)) - tete.position;
            ecart.y = 0f;
            transform.position += ecart;
            transform.position = new Vector3(transform.position.x, Origine.position.y, transform.position.z);
            cale = true;
        }

        // ---------------------------------------------------------------- Deplacement

        void Update()
        {
            if (!cale || !SceneEva.Active || EnTransition) return;

            bool tenu = calibrerGauche.IsPressed() && calibrerDroite.IsPressed();
            tempsCalibrage = tenu ? tempsCalibrage + Time.deltaTime : 0f;
            if (tempsCalibrage > 2f) { tempsCalibrage = float.NegativeInfinity; Calibrer(pointCalibrage); }

            if (joystickActif && !tenu) Joystick();
        }

        void Joystick()
        {
            var j = deplacer.ReadValue<Vector2>();
            if (j.sqrMagnitude > .04f)
            {
                var avant = Vector3.ProjectOnPlane(tete.forward, Vector3.up).normalized;
                var droite = Vector3.Cross(Vector3.up, avant);
                transform.position += (avant * j.y + droite * j.x) * (vitesse * Time.deltaTime);
            }
            float r = tourner.ReadValue<Vector2>().x;
            if (Mathf.Abs(r) < .3f) tournePret = true;
            else if (tournePret && Mathf.Abs(r) > .7f)
            {
                tournePret = false;
                transform.RotateAround(tete.position, Vector3.up, Mathf.Sign(r) * angleRotation);
            }
        }

        void LateUpdate()
        {
            // En marche reelle on ne repousse jamais le joueur : ce serait inconfortable et fausserait la salle.
            if (cale && SceneEva.Active && !EnTransition && (joystickActif || Application.isEditor)) ResterDansLaZone();
        }

        void ResterDansLaZone()
        {
            var p = PositionSalle;
            var q = p;
            if (limiteRayon > 0f)
            {
                var v = Vector2.ClampMagnitude(new Vector2(p.x, p.z) - limiteCentre, limiteRayon) + limiteCentre;
                q.x = v.x; q.z = v.y;
            }
            q.x = Mathf.Clamp(q.x, -Largeur / 2 + .2f, Largeur / 2 - .2f);
            q.z = Mathf.Clamp(q.z, -Longueur / 2 + .2f, Longueur / 2 - .2f);
            if ((q - p).sqrMagnitude > 1e-6f) transform.position += Origine.TransformVector(q - p);
        }

        // ---------------------------------------------------------------- Fondu

        IEnumerator Fondu(float de, float a)
        {
            for (float t = 0f; t < 1f; t += Mathf.Min(Time.unscaledDeltaTime, .05f) / dureeFondu)
            {
                Fondre(Mathf.Lerp(de, a, t));
                yield return null;
            }
            Fondre(a);
        }

        void Fondre(float v)
        {
            ecranFondu.enabled = v > .001f;
            bloc.SetFloat(Intensite, v);
            ecranFondu.SetPropertyBlock(bloc);
        }
    }
}
