#if UNITY_EDITOR
using System.IO;
using SmartVirtualClassroom.Core.Constants;
using SmartVirtualClassroom.Infrastructure.Config;
using SmartVirtualClassroom.Presentation.Bootstrap;
using SmartVirtualClassroom.Presentation.Environment;
using SmartVirtualClassroom.Presentation.Portals;
using SmartVirtualClassroom.Presentation.UI;
using SmartVirtualClassroom.Presentation.XR;
using TMPro;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;
using UnityEngine.XR.Interaction.Toolkit;
using UnityEngine.XR.Interaction.Toolkit.Locomotion.Movement;
using UnityEngine.XR.Interaction.Toolkit.Locomotion.Teleportation;
using UnityEngine.XR.Interaction.Toolkit.UI;

namespace SmartVirtualClassroom.Editor
{
    /// <summary>
    /// One-click project setup: AppConfig, scenes, XR rig, greybox campus, build settings.
    /// Menu: Smart Virtual Classroom > Setup Project (Phase 2)
    /// </summary>
    public static class SmartVirtualClassroomSetup
    {
        private const string MenuPath = "Smart Virtual Classroom/Setup Project (Phase 2)";
        private const string ScenesPath = "Assets/_Project/Scenes";
        private const string ConfigPath = "Assets/Resources/Config";
        private const string XriRigPrefabPath =
            "Packages/com.unity.xr.interaction.toolkit/Runtime/Prefabs/XR Origin (XR Rig).prefab";

        [MenuItem(MenuPath)]
        public static void SetupProject()
        {
            EnsureFolders();
            EnsureTags();
            CreateAppConfig();
            CreateBootstrapScene();
            CreateMainTowerScene();
            CreatePlaceholderScene(SceneNames.LectureHall, new Color(0.4f, 0.35f, 0.3f), "Lecture Hall");
            CreatePlaceholderScene(SceneNames.TechLab, new Color(0.2f, 0.35f, 0.3f), "Tech Lab");
            CreatePlaceholderScene(SceneNames.Library, new Color(0.35f, 0.3f, 0.25f), "Library");
            ConfigureBuildSettings();
            AssetDatabase.SaveAssets();
            AssetDatabase.Refresh();
            EditorUtility.DisplayDialog(
                "Smart Virtual Classroom",
                "Phase 2 setup complete.\n\n" +
                "1. Open Bootstrap scene\n" +
                "2. Start backend: uvicorn app.main:app --reload\n" +
                "3. Press Play",
                "OK");
        }

        private static void EnsureFolders()
        {
            Directory.CreateDirectory(Path.Combine(Application.dataPath, "_Project/Scenes"));
            Directory.CreateDirectory(Path.Combine(Application.dataPath, "Resources/Config"));
        }

        private static void EnsureTags()
        {
            EnsureTag(Tags.Player);
            EnsureTag(Tags.Portal);
            EnsureTag(Tags.SpawnPoint);
            EnsureTag(Tags.EducationalObject);
        }

        /// <summary>Called from later phase setup menus.</summary>
        public static void EnsureTagPublic(string tag) => EnsureTag(tag);

        private static void EnsureTag(string tag)
        {
            var assets = AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/TagManager.asset");
            if (assets == null || assets.Length == 0) return;

            var tagManager = new SerializedObject(assets[0]);
            var tagsProp = tagManager.FindProperty("tags");
            for (var i = 0; i < tagsProp.arraySize; i++)
            {
                if (tagsProp.GetArrayElementAtIndex(i).stringValue == tag) return;
            }

            tagsProp.InsertArrayElementAtIndex(tagsProp.arraySize);
            tagsProp.GetArrayElementAtIndex(tagsProp.arraySize - 1).stringValue = tag;
            tagManager.ApplyModifiedProperties();
        }

        private static void CreateAppConfig()
        {
            var path = $"{ConfigPath}/AppConfig.asset";
            if (AssetDatabase.LoadAssetAtPath<AppConfig>(path) != null) return;

            var config = ScriptableObject.CreateInstance<AppConfig>();
            AssetDatabase.CreateAsset(config, path);
        }

        private static void CreateBootstrapScene()
        {
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);

            // Lighting
            var lightGo = new GameObject("Directional Light");
            var light = lightGo.AddComponent<Light>();
            light.type = LightType.Directional;
            lightGo.transform.rotation = Quaternion.Euler(50f, -30f, 0f);

            // Managers (DontDestroyOnLoad root)
            var managers = new GameObject("[Managers]");
            var bootstrap = managers.AddComponent<GameBootstrap>();
            var config = AssetDatabase.LoadAssetAtPath<AppConfig>($"{ConfigPath}/AppConfig.asset");

            // Loading UI — child of managers so it persists across scene loads
            var loadingRoot = CreateLoadingUI();
            loadingRoot.transform.SetParent(managers.transform, false);
            var loadingController = loadingRoot.GetComponent<LoadingScreenController>();

