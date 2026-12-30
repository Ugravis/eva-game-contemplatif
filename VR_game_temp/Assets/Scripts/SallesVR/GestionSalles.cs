// Enchaîne les salles VR : une seule salle est chargée à la fois, à côté de la scène « Jeu » (joueur, fondu).
// Passage d'une salle à la suivante : fondu au noir -> l'ancienne salle est déchargée -> mémoire libérée ->
// la nouvelle est chargée et devient la scène active (son ciel, son brouillard, sa lumière ambiante, ses
// lightmaps) -> le joueur est placé dans sa première zone de jeu -> fondu retour.
// Arène EVA : le joueur marche réellement. Le « rig » est l'origine du suivi = centre de l'aire physique de
// 10 x 12 m ; on le pose sur le centre de la zone de jeu, si bien que le joueur garde sa position réelle
// (position relative dans l'aire) d'une zone ou d'une salle à l'autre.
// Clavier (tests sur PC) : N salle suivante, B salle précédente, Tab zone suivante.
using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.SceneManagement;

namespace SallesVR
{
    public class GestionSalles : MonoBehaviour
    {
        public const string SceneJeu = "Jeu";
        public static GestionSalles Instance { get; private set; }
        /// <summary>Salle à charger au démarrage quand on lance le jeu depuis la scène d'une salle (éditeur).</summary>
        public static string SalleDemandee;

        [Tooltip("Scènes des salles dans l'ordre de visite (elles doivent être dans les Build Settings)")]
        public string[] salles;
        public int salleDeDepart;
        [Tooltip("Après la dernière salle, revenir à la première")]
        public bool boucler = true;
        [Tooltip("Origine du suivi (centre de l'aire de jeu physique, au sol)")]
        public Transform rig;
        [Tooltip("Caméra du casque")]
        public Transform tete;
        public FonduEcran fondu;
        public float dureeFondu = 0.35f;

        public int IndexSalle { get; private set; } = -1;
        public SalleVR Salle { get; private set; }
        public int ZoneCourante { get; private set; }
        public bool EnTransition { get; private set; }
        public Transform Tete => tete;

        void Awake()
        {
            Instance = this;
        }

        void OnDestroy()
        {
            if (Instance == this) Instance = null;
        }

        IEnumerator Start()
        {
            int i = salleDeDepart;
            if (!string.IsNullOrEmpty(SalleDemandee))
            {
                int j = System.Array.IndexOf(salles, SalleDemandee);
                if (j >= 0) i = j;
                SalleDemandee = null;
            }
            yield return Changer(i, true);
        }

        void Update()
        {
            var k = Keyboard.current;
            if (k == null || EnTransition) return;
            if (k.nKey.wasPressedThisFrame) SalleSuivante();
            else if (k.bKey.wasPressedThisFrame) ChargerSalle((IndexSalle - 1 + salles.Length) % salles.Length);
            else if (k.tabKey.wasPressedThisFrame && Salle != null && Salle.zones.Length > 1)
                AllerZone((ZoneCourante + 1) % Salle.zones.Length);
        }

        public void SalleSuivante()
        {
            int i = IndexSalle + 1;
            if (i >= salles.Length)
            {
                if (!boucler) return;
                i = 0;
            }
            ChargerSalle(i);
        }

        public void ChargerSalle(int i)
        {
            if (!EnTransition && i >= 0 && i < salles.Length) StartCoroutine(Changer(i, false));
        }

        public void AllerZone(int z)
        {
            if (!EnTransition && Salle != null && z >= 0 && z < Salle.zones.Length) StartCoroutine(ChangerZone(z));
        }

        IEnumerator Changer(int i, bool premiere)
        {
            EnTransition = true;
            if (premiere) fondu.Regler(1f);
            else yield return fondu.Fondre(1f, dureeFondu);

            // 1) l'ancienne salle disparaît (et toute autre salle restée chargée)
            Salle = null;
            for (int s = SceneManager.sceneCount - 1; s >= 0; s--)
            {
                var sc = SceneManager.GetSceneAt(s);
                if (sc.isLoaded && System.Array.IndexOf(salles, sc.name) >= 0)
                    yield return SceneManager.UnloadSceneAsync(sc);
            }
            yield return Resources.UnloadUnusedAssets();

            // 2) la nouvelle salle apparaît
            IndexSalle = i;
            yield return SceneManager.LoadSceneAsync(salles[i], LoadSceneMode.Additive);
            var nouvelle = SceneManager.GetSceneByName(salles[i]);
            SceneManager.SetActiveScene(nouvelle);
            foreach (var racine in nouvelle.GetRootGameObjects())
            {
                Salle = racine.GetComponentInChildren<SalleVR>();
                if (Salle != null) break;
            }
            LightProbes.TetrahedralizeAsync();          // light probes de la salle chargée
            if (Salle == null) Debug.LogError($"[SallesVR] Pas de SalleVR dans la scène {salles[i]}");
            else
            {
                Placer(0);
                if (premiere && tete.TryGetComponent(out CameraBureau bureau)) bureau.Positionner(Salle.departLocal);
            }
            yield return null;
            yield return fondu.Fondre(0f, dureeFondu);
            EnTransition = false;
        }

        IEnumerator ChangerZone(int z)
        {
            EnTransition = true;
            yield return fondu.Fondre(1f, dureeFondu);
            Placer(z);
            yield return null;
            yield return fondu.Fondre(0f, dureeFondu);
            EnTransition = false;
        }

        void Placer(int z)
        {
            ZoneCourante = z;
            var zone = Salle.zones[z].transform;
            rig.SetPositionAndRotation(zone.position, Quaternion.Euler(0f, zone.eulerAngles.y, 0f));
            if (tete.TryGetComponent(out Camera cam)) cam.farClipPlane = Salle.distanceVue;
        }
    }
}
