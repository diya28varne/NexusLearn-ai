#if UNITY_EDITOR
using SmartVirtualClassroom.Core.Constants;
using SmartVirtualClassroom.Presentation.Avatars;
using SmartVirtualClassroom.Presentation.Environment;
using SmartVirtualClassroom.Presentation.Interactive;
using TMPro;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;
using UnityEngine.XR.Interaction.Toolkit;
using UnityEngine.XR.Interaction.Toolkit.Interactables;

namespace SmartVirtualClassroom.Editor
{
    /// <summary>Builds Tech Lab interactive learning scene with clickable 3D objects and simulations.</summary>
    public static class SmartVirtualClassroomPhase5Setup
    {
        private const string MenuTechLab = "Smart Virtual Classroom/Setup Tech Lab (Phase 5)";
        private const string MenuLibrary = "Smart Virtual Classroom/Setup Library Books (Phase 5)";
        private const string ScenesPath = "Assets/_Project/Scenes";

        [MenuItem(MenuTechLab)]
        public static void SetupTechLab()
        {
            SmartVirtualClassroomSetup.EnsureTagPublic(Tags.EducationalObject);

            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);

            var lightGo = new GameObject("Directional Light");
            var light = lightGo.AddComponent<Light>();
            light.type = LightType.Directional;
            light.intensity = 1.2f;
            lightGo.transform.rotation = Quaternion.Euler(55f, -25f, 0f);

            var root = new GameObject("TechLab_Root");
            BuildLabRoom(root.transform);

            var explainPanel = BuildExplainPanel(root.transform);
            var circuitSim = BuildCircuitZone(root.transform);
            var simHighlight = circuitSim.transform.Find("ZoneHighlight")?.gameObject;

            BuildEducationalObject(root.transform, "CPU_Chip", "cpu_chip_01", SceneIds.TechLab,
                new Vector3(-4f, 1.1f, 2f), PrimitiveType.Cube, new Vector3(0.6f, 0.08f, 0.6f),
                new Color(0.2f, 0.22f, 0.28f), explainPanel);

            BuildEducationalObject(root.transform, "Circuit_Board", "circuit_board_01", SceneIds.TechLab,
                new Vector3(-1.5f, 1f, 3f), PrimitiveType.Cube, new Vector3(1.2f, 0.05f, 0.8f),
                new Color(0.08f, 0.35f, 0.15f), explainPanel);

            BuildEducationalObject(root.transform, "Microscope", "microscope_01", SceneIds.TechLab,
                new Vector3(2f, 1.2f, 2.5f), PrimitiveType.Cylinder, new Vector3(0.35f, 0.5f, 0.35f),
                new Color(0.45f, 0.45f, 0.5f), explainPanel);

            BuildEducationalObject(root.transform, "Logic_Gate", "logic_gate_01", SceneIds.TechLab,
                new Vector3(4.5f, 1f, 1f), PrimitiveType.Cube, new Vector3(0.5f, 0.4f, 0.25f),
                new Color(0.55f, 0.35f, 0.15f), explainPanel);

            BuildEducationalObject(root.transform, "Beaker", "beaker_01", SceneIds.TechLab,
                new Vector3(0f, 1f, -2f), PrimitiveType.Cylinder, new Vector3(0.35f, 0.45f, 0.35f),
                new Color(0.7f, 0.85f, 0.95f, 0.6f), explainPanel);

            BuildReturnPortal(root.transform);

            var spawn = new GameObject("SpawnPoint");
            spawn.transform.SetParent(root.transform, false);
            spawn.transform.position = new Vector3(0f, 0.1f, -6f);
            spawn.tag = Tags.SpawnPoint;

            root.AddComponent<SceneSpawnController>();
            var avatarManager = root.AddComponent<LocalAvatarManager>();
            var objectManager = root.AddComponent<InteractiveObjectManager>();
            var simulation = root.AddComponent<SimulationController>();
            var techLab = root.AddComponent<TechLabController>();

            var omso = new SerializedObject(objectManager);
            omso.FindProperty("sceneId").stringValue = SceneIds.TechLab;
            omso.ApplyModifiedPropertiesWithoutUndo();

