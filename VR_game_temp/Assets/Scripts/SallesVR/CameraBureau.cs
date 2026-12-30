// Test sur PC sans casque : simule la marche dans l'aire physique (ZQSD / WASD, clic droit + souris pour
// regarder). Désactivé dès qu'un casque XR est actif (la tête suit alors le casque).
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.XR;

namespace SallesVR
{
    public class CameraBureau : MonoBehaviour
    {
        public float hauteurYeux = 1.7f;
        public float vitesse = 1.4f;
        public float sensibilite = 0.12f;
        [Tooltip("Rester dans l'aire physique de 10 x 12 m")]
        public bool limiterAire = true;
        float lacet, tangage;

        void Start()
        {
            if (XRSettings.isDeviceActive) enabled = false;
        }

        public void Positionner(Vector3 local)
        {
            if (!enabled) return;
            transform.localPosition = new Vector3(local.x, hauteurYeux, local.z);
            lacet = 0f; tangage = 0f;
            transform.localRotation = Quaternion.identity;
        }

        void Update()
        {
            var souris = Mouse.current;
            var k = Keyboard.current;
            if (souris != null && souris.rightButton.isPressed)
            {
                Vector2 d = souris.delta.ReadValue() * sensibilite;
                lacet += d.x;
                tangage = Mathf.Clamp(tangage - d.y, -85f, 85f);
                transform.localRotation = Quaternion.Euler(tangage, lacet, 0f);
            }
            if (k == null) return;
            Vector2 m = Vector2.zero;
            if (k.wKey.isPressed || k.upArrowKey.isPressed) m.y += 1f;
            if (k.sKey.isPressed || k.downArrowKey.isPressed) m.y -= 1f;
            if (k.dKey.isPressed || k.rightArrowKey.isPressed) m.x += 1f;
            if (k.aKey.isPressed || k.leftArrowKey.isPressed) m.x -= 1f;
            if (m == Vector2.zero) return;
            Vector3 dep = Quaternion.Euler(0f, lacet, 0f) * new Vector3(m.x, 0f, m.y).normalized * (vitesse * Time.deltaTime);
            Vector3 p = transform.localPosition + dep;
            if (limiterAire)
            {
                p.x = Mathf.Clamp(p.x, -ZoneJeu.AirePhysique.x / 2f, ZoneJeu.AirePhysique.x / 2f);
                p.z = Mathf.Clamp(p.z, -ZoneJeu.AirePhysique.y / 2f, ZoneJeu.AirePhysique.y / 2f);
            }
            p.y = hauteurYeux;
            transform.localPosition = p;
        }
    }
}
