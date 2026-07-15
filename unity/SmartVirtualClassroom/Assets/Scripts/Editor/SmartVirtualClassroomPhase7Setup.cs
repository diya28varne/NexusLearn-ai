#if UNITY_EDITOR
using SmartVirtualClassroom.Infrastructure.Config;
using SmartVirtualClassroom.Presentation.Bootstrap;
using SmartVirtualClassroom.Presentation.XR;
using TMPro;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;

namespace SmartVirtualClassroom.Editor
{
    /// <summary>Applies Quest performance settings and FPS profiling overlay.</summary>
    public static class SmartVirtualClassroomPhase7Setup
    {
        private const string MenuPath = "Smart Virtual Classroom/Apply Quest Performance (Phase 7)";

        [MenuItem(MenuPath)]
        public static void ApplyQuestPerformance()
        {
            var bootstrap = Object.FindFirstObjectByType<GameBootstrap>();
            if (bootstrap == null)
            {
                EditorUtility.DisplayDialog(
                    "Phase 7",
                    "Open the Bootstrap scene and run Phase 2 setup first.",
                    "OK");
                return;
            }

            var managers = bootstrap.gameObject;

            if (managers.GetComponent<QuestPerformanceBootstrap>() == null)
            {
                var perf = managers.AddComponent<QuestPerformanceBootstrap>();
                var appConfig = Resources.Load<AppConfig>("Config/AppConfig");
                var pso = new SerializedObject(perf);
                pso.FindProperty("appConfig").objectReferenceValue = appConfig;
                pso.ApplyModifiedPropertiesWithoutUndo();
            }

            if (managers.GetComponentInChildren<PerformanceMonitor>() == null)
            {
                BuildFpsOverlay(managers.transform);
            }

            if (appConfigNeedsQuestDefaults())
            {
                EditorUtility.DisplayDialog(
                    "Phase 7 Complete",
                    "Quest performance bootstrap + FPS monitor added to [Managers].\n\n" +
                    "AppConfig updated: TargetFrameRate=72, ShowFpsOverlay=true.\n\n" +
                    "Build for Android (Quest) and profile in Tech Lab scene.",
                    "OK");
            }
            else
            {
                EditorUtility.DisplayDialog("Phase 7 Complete", "Quest performance tools added to [Managers].", "OK");
            }

            EditorUtility.SetDirty(managers);
        }

        private static bool appConfigNeedsQuestDefaults()
        {
            var config = Resources.Load<AppConfig>("Config/AppConfig");
            if (config == null) return false;

            var changed = false;
            if (config.TargetFrameRate != 72)
            {
                config.TargetFrameRate = 72;
                changed = true;
            }
            if (!config.ShowFpsOverlay)
            {
                config.ShowFpsOverlay = true;
                changed = true;
            }
            if (config.FpsWarningThreshold != 60)
            {
                config.FpsWarningThreshold = 60;
                changed = true;
            }
            if (changed)
            {
                EditorUtility.SetDirty(config);
                AssetDatabase.SaveAssets();
            }
            return changed;
        }

        private static void BuildFpsOverlay(Transform parent)
        {
            var overlay = new GameObject("PerformanceMonitor");
            overlay.transform.SetParent(parent, false);

            var canvasGo = new GameObject("FPS_Canvas");
            canvasGo.transform.SetParent(overlay.transform, false);
            var canvas = canvasGo.AddComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceOverlay;
            canvas.sortingOrder = 999;
            canvasGo.AddComponent<CanvasScaler>();
            canvasGo.AddComponent<GraphicRaycaster>();

            var labelGo = new GameObject("FPS_Label");
            labelGo.transform.SetParent(canvasGo.transform, false);
            var tmp = labelGo.AddComponent<TextMeshProUGUI>();
            tmp.text = "FPS: --";
            tmp.fontSize = 18;
            tmp.color = Color.green;
            var rect = tmp.GetComponent<RectTransform>();
            rect.anchorMin = new Vector2(1f, 1f);
            rect.anchorMax = new Vector2(1f, 1f);
            rect.pivot = new Vector2(1f, 1f);
            rect.anchoredPosition = new Vector2(-16f, -16f);
            rect.sizeDelta = new Vector2(120f, 30f);

            var monitor = overlay.AddComponent<PerformanceMonitor>();
            var appConfig = Resources.Load<AppConfig>("Config/AppConfig");
            var mso = new SerializedObject(monitor);
            mso.FindProperty("appConfig").objectReferenceValue = appConfig;
            mso.FindProperty("fpsLabel").objectReferenceValue = tmp;
            mso.ApplyModifiedPropertiesWithoutUndo();
        }
    }
}
#endif