            var sso = new SerializedObject(simulation);
            sso.FindProperty("circuitSimulator").objectReferenceValue = circuitSim;
            sso.FindProperty("simulationZoneHighlight").objectReferenceValue = simHighlight;
            sso.ApplyModifiedPropertiesWithoutUndo();

            var tlso = new SerializedObject(techLab);
            tlso.FindProperty("objectManager").objectReferenceValue = objectManager;
            tlso.FindProperty("explainPanel").objectReferenceValue = explainPanel;
            tlso.FindProperty("simulationController").objectReferenceValue = simulation;
            tlso.FindProperty("avatarManager").objectReferenceValue = avatarManager;
            tlso.ApplyModifiedPropertiesWithoutUndo();

            EditorSceneManager.SaveScene(SceneManager.GetActiveScene(), $"{ScenesPath}/{SceneNames.TechLab}.unity");
            AssetDatabase.SaveAssets();

            EditorUtility.DisplayDialog(
                "Phase 5 Complete",
                "Tech Lab scene created with 5 interactive objects, AI explain panel, and AND-gate simulation.\n\n" +
                "Click objects in Play mode (mouse or XR ray) for AI explanations.\n" +
                "Select the Logic Gate to activate the circuit demo.",
                "OK");
        }

        [MenuItem(MenuLibrary)]
        public static void SetupLibraryBooks()
        {
            SmartVirtualClassroomSetup.EnsureTagPublic(Tags.EducationalObject);

            var scenePath = $"{ScenesPath}/{SceneNames.Library}.unity";
            if (!System.IO.File.Exists(scenePath))
            {
                EditorUtility.DisplayDialog("Phase 5", "Run Phase 2 setup first to create the Library scene.", "OK");
                return;
            }

            EditorSceneManager.OpenScene(scenePath);
            var root = GameObject.Find("Library_Root") ?? new GameObject("Library_Root");

            var explainPanel = Object.FindFirstObjectByType<ObjectExplainPanel>();
            if (explainPanel == null)
            {
                explainPanel = BuildExplainPanel(root.transform);
            }

            BuildLibraryBook(root.transform, "Book_Algorithms", "book_algorithms_01",
                new Vector3(-2f, 1.2f, 1f), new Color(0.15f, 0.25f, 0.55f), explainPanel);
            BuildLibraryBook(root.transform, "Book_Networks", "book_networks_01",
                new Vector3(2f, 1.2f, 1f), new Color(0.45f, 0.2f, 0.15f), explainPanel);

            if (root.GetComponent<InteractiveObjectManager>() == null)
            {
                var mgr = root.AddComponent<InteractiveObjectManager>();
                var mso = new SerializedObject(mgr);
                mso.FindProperty("sceneId").stringValue = SceneIds.Library;
                mso.ApplyModifiedPropertiesWithoutUndo();
            }

            root.AddComponent<SceneSpawnController>();
            EditorSceneManager.MarkSceneDirty(SceneManager.GetActiveScene());
            EditorSceneManager.SaveScene(SceneManager.GetActiveScene());

            EditorUtility.DisplayDialog("Phase 5", "Library interactive books added.", "OK");
        }

        private static void BuildLabRoom(Transform parent)
        {
            var floor = GameObject.CreatePrimitive(PrimitiveType.Plane);
            floor.name = "Floor";
            floor.transform.SetParent(parent, false);
            floor.transform.localScale = new Vector3(2f, 1f, 2f);
            floor.GetComponent<Renderer>().sharedMaterial.color = new Color(0.18f, 0.2f, 0.22f);

            CreateWall(parent, "Wall_Back", new Vector3(0f, 2.5f, 10f), new Vector3(20f, 5f, 0.3f));
            CreateWall(parent, "Wall_Front", new Vector3(0f, 2.5f, -10f), new Vector3(20f, 5f, 0.3f));
            CreateWall(parent, "Wall_Left", new Vector3(-10f, 2.5f, 0f), new Vector3(0.3f, 5f, 20f));
            CreateWall(parent, "Wall_Right", new Vector3(10f, 2.5f, 0f), new Vector3(0.3f, 5f, 20f));

            var bench = GameObject.CreatePrimitive(PrimitiveType.Cube);
            bench.name = "Lab_Bench";
            bench.transform.SetParent(parent, false);
            bench.transform.position = new Vector3(0f, 0.85f, 1.5f);
            bench.transform.localScale = new Vector3(8f, 0.15f, 2.5f);
            bench.GetComponent<Renderer>().sharedMaterial.color = new Color(0.32f, 0.34f, 0.38f);
        }