            // XR Rig — child of managers so it persists across scene loads
            var xrRig = InstantiateXrRig();
            xrRig.transform.SetParent(managers.transform, false);
            xrRig.AddComponent<PlayerTagger>();
            var locomotion = xrRig.AddComponent<LocomotionController>();
            if (config != null)
            {
                locomotion.Configure(config.MoveSpeed, config.TeleportEnabled);
            }

            // Wire bootstrap references via SerializedObject
            var so = new SerializedObject(bootstrap);
            so.FindProperty("appConfig").objectReferenceValue = config;
            so.FindProperty("loadingScreen").objectReferenceValue = loadingController;
            so.FindProperty("initialScene").stringValue = SceneNames.MainTower;
            so.ApplyModifiedPropertiesWithoutUndo();

            SaveScene(SceneNames.Bootstrap);
        }

        private static GameObject CreateLoadingUI()
        {
            var canvasGo = new GameObject("LoadingCanvas");
            var canvas = canvasGo.AddComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceOverlay;
            canvasGo.AddComponent<CanvasScaler>();
            canvasGo.AddComponent<GraphicRaycaster>();

            var panel = new GameObject("Panel");
            panel.transform.SetParent(canvasGo.transform, false);
            var panelImage = panel.AddComponent<Image>();
            panelImage.color = new Color(0f, 0f, 0f, 0.75f);
            var panelRect = panel.GetComponent<RectTransform>();
            panelRect.anchorMin = Vector2.zero;
            panelRect.anchorMax = Vector2.one;
            panelRect.offsetMin = Vector2.zero;
            panelRect.offsetMax = Vector2.zero;

            var textGo = new GameObject("StatusText");
            textGo.transform.SetParent(panel.transform, false);
            var text = textGo.AddComponent<TextMeshProUGUI>();
            text.text = "Loading...";
            text.fontSize = 24;
            text.alignment = TextAlignmentOptions.Center;
            text.color = Color.white;
            var textRect = text.GetComponent<RectTransform>();
            textRect.anchorMin = new Vector2(0.1f, 0.45f);
            textRect.anchorMax = new Vector2(0.9f, 0.55f);

            var sliderGo = new GameObject("ProgressBar");
            sliderGo.transform.SetParent(panel.transform, false);
            var slider = sliderGo.AddComponent<Slider>();
            var sliderRect = slider.GetComponent<RectTransform>();
            sliderRect.anchorMin = new Vector2(0.2f, 0.35f);
            sliderRect.anchorMax = new Vector2(0.8f, 0.4f);

            var controller = canvasGo.AddComponent<LoadingScreenController>();
            var cso = new SerializedObject(controller);
            cso.FindProperty("root").objectReferenceValue = panel;
            cso.FindProperty("statusText").objectReferenceValue = text;
            cso.FindProperty("progressBar").objectReferenceValue = slider;
            cso.ApplyModifiedPropertiesWithoutUndo();

            return canvasGo;
        }

        private static GameObject InstantiateXrRig()
        {
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(XriRigPrefabPath);
            if (prefab != null)
            {
                var instance = PrefabUtility.InstantiatePrefab(prefab) as GameObject;
                instance.name = "XR Origin (XR Rig)";
                AddTeleportArea(instance.transform);
                return instance;
            }

            Debug.LogWarning("[Setup] XRI prefab not found. Creating minimal XR Origin.");
            var fallback = new GameObject("XR Origin (Fallback)");
            fallback.AddComponent<Unity.XR.CoreUtils.XROrigin>();
            var cameraGo = new GameObject("Main Camera");
            cameraGo.tag = "MainCamera";
            cameraGo.AddComponent<Camera>();
            cameraGo.transform.SetParent(fallback.transform);
            return fallback;
        }

        private static void AddTeleportArea(Transform parent)
        {
            var floor = GameObject.Find("Ground") ?? GameObject.CreatePrimitive(PrimitiveType.Plane);
            floor.name = "TeleportFloor";
            floor.transform.SetParent(parent.parent ?? parent, false);
            floor.transform.localScale = new Vector3(2f, 1f, 2f);
            floor.AddComponent<TeleportationArea>();
        }

        private static void CreateMainTowerScene()
        {
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);

            var lightGo = new GameObject("Directional Light");
            var light = lightGo.AddComponent<Light>();
            light.type = LightType.Directional;
            lightGo.transform.rotation = Quaternion.Euler(50f, -30f, 0f);

            var envRoot = new GameObject("Environment");
            var builder = envRoot.AddComponent<MainTowerGreyboxBuilder>();

            // Editor-placed portals with serialized fields
            CreateEditorPortal(envRoot.transform, new Vector3(-8f, 1.5f, 0f),
                SceneIds.LectureHall, SceneNames.LectureHall, "Lecture Hall");
            CreateEditorPortal(envRoot.transform, new Vector3(8f, 1.5f, 0f),
                SceneIds.TechLab, SceneNames.TechLab, "Tech Lab");
            CreateEditorPortal(envRoot.transform, new Vector3(0f, 1.5f, 10f),
                SceneIds.Library, SceneNames.Library, "Library");

