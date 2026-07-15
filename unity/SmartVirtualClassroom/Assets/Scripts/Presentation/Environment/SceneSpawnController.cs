using SmartVirtualClassroom.Core.Bootstrap;
using SmartVirtualClassroom.Core.Constants;
using SmartVirtualClassroom.Core.Interfaces;
using SmartVirtualClassroom.Presentation.Environment;
using SmartVirtualClassroom.Presentation.XR;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace SmartVirtualClassroom.Presentation.Environment
{
    /// <summary>Positions the player at the spawn point when a scene loads.</summary>
    public sealed class SceneSpawnController : MonoBehaviour
    {
        private void Start()
        {
            var spawn = GameObject.FindGameObjectWithTag(Tags.SpawnPoint);
            if (spawn == null) return;

            var xrOrigin = FindFirstObjectByType<Unity.XR.CoreUtils.XROrigin>();
            if (xrOrigin != null)
            {
                xrOrigin.transform.position = spawn.transform.position;
                xrOrigin.transform.rotation = spawn.transform.rotation;
            }
        }
    }

    /// <summary>Return portal in sub-scenes that loads Main Tower and ends session.</summary>
    public sealed class ReturnToCampusPortal : MonoBehaviour
    {
        [SerializeField] private string hubScene = SceneNames.MainTower;

        private void OnTriggerEnter(Collider other)
        {
            if (!other.CompareTag(Tags.Player)) return;

            if (ServiceLocator.TryGet<ISessionService>(out var sessionService))
            {
                sessionService.EndActiveSession();
            }

            if (ServiceLocator.TryGet<ISceneLoader>(out var loader))
            {
                loader.LoadScene(hubScene, additive: false);
            }
            else
            {
                SceneManager.LoadScene(hubScene);
            }
        }
    }
}