        private static void CreateWall(Transform parent, string name, Vector3 pos, Vector3 scale)
        {
            var wall = GameObject.CreatePrimitive(PrimitiveType.Cube);
            wall.name = name;
            wall.transform.SetParent(parent, false);
            wall.transform.position = pos;
            wall.transform.localScale = scale;
            wall.GetComponent<Renderer>().sharedMaterial.color = new Color(0.5f, 0.54f, 0.58f);
        }

        private static EducationalObject BuildEducationalObject(
            Transform parent,
            string name,
            string objectId,
            string sceneId,
            Vector3 position,
            PrimitiveType primitive,
            Vector3 scale,
            Color color,
            ObjectExplainPanel explainPanel)
        {
            var go = GameObject.CreatePrimitive(primitive);
            go.name = name;
            go.transform.SetParent(parent, false);
            go.transform.position = position;
            go.transform.localScale = scale;
            go.tag = Tags.EducationalObject;

            var renderer = go.GetComponent<Renderer>();
            renderer.sharedMaterial.color = color;

            var labelGo = new GameObject("Label");
            labelGo.transform.SetParent(go.transform, false);
            labelGo.transform.localPosition = new Vector3(0f, scale.y + 0.35f, 0f);
            var label = labelGo.AddComponent<TextMeshPro>();
            label.text = name.Replace('_', ' ');
            label.fontSize = 2.5f;
            label.alignment = TextAlignmentOptions.Center;

            go.AddComponent<EducationalObject>();
            var obj = go.GetComponent<EducationalObject>();

            var eso = new SerializedObject(obj);
            eso.FindProperty("objectId").stringValue = objectId;
            eso.FindProperty("sceneId").stringValue = sceneId;
            eso.FindProperty("displayName").stringValue = name.Replace('_', ' ');
            eso.FindProperty("label").objectReferenceValue = label;
            eso.FindProperty("highlightRenderer").objectReferenceValue = renderer;
            eso.FindProperty("explainPanel").objectReferenceValue = explainPanel;
            eso.ApplyModifiedPropertiesWithoutUndo();

            return obj;
        }

        private static void BuildLibraryBook(
            Transform parent,
            string name,
            string objectId,
            Vector3 position,
            Color color,
            ObjectExplainPanel explainPanel)
        {
            var go = GameObject.CreatePrimitive(PrimitiveType.Cube);
            go.name = name;
            go.transform.SetParent(parent, false);
            go.transform.position = position;
            go.transform.localScale = new Vector3(0.25f, 0.35f, 0.08f);
            go.tag = Tags.EducationalObject;
            var renderer = go.GetComponent<Renderer>();
            renderer.sharedMaterial.color = color;

            var labelGo = new GameObject("Label");
            labelGo.transform.SetParent(go.transform, false);
            labelGo.transform.localPosition = new Vector3(0f, 0.45f, 0f);
            var label = labelGo.AddComponent<TextMeshPro>();
            label.text = name.Replace('_', ' ');
            label.fontSize = 2f;

            var book = go.AddComponent<LibraryBookInteractable>();
            var bso = new SerializedObject(book);
            bso.FindProperty("objectId").stringValue = objectId;
            bso.FindProperty("sceneId").stringValue = SceneIds.Library;
            bso.FindProperty("displayName").stringValue = name.Replace('_', ' ');
            bso.FindProperty("label").objectReferenceValue = label;
            bso.FindProperty("highlightRenderer").objectReferenceValue = renderer;
            bso.FindProperty("explainPanel").objectReferenceValue = explainPanel;
            bso.ApplyModifiedPropertiesWithoutUndo();
        }

