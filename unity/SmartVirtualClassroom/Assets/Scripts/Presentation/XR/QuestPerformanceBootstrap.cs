using SmartVirtualClassroom.Infrastructure.Config;
using UnityEngine;

namespace SmartVirtualClassroom.Presentation.XR
{
    /// <summary>
    /// Applies Meta Quest performance targets: 72 FPS, optimized quality tier,
    /// and optional fixed foveated rendering hints for standalone builds.
    /// Attach to [Managers] or XR Origin — runs once at startup.
    /// </summary>
    public sealed class QuestPerformanceBootstrap : MonoBehaviour
    {
        [SerializeField] private AppConfig appConfig;
        [SerializeField] private bool disableVSync = true;

        private void Awake()
        {
            if (appConfig == null)
            {
                appConfig = Resources.Load<AppConfig>("Config/AppConfig");
            }

            var targetFps = appConfig != null ? appConfig.TargetFrameRate : 72;
            Application.targetFrameRate = targetFps;

            if (disableVSync)
            {
                QualitySettings.vSyncCount = 0;
            }

            // Standalone VR: favor stable frame time over max quality
            QualitySettings.anisotropicFiltering = AnisotropicFiltering.Enable;
            QualitySettings.shadowDistance = 40f;
            QualitySettings.shadowResolution = ShadowResolution.Medium;
            QualitySettings.pixelLightCount = 2;

#if UNITY_ANDROID && !UNITY_EDITOR
            // Quest / Android VR build optimizations
            QualitySettings.globalTextureMipmapLimit = 1;
            QualitySettings.lodBias = 0.7f;
            Debug.Log($"[QuestPerformance] Android VR mode — target {targetFps} FPS");
#else
            Debug.Log($"[QuestPerformance] Desktop/Editor — target {targetFps} FPS");
#endif
        }
    }
}
