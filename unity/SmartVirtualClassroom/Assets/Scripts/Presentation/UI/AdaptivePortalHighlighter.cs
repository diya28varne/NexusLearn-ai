using SmartVirtualClassroom.Core.Bootstrap;
using SmartVirtualClassroom.Core.Constants;
using SmartVirtualClassroom.Core.Interfaces;
using SmartVirtualClassroom.Presentation.Portals;
using UnityEngine;

namespace SmartVirtualClassroom.Presentation.UI
{
    /// <summary>
    /// Fetches adaptive next-step from API and highlights the recommended campus portal.
    /// </summary>
    public sealed class AdaptivePortalHighlighter : MonoBehaviour
    {
        [SerializeField] private string courseCode = CourseCodes.Default;
        [SerializeField] private int minutesAvailable = 60;

        private IAdaptiveService _adaptive;

        private void Start()
        {
            if (!ServiceLocator.TryGet<IAdaptiveService>(out _adaptive)) return;

            _adaptive.GetNext(courseCode, minutesAvailable, response =>
            {
                var sceneId = response.Primary?.SceneId;
                if (string.IsNullOrEmpty(sceneId)) return;

                var portals = FindObjectsByType<ScenePortal>(FindObjectsSortMode.None);
                foreach (var portal in portals)
                {
                    portal.SetRecommended(portal.MatchesSceneId(sceneId));
                }

                Debug.Log($"[Adaptive] Recommended: {response.Primary.Title} → {sceneId}");
            }, error =>
            {
                Debug.LogWarning($"[Adaptive] {error}");
            });
        }
    }
}