        private static ObjectExplainPanel BuildExplainPanel(Transform parent)
        {
            var uiRoot = new GameObject("ObjectExplain_UI");
            uiRoot.transform.SetParent(parent, false);

            var canvasGo = new GameObject("Canvas");
            canvasGo.transform.SetParent(uiRoot.transform, false);
            var canvas = canvasGo.AddComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceOverlay;
            canvasGo.AddComponent<CanvasScaler>();
            canvasGo.AddComponent<GraphicRaycaster>();

            var panel = new GameObject("ExplainPanel");
            panel.transform.SetParent(canvasGo.transform, false);
            var panelImage = panel.AddComponent<Image>();
            panelImage.color = new Color(0.04f, 0.08f, 0.12f, 0.94f);
            var panelRect = panel.GetComponent<RectTransform>();
            panelRect.anchorMin = new Vector2(0.02f, 0.45f);
            panelRect.anchorMax = new Vector2(0.48f, 0.95f);
            panelRect.offsetMin = Vector2.zero;
            panelRect.offsetMax = Vector2.zero;

            var title = CreateUiText(panel.transform, "Title", new Vector2(0, 180), 22, TextAlignmentOptions.Center);
            var body = CreateUiText(panel.transform, "Body", new Vector2(0, 20), 16, TextAlignmentOptions.TopLeft);
            var followUp = CreateUiText(panel.transform, "FollowUp", new Vector2(0, -160), 14, TextAlignmentOptions.TopLeft);
            var closeBtn = CreateUiButton(panel.transform, "Close", new Vector2(0, -220), "Close");

            var explain = uiRoot.AddComponent<ObjectExplainPanel>();
            var exso = new SerializedObject(explain);
            exso.FindProperty("panelRoot").objectReferenceValue = panel;
            exso.FindProperty("titleText").objectReferenceValue = title;
            exso.FindProperty("bodyText").objectReferenceValue = body;
            exso.FindProperty("followUpText").objectReferenceValue = followUp;
            exso.FindProperty("closeButton").objectReferenceValue = closeBtn;
            exso.ApplyModifiedPropertiesWithoutUndo();

            panel.SetActive(false);
            return explain;
        }

        private static CircuitSimulator BuildCircuitZone(Transform parent)
        {
            var zone = new GameObject("CircuitSimulationZone");
            zone.transform.SetParent(parent, false);
            zone.transform.position = new Vector3(6f, 0.5f, -4f);

            var highlight = GameObject.CreatePrimitive(PrimitiveType.Cube);
            highlight.name = "ZoneHighlight";
            highlight.transform.SetParent(zone.transform, false);
            highlight.transform.localScale = new Vector3(3f, 0.05f, 2f);
            highlight.GetComponent<Renderer>().sharedMaterial.color = new Color(0.2f, 0.9f, 0.4f, 0.35f);
            highlight.SetActive(false);

            var gate = GameObject.CreatePrimitive(PrimitiveType.Cube);
            gate.name = "AND_Gate";
            gate.transform.SetParent(zone.transform, false);
            gate.transform.localPosition = new Vector3(0f, 0.5f, 0f);
            gate.transform.localScale = new Vector3(0.8f, 0.5f, 0.3f);
            gate.GetComponent<Renderer>().sharedMaterial.color = new Color(0.6f, 0.4f, 0.1f);

            var led = GameObject.CreatePrimitive(PrimitiveType.Sphere);
            led.name = "OutputLED";
            led.transform.SetParent(zone.transform, false);
            led.transform.localPosition = new Vector3(1.2f, 0.5f, 0f);
            led.transform.localScale = Vector3.one * 0.25f;

            var canvasGo = new GameObject("SimUI");
            canvasGo.transform.SetParent(zone.transform, false);
            var canvas = canvasGo.AddComponent<Canvas>();
            canvas.renderMode = RenderMode.WorldSpace;
            var rect = canvasGo.GetComponent<RectTransform>();
            rect.sizeDelta = new Vector2(400, 200);
            rect.localScale = new Vector3(0.005f, 0.005f, 0.005f);
            rect.localPosition = new Vector3(0f, 1.2f, 0f);

            var toggleA = CreateWorldToggle(canvasGo.transform, "InputA", new Vector2(-80, 40), "Input A");
            var toggleB = CreateWorldToggle(canvasGo.transform, "InputB", new Vector2(80, 40), "Input B");

            var sim = zone.AddComponent<CircuitSimulator>();
            var sso = new SerializedObject(sim);
            sso.FindProperty("inputA").objectReferenceValue = toggleA;
            sso.FindProperty("inputB").objectReferenceValue = toggleB;
            sso.FindProperty("outputLed").objectReferenceValue = led.GetComponent<Renderer>();
            sso.ApplyModifiedPropertiesWithoutUndo();

            var label = new GameObject("Label");
            label.transform.SetParent(zone.transform, false);
            label.transform.localPosition = new Vector3(0f, 1.5f, 0f);
            var tmp = label.AddComponent<TextMeshPro>();
            tmp.text = "AND Gate Simulation";
            tmp.fontSize = 2.5f;
            tmp.alignment = TextAlignmentOptions.Center;

            return sim;
        }

