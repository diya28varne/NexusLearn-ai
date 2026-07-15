#if UNITY_EDITOR
using System.IO;
using SmartVirtualClassroom.Core.Constants;
using SmartVirtualClassroom.Presentation.Avatars;
using SmartVirtualClassroom.Presentation.Classroom;
using SmartVirtualClassroom.Presentation.Environment;
using SmartVirtualClassroom.Presentation.UI;
using TMPro;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;
using UnityEngine.Video;

namespace SmartVirtualClassroom.Editor
{
    /// <summary>Builds the Lecture Hall smart classroom scene (Phase 3).</summary>
    public static class SmartVirtualClassroomPhase3Setup
    {
        private const string MenuPath = "Smart Virtual Classroom/Setup Lecture Hall (Phase 3)";
        private const string ScenesPath = "Assets/_Project/Scenes";

        [MenuItem(MenuPath)]
        public static void SetupLectureHall()
        {
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);

            // Lighting
            var lightGo = new GameObject("Directional Light");
            var light = lightGo.AddComponent<Light>();
            light.type = LightType.Directional;
            light.intensity = 1.1f;
            lightGo.transform.rotation = Quaternion.Euler(50f, -30f, 0f);

            var root = new GameObject("LectureHall_Root");

            BuildRoom(root.transform);
            var whiteboard = BuildWhiteboard(root.transform);
            var media = BuildProjectorScreen(root.transform);
            var avatarAnchor = BuildSeating(root.transform);
            BuildReturnPortal(root.transform);

            var spawn = new GameObject("SpawnPoint");
            spawn.transform.SetParent(root.transform, false);
            spawn.transform.position = new Vector3(0f, 0.1f, -5f);
            spawn.tag = Tags.SpawnPoint;

            root.AddComponent<SceneSpawnController>();
            var avatarManager = root.AddComponent<LocalAvatarManager>();
            var classroom = root.AddComponent<SmartClassroomController>();

            var aso = new SerializedObject(avatarManager);
            aso.FindProperty("avatarAnchor").objectReferenceValue = avatarAnchor;
            aso.ApplyModifiedPropertiesWithoutUndo();

            var cso = new SerializedObject(classroom);
            cso.FindProperty("whiteboard").objectReferenceValue = whiteboard;
            cso.FindProperty("mediaDisplay").objectReferenceValue = media;
            cso.FindProperty("avatarManager").objectReferenceValue = avatarManager;
            cso.ApplyModifiedPropertiesWithoutUndo();

            BuildControlsUI(root.transform, media);

            EditorSceneManager.SaveScene(SceneManager.GetActiveScene(), $"{ScenesPath}/{SceneNames.LectureHall}.unity");
            AssetDatabase.SaveAssets();

            EditorUtility.DisplayDialog(
                "Phase 3 Complete",
                "Lecture Hall scene created with whiteboard, media screen, seating, and avatar anchor.\n\n" +
                "Re-run Phase 2 setup if build settings need refreshing.",
                "OK");
        }

        private static void BuildRoom(Transform parent)
        {
            var floor = GameObject.CreatePrimitive(PrimitiveType.Plane);
            floor.name = "Floor";
            floor.transform.SetParent(parent, false);
            floor.transform.localScale = new Vector3(2.5f, 1f, 2f);
            floor.GetComponent<Renderer>().sharedMaterial.color = new Color(0.22f, 0.22f, 0.25f);

            CreateWall(parent, "Wall_Back", new Vector3(0f, 2.5f, 12.5f), new Vector3(25f, 5f, 0.3f));
            CreateWall(parent, "Wall_Front", new Vector3(0f, 2.5f, -12.5f), new Vector3(25f, 5f, 0.3f));
            CreateWall(parent, "Wall_Left", new Vector3(-12.5f, 2.5f, 0f), new Vector3(0.3f, 5f, 25f));
            CreateWall(parent, "Wall_Right", new Vector3(12.5f, 2.5f, 0f), new Vector3(0.3f, 5f, 25f));

            var stage = GameObject.CreatePrimitive(PrimitiveType.Cube);
            stage.name = "Instructor_Stage";
            stage.transform.SetParent(parent, false);
            stage.transform.position = new Vector3(0f, 0.15f, 8f);
            stage.transform.localScale = new Vector3(6f, 0.3f, 2f);
            stage.GetComponent<Renderer>().sharedMaterial.color = new Color(0.35f, 0.32f, 0.3f);
        }