            var spawn = new GameObject("DefaultSpawn");
            spawn.transform.SetParent(envRoot.transform, false);
            spawn.transform.position = new Vector3(0f, 0.1f, -6f);
            spawn.tag = Tags.SpawnPoint;

            envRoot.AddComponent<SceneSpawnController>();

            var roadmapHub = new GameObject("SubjectRoadmapHubBuilder");
            roadmapHub.transform.SetParent(envRoot.transform, false);
            roadmapHub.AddComponent<SubjectRoadmapHubBuilder>();

            // Disable runtime greybox since we built editor portals
            builder.enabled = false;

            SaveScene(SceneNames.MainTower);
        }

        private static void CreateEditorPortal(Transform parent, Vector3 pos, string sceneId, string unityScene, string label)
        {
            var portalGo = new GameObject($"Portal_{unityScene}");
            portalGo.transform.SetParent(parent, false);
            portalGo.transform.position = pos;
            portalGo.tag = Tags.Portal;

            var col = portalGo.AddComponent<BoxCollider>();
            col.size = new Vector3(2.5f, 3f, 0.5f);
            col.isTrigger = true;

            var visual = GameObject.CreatePrimitive(PrimitiveType.Cube);
            visual.transform.SetParent(portalGo.transform, false);
            visual.GetComponent<Renderer>().sharedMaterial.color = new Color(0.1f, 0.6f, 0.95f, 0.8f);
            Object.DestroyImmediate(visual.GetComponent<Collider>());

            var labelGo = new GameObject("Label");
            labelGo.transform.SetParent(portalGo.transform, false);
            labelGo.transform.localPosition = new Vector3(0f, 2f, 0f);
            var tmp = labelGo.AddComponent<TextMeshPro>();
            tmp.text = label;
            tmp.fontSize = 4;
            tmp.alignment = TextAlignmentOptions.Center;

            var portal = portalGo.AddComponent<ScenePortal>();
            portal.Configure(CourseCodes.Default, sceneId, unityScene, label);

            var pso = new SerializedObject(portal);
            pso.FindProperty("labelText").objectReferenceValue = tmp;
            pso.ApplyModifiedPropertiesWithoutUndo();
        }

        private static void CreatePlaceholderScene(string sceneName, Color floorColor, string label)
        {
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);

            var lightGo = new GameObject("Directional Light");
            var light = lightGo.AddComponent<Light>();
            light.type = LightType.Directional;

            var floor = GameObject.CreatePrimitive(PrimitiveType.Plane);
            floor.name = "Floor";
            floor.transform.localScale = new Vector3(2f, 1f, 2f);
            floor.GetComponent<Renderer>().sharedMaterial.color = floorColor;

            var labelGo = new GameObject("SceneLabel");
            labelGo.transform.position = new Vector3(0f, 2f, 0f);
            var tmp = labelGo.AddComponent<TextMeshPro>();
            tmp.text = label;
            tmp.fontSize = 6;
            tmp.alignment = TextAlignmentOptions.Center;

            var spawn = new GameObject("SpawnPoint");
            spawn.transform.position = new Vector3(0f, 0.1f, -3f);
            spawn.tag = Tags.SpawnPoint;

            var returnGo = new GameObject("ReturnPortal");
            returnGo.transform.position = new Vector3(0f, 1f, 3f);
            var returnCol = returnGo.AddComponent<BoxCollider>();
            returnCol.size = new Vector3(2f, 2f, 0.5f);
            returnCol.isTrigger = true;
            returnGo.AddComponent<ReturnToCampusPortal>();

            var returnLabel = new GameObject("Label");
            returnLabel.transform.SetParent(returnGo.transform, false);
            var rt = returnLabel.AddComponent<TextMeshPro>();
            rt.text = "Return to Campus";
            rt.fontSize = 3;

            SaveScene(sceneName);
        }

        private static void SaveScene(string sceneName)
        {
            var path = $"{ScenesPath}/{sceneName}.unity";
            EditorSceneManager.SaveScene(SceneManager.GetActiveScene(), path);
        }

        private static void ConfigureBuildSettings()
        {
            var scenes = new[]
            {
                $"{ScenesPath}/{SceneNames.Bootstrap}.unity",
                $"{ScenesPath}/{SceneNames.MainTower}.unity",
                $"{ScenesPath}/{SceneNames.LectureHall}.unity",
                $"{ScenesPath}/{SceneNames.TechLab}.unity",
                $"{ScenesPath}/{SceneNames.Library}.unity"
            };

            var buildScenes = new EditorBuildSettingsScene[scenes.Length];
            for (var i = 0; i < scenes.Length; i++)
            {
                buildScenes[i] = new EditorBuildSettingsScene(scenes[i], true);
            }

            EditorBuildSettings.scenes = buildScenes;
        }
    }
}
#endif
