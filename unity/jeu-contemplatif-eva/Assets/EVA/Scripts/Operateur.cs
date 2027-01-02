using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.XR;

namespace Eva
{
    /// <summary>
    /// Commandes de l'operateur, dans toutes les scenes. Clavier : F8 recommence la partie. Manettes, les deux poignees serrees 3 s :
    /// avec A, etape suivante de l'introduction ; avec B, nouvelle partie. Le joueur ne peut pas le faire par hasard.
    /// </summary>
    public class Operateur : MonoBehaviour
    {
        const float Duree = 3f;
        InputAction gauche, droite, a, b; float tenu; bool fait;

        void Awake()
        {
            gauche = new InputAction("Poignee gauche", InputActionType.Button, "<XRController>{LeftHand}/{GripButton}"); droite = new InputAction("Poignee droite", InputActionType.Button, "<XRController>{RightHand}/{GripButton}");
            a = new InputAction("A", InputActionType.Button, "<XRController>{RightHand}/{PrimaryButton}"); b = new InputAction("B", InputActionType.Button, "<XRController>{RightHand}/{SecondaryButton}");
        }
        void OnEnable() { gauche.Enable(); droite.Enable(); a.Enable(); b.Enable(); }
        void OnDisable() { gauche.Disable(); droite.Disable(); a.Disable(); b.Disable(); }

        void Update()
        {
            var j = Joueur.Instance; if (!j || j.gameObject != gameObject) return;
            if (Keyboard.current != null && Keyboard.current.f8Key.wasPressedThisFrame) { j.Recommencer(); return; }
            bool suite = a.IsPressed(), debut = b.IsPressed();
            if (!gauche.IsPressed() || !droite.IsPressed() || suite == debut) { tenu = 0f; fait = false; return; }
            tenu += Time.unscaledDeltaTime; if (fait || tenu < Duree) return;
            fait = true; if (debut) j.Recommencer(); else if (Introduction.Instance) Introduction.Instance.Suivante();
        }
    }
}