        private static void CreateWall(Transform parent, string name, Vector3 pos, Vector3 scale)
        {
            var wall = GameObject.CreatePrimitive(PrimitiveType.Cube);
            wall.name = name;
            wall.transform.SetParent(parent, false);
            wall.transform.position = pos;
            wall.transform.localScale = scale;
            wall.GetComponent<Renderer>().sharedMaterial.color = new Color(0.55f, 0.58f, 0.62f);
        }

        private static WhiteboardController BuildWhiteboard(Transform parent)
        {
            var boardGo = GameObject.CreatePrimitive(PrimitiveType.Quad);
            boardGo.name = "Whiteboard";
            boardGo.transform.SetParent(parent, false);
            boardGo.transform.position = new Vector3(0f, 2.5f, 11.9f);
            boardGo.transform.localScale = new Vector3(4f, 2.25f, 1f);
            boardGo.GetComponent<Renderer>().sharedMaterial.color = new Color(0.12f, 0.14f, 0.18f);

            var strokes = new GameObject("Strokes").transform;
            strokes.SetParent(boardGo.transform, false);

            var controller = boardGo.AddComponent<WhiteboardController>();
            var wso = new SerializedObject(controller);
            wso.FindProperty("strokeRoot").objectReferenceValue = strokes;
            wso.ApplyModifiedPropertiesWithoutUndo();

            var penGo = new GameObject("WhiteboardPen");
            penGo.transform.SetParent(boardGo.transform, false);
            var pen = penGo.AddComponent<WhiteboardPen>();
            var pso = new SerializedObject(pen);
            pso.FindProperty("whiteboard").objectReferenceValue = controller;
            pso.ApplyModifiedPropertiesWithoutUndo();

            return controller;
        }

        private static MediaDisplayController BuildProjectorScreen(Transform parent)
        {
            var screenGo = new GameObject("ProjectorScreen");
            screenGo.transform.SetParent(parent, false);
            screenGo.transform.position = new Vector3(0f, 3.5f, 8.5f);
            screenGo.transform.localScale = Vector3.one;

            var canvasGo = new GameObject("ScreenCanvas");
            canvasGo.transform.SetParent(screenGo.transform, false);
            var canvas = canvasGo.AddComponent<Canvas>();
            canvas.renderMode = RenderMode.WorldSpace;
            var rect = canvasGo.GetComponent<RectTransform>();
            rect.sizeDelta = new Vector2(1280, 720);
            rect.localScale = new Vector3(0.004f, 0.004f, 0.004f);

            var slideGo = CreateRawImage(canvasGo.transform, "SlideDisplay", new Vector2(0, 40), new Color(0.05f, 0.05f, 0.08f));
            var videoGo = CreateRawImage(canvasGo.transform, "VideoDisplay", new Vector2(0, -200), Color.black);
            var videoRect = videoGo.GetComponent<RectTransform>();
            videoRect.sizeDelta = new Vector2(900, 280);

            var titleGo = new GameObject("Title");
            titleGo.transform.SetParent(canvasGo.transform, false);
            var title = titleGo.AddComponent<TextMeshProUGUI>();
            title.text = "Course Media";
            title.fontSize = 36;
            title.alignment = TextAlignmentOptions.Center;
            var titleRect = title.GetComponent<RectTransform>();
            titleRect.anchoredPosition = new Vector2(0, 320);
            titleRect.sizeDelta = new Vector2(1200, 60);

            var videoPlayerGo = new GameObject("VideoPlayer");
            videoPlayerGo.transform.SetParent(screenGo.transform, false);
            var videoPlayer = videoPlayerGo.AddComponent<VideoPlayer>();

            var media = screenGo.AddComponent<MediaDisplayController>();
            var mso = new SerializedObject(media);
            mso.FindProperty("slideDisplay").objectReferenceValue = slideGo.GetComponent<RawImage>();
            mso.FindProperty("videoDisplay").objectReferenceValue = videoGo.GetComponent<RawImage>();
            mso.FindProperty("videoPlayer").objectReferenceValue = videoPlayer;
            mso.FindProperty("titleText").objectReferenceValue = title;
            mso.ApplyModifiedPropertiesWithoutUndo();

            return media;
        }

        private static GameObject CreateRawImage(Transform parent, string name, Vector2 pos, Color bg)
        {
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            var image = go.AddComponent<RawImage>();
            image.color = bg;
            var rect = go.GetComponent<RectTransform>();
            rect.anchoredPosition = pos;
            rect.sizeDelta = new Vector2(1200, 500);
            return go;
        }

