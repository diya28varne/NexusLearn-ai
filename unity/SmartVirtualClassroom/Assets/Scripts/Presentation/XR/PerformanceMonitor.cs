using SmartVirtualClassroom.Infrastructure.Config;
using TMPro;
using UnityEngine;

namespace SmartVirtualClassroom.Presentation.XR
{
    /// <summary>
    /// Runtime FPS monitor for Quest profiling. Logs warnings when frame rate
    /// drops below threshold; optional on-screen overlay for dev builds.
    /// </summary>
    public sealed class PerformanceMonitor : MonoBehaviour
    {
        [SerializeField] private AppConfig appConfig;
        [SerializeField] private TMP_Text fpsLabel;
        [SerializeField] private float logIntervalSeconds = 5f;

        private float _accumulatedTime;
        private int _frameCount;
        private float _currentFps;
        private float _logTimer;

        private void Start()
        {
            if (appConfig == null)
            {
                appConfig = Resources.Load<AppConfig>("Config/AppConfig");
            }

            if (fpsLabel != null)
            {
                fpsLabel.gameObject.SetActive(appConfig == null || appConfig.ShowFpsOverlay);
            }
        }

        private void Update()
        {
            _accumulatedTime += Time.unscaledDeltaTime;
            _frameCount++;

            if (_accumulatedTime < 0.5f) return;

            _currentFps = _frameCount / _accumulatedTime;
            _accumulatedTime = 0f;
            _frameCount = 0;

            if (fpsLabel != null && fpsLabel.gameObject.activeSelf)
            {
                fpsLabel.text = $"FPS: {_currentFps:F0}";
                var threshold = appConfig != null ? appConfig.FpsWarningThreshold : 60f;
                fpsLabel.color = _currentFps >= threshold ? Color.green : Color.yellow;
            }

            _logTimer += Time.unscaledDeltaTime;
            if (_logTimer >= logIntervalSeconds)
            {
                _logTimer = 0f;
                var warn = appConfig != null ? appConfig.FpsWarningThreshold : 60f;
                if (_currentFps < warn)
                {
                    Debug.LogWarning(
                        $"[PerformanceMonitor] FPS {_currentFps:F0} below target ({warn}). " +
                        "Consider reducing scene complexity or enabling Quest optimizations.");
                }
            }
        }

        public float CurrentFps => _currentFps;
    }
}