        private static Toggle CreateWorldToggle(Transform parent, string name, Vector2 pos, string labelText)
        {
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            var toggle = go.AddComponent<Toggle>();
            var rect = go.GetComponent<RectTransform>();
            rect.anchoredPosition = pos;
            rect.sizeDelta = new Vector2(120, 30);

            var bg = new GameObject("Background");
            bg.transform.SetParent(go.transform, false);
            bg.AddComponent<Image>().color = new Color(0.2f, 0.22f, 0.28f);
            var bgRect = bg.GetComponent<RectTransform>();
            bgRect.anchorMin = Vector2.zero;
            bgRect.anchorMax = Vector2.one;
            bgRect.offsetMin = Vector2.zero;
            bgRect.offsetMax = Vector2.zero;

            var check = new GameObject("Checkmark");
            check.transform.SetParent(bg.transform, false);
            check.AddComponent<Image>().color = new Color(0.2f, 0.9f, 0.35f);
            var checkRect = check.GetComponent<RectTransform>();
            checkRect.anchorMin = new Vector2(0.1f, 0.1f);
            checkRect.anchorMax = new Vector2(0.9f, 0.9f);
            checkRect.offsetMin = Vector2.zero;
            checkRect.offsetMax = Vector2.zero;

            toggle.targetGraphic = bg.GetComponent<Image>();
            toggle.graphic = check.GetComponent<Image>();

            var textGo = new GameObject("Label");
            textGo.transform.SetParent(go.transform, false);
            var tmp = textGo.AddComponent<TextMeshProUGUI>();
            tmp.text = labelText;
            tmp.fontSize = 14;
            var textRect = tmp.GetComponent<RectTransform>();
            textRect.anchoredPosition = new Vector2(70, 0);
            textRect.sizeDelta = new Vector2(100, 30);

            return toggle;
        }

        private static void BuildReturnPortal(Transform parent)
        {
            var returnGo = new GameObject("ReturnPortal");
            returnGo.transform.SetParent(parent, false);
            returnGo.transform.position = new Vector3(-8f, 1f, -8f);
            var col = returnGo.AddComponent<BoxCollider>();
            col.size = new Vector3(2f, 2f, 0.5f);
            col.isTrigger = true;
            returnGo.AddComponent<ReturnToCampusPortal>();

            var label = new GameObject("Label");
            label.transform.SetParent(returnGo.transform, false);
            label.AddComponent<TextMeshPro>().text = "Return to Campus";
            label.GetComponent<TextMeshPro>().fontSize = 3;
        }

        private static TextMeshProUGUI CreateUiText(Transform parent, string name, Vector2 pos, float size, TextAlignmentOptions align)
        {
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            var tmp = go.AddComponent<TextMeshProUGUI>();
            tmp.fontSize = size;
            tmp.alignment = align;
            tmp.color = Color.white;
            var rect = tmp.GetComponent<RectTransform>();
            rect.anchoredPosition = pos;
            rect.sizeDelta = new Vector2(420, 280);
            return tmp;
        }

        private static Button CreateUiButton(Transform parent, string name, Vector2 pos, string label)
        {
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            go.AddComponent<Image>().color = new Color(0.15f, 0.22f, 0.32f, 0.95f);
            var button = go.AddComponent<Button>();
            var rect = go.GetComponent<RectTransform>();
            rect.anchoredPosition = pos;
            rect.sizeDelta = new Vector2(120, 36);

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