        private static Transform BuildSeating(Transform parent)
        {
            var seatingRoot = new GameObject("Student_Desk_Area").transform;
            seatingRoot.SetParent(parent, false);

            for (var row = 0; row < 3; row++)
            {
                for (var col = -2; col <= 2; col++)
                {
                    var desk = GameObject.CreatePrimitive(PrimitiveType.Cube);
                    desk.name = $"Desk_{row}_{col}";
                    desk.transform.SetParent(seatingRoot, false);
                    desk.transform.position = new Vector3(col * 1.8f, 0.4f, -2f - row * 2f);
                    desk.transform.localScale = new Vector3(1.2f, 0.08f, 0.8f);
                    desk.GetComponent<Renderer>().sharedMaterial.color = new Color(0.3f, 0.25f, 0.2f);
                }
            }

            var avatarAnchor = new GameObject("AvatarAnchor").transform;
            avatarAnchor.SetParent(seatingRoot, false);
            avatarAnchor.position = new Vector3(1.5f, 0f, -3f);
            return avatarAnchor;
        }

        private static void BuildReturnPortal(Transform parent)
        {
            var returnGo = new GameObject("ReturnPortal");
            returnGo.transform.SetParent(parent, false);
            returnGo.transform.position = new Vector3(-10f, 1f, -10f);
            var col = returnGo.AddComponent<BoxCollider>();
            col.size = new Vector3(2f, 2f, 0.5f);
            col.isTrigger = true;
            returnGo.AddComponent<ReturnToCampusPortal>();

            var label = new GameObject("Label");
            label.transform.SetParent(returnGo.transform, false);
            var tmp = label.AddComponent<TextMeshPro>();
            tmp.text = "Return to Campus";
            tmp.fontSize = 3;
        }

        private static void BuildControlsUI(Transform parent, MediaDisplayController media)
        {
            var uiGo = new GameObject("ClassroomControls");
            uiGo.transform.SetParent(parent, false);

            var canvasGo = new GameObject("ControlsCanvas");
            canvasGo.transform.SetParent(uiGo.transform, false);
            var canvas = canvasGo.AddComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceOverlay;
            canvasGo.AddComponent<CanvasScaler>();
            canvasGo.AddComponent<GraphicRaycaster>();

            var prev = CreateButton(canvasGo.transform, "PrevSlide", new Vector2(-120, -220), "◀ Slide");
            var next = CreateButton(canvasGo.transform, "NextSlide", new Vector2(120, -220), "Slide ▶");
            var play = CreateButton(canvasGo.transform, "PlayVideo", new Vector2(-120, -280), "Play Video");
            var pause = CreateButton(canvasGo.transform, "PauseVideo", new Vector2(120, -280), "Pause");

            var controls = uiGo.AddComponent<ClassroomControlsUI>();
            var cso = new SerializedObject(controls);
            cso.FindProperty("mediaDisplay").objectReferenceValue = media;
            cso.FindProperty("prevSlideButton").objectReferenceValue = prev;
            cso.FindProperty("nextSlideButton").objectReferenceValue = next;
            cso.FindProperty("playVideoButton").objectReferenceValue = play;
            cso.FindProperty("pauseVideoButton").objectReferenceValue = pause;
            cso.ApplyModifiedPropertiesWithoutUndo();
        }

        private static Button CreateButton(Transform parent, string name, Vector2 pos, string label)
        {
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            var image = go.AddComponent<Image>();
            image.color = new Color(0.15f, 0.2f, 0.3f, 0.9f);
            var button = go.AddComponent<Button>();
            var rect = go.GetComponent<RectTransform>();
            rect.anchoredPosition = pos;
            rect.sizeDelta = new Vector2(160, 40);

            var textGo = new GameObject("Text");
            textGo.transform.SetParent(go.transform, false);
            var tmp = textGo.AddComponent<TextMeshProUGUI>();
            tmp.text = label;
            tmp.fontSize = 16;
            tmp.alignment = TextAlignmentOptions.Center;
            tmp.color = Color.white;
            var textRect = tmp.GetComponent<RectTransform>();
            textRect.anchorMin = Vector2.zero;
            textRect.anchorMax = Vector2.one;
            textRect.offsetMin = Vector2.zero;
            textRect.offsetMax = Vector2.zero;

            return button;
        }
    }
}
#endif
