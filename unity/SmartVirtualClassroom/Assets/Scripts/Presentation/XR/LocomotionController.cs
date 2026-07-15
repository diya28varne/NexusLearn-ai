using SmartVirtualClassroom.Core.Constants;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Locomotion.Movement;
using UnityEngine.XR.Interaction.Toolkit.Locomotion.Teleportation;

namespace SmartVirtualClassroom.Presentation.XR
{
    /// <summary>
    /// Configures XR Interaction Toolkit locomotion on the XR Origin.
    /// Attach to the XR Origin root created by the scene setup tool.
    /// </summary>
    public sealed class LocomotionController : MonoBehaviour
    {
        [SerializeField] private float moveSpeed = 2.5f;
        [SerializeField] private bool enableTeleport = true;

        public void Configure(float speed, bool teleport)
        {
            moveSpeed = speed;
            enableTeleport = teleport;
            ApplySettings();
        }

        private void Start() => ApplySettings();

        private void ApplySettings()
        {
            var moveProvider = GetComponentInChildren<ContinuousMoveProvider>();
            if (moveProvider != null)
            {
                moveProvider.moveSpeed = moveSpeed;
            }

            var teleportProvider = GetComponentInChildren<TeleportationProvider>();
            if (teleportProvider != null)
            {
                teleportProvider.enabled = enableTeleport;
            }

            var teleportAreas = FindObjectsByType<TeleportationArea>(FindObjectsSortMode.None);
            foreach (var area in teleportAreas)
            {
                area.enabled = enableTeleport;
            }
        }
    }

    /// <summary>Tags the XR Origin root as the player for portal triggers.</summary>
    public sealed class PlayerTagger : MonoBehaviour
    {
        private void Awake()
        {
            gameObject.tag = Tags.Player;
        }
    }
}
