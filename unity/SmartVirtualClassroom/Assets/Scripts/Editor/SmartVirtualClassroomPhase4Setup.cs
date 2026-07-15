#if UNITY_EDITOR
using SmartVirtualClassroom.Presentation.AI;
using TMPro;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;

namespace SmartVirtualClassroom.Editor
{
    /// <summary>Adds AI Tutor + Quiz UI to the Bootstrap [Managers] object.</summary>
    public static class SmartVirtualClassroomPhase4Setup
    {
        private const string MenuPath = "Smart Virtual Classroom/Setup AI Tutor UI (Phase 4)";

        [MenuItem(MenuPath)]
        public static void SetupAITutorUI()
        {
            var bootstrap = Object.FindFirstObjectByType<SmartVirtualClassroom.Presentation.Bootstrap.GameBootstrap>();
            if (bootstrap == null)
            {
                EditorUtility.DisplayDialog("Phase 4", "Open Bootstrap scene and run Phase 2 setup first.", "OK");
                return;
            }

            var managers = bootstrap.gameObject;
            if (managers.GetComponentInChildren<AITutorPanelController>() != null)
            {
                EditorUtility.DisplayDialog("Phase 4", "AI Tutor UI already exists on [Managers].", "OK");
                return;
            }

            BuildTutorUI(managers.transform);
            EditorUtility.SetDirty(managers);
            EditorUtility.DisplayDialog(
                "Phase 4 Complete",
                "AI Tutor panel added to [Managers].\nPress T to toggle.\nPress Play and ask the tutor a question.",
                "OK");
        }

        private static void BuildTutorUI(Transform parent)
        {
            var root = new GameObject("AI_Tutor_UI");
            root.transform.SetParent(parent, false);

            var canvas = root.AddComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceOverlay;
            root.AddComponent<CanvasScaler>();
            root.AddComponent<GraphicRaycaster>();

            var panel = new GameObject("TutorPanel");
            panel.transform.SetParent(root.transform, false);
            var panelImage = panel.AddComponent<Image>();
            panelImage.color = new Color(0.05f, 0.08f, 0.12f, 0.92f);
            var panelRect = panel.GetComponent<RectTransform>();
            panelRect.anchorMin = new Vector2(0.55f, 0.1f);
            panelRect.anchorMax = new Vector2(0.98f, 0.55f);
            panelRect.offsetMin = Vector2.zero;
            panelRect.offsetMax = Vector2.zero;

            var chatLog = CreateText(panel.transform, "ChatLog", new Vector2(0, 80), new Vector2(0, 260), 16, TextAlignmentOptions.TopLeft);
            var status = CreateText(panel.transform, "Status", new Vector2(0, -220), new Vector2(0, 30), 14, TextAlignmentOptions.Center);

            var inputGo = new GameObject("Input");
            inputGo.transform.SetParent(panel.transform, false);
            var inputRect = inputGo.AddComponent<RectTransform>();
            inputRect.anchoredPosition = new Vector2(0, -150);
            inputRect.sizeDelta = new Vector2(500, 36);
            var inputBg = inputGo.AddComponent<Image>();
            inputBg.color = new Color(0.12f, 0.14f, 0.18f);
            var input = inputGo.AddComponent<TMP_InputField>();
            var inputText = CreateText(inputGo.transform, "Text", Vector2.zero, new Vector2(480, 30), 16, TextAlignmentOptions.Left);
            input.textComponent = inputText;
            input.text = "Explain binary search trees";

            var sendBtn = CreateButton(panel.transform, "Send", new Vector2(-90, -190), "Send");
            var voiceBtn = CreateButton(panel.transform, "Voice", new Vector2(30, -190), "Voice");
            var quizBtn = CreateButton(panel.transform, "Quiz", new Vector2(150, -190), "Quiz");

            var quizPanel = new GameObject("QuizPanel");
            quizPanel.transform.SetParent(panel.transform, false);
            var quizRect = quizPanel.AddComponent<RectTransform>();
            quizRect.anchorMin = new Vector2(0.05f, 0.05f);
            quizRect.anchorMax = new Vector2(0.95f, 0.45f);
            quizRect.offsetMin = Vector2.zero;
            quizRect.offsetMax = Vector2.zero;
            quizPanel.AddComponent<Image>().color = new Color(0.08f, 0.1f, 0.14f, 0.95f);
            quizPanel.SetActive(false);

            var qText = CreateText(quizPanel.transform, "Question", new Vector2(0, 80), new Vector2(0, 80), 18, TextAlignmentOptions.Center);
            var resultText = CreateText(quizPanel.transform, "Result", new Vector2(0, -80), new Vector2(0, 60), 16, TextAlignmentOptions.Center);
            var options = new GameObject("Options").transform;
            options.SetParent(quizPanel.transform, false);
            var optRect = options.gameObject.AddComponent<RectTransform>();
            optRect.anchoredPosition = new Vector2(0, 10);
            optRect.sizeDelta = new Vector2(500, 120);

            var optionPrefab = CreateButton(options, "OptionPrefab", Vector2.zero, "Option");
            optionPrefab.gameObject.SetActive(false);
            var nextBtn = CreateButton(quizPanel.transform, "Next", new Vector2(0, -130), "Next");

            var tutor = root.AddComponent<AITutorPanelController>();
            root.AddComponent<VoiceInputController>();
            var quiz = root.AddComponent<QuizUIController>();

            var tso = new SerializedObject(tutor);
            tso.FindProperty("panelRoot").objectReferenceValue = panel;
            tso.FindProperty("inputField").objectReferenceValue = input;
            tso.FindProperty("chatLog").objectReferenceValue = chatLog;
            tso.FindProperty("statusText").objectReferenceValue = status;
            tso.FindProperty("sendButton").objectReferenceValue = sendBtn;
            tso.FindProperty("voiceButton").objectReferenceValue = voiceBtn;
            tso.FindProperty("quizButton").objectReferenceValue = quizBtn;
            tso.ApplyModifiedPropertiesWithoutUndo();

            var qso = new SerializedObject(quiz);
            qso.FindProperty("panelRoot").objectReferenceValue = quizPanel;
            qso.FindProperty("questionText").objectReferenceValue = qText;
            qso.FindProperty("optionsContainer").objectReferenceValue = options;
            qso.FindProperty("optionButtonPrefab").objectReferenceValue = optionPrefab;
            qso.FindProperty("resultText").objectReferenceValue = resultText;
            qso.FindProperty("nextButton").objectReferenceValue = nextBtn;
            qso.ApplyModifiedPropertiesWithoutUndo();
        }

        private static TMP_Text CreateText(Transform parent, string name, Vector2 pos, Vector2 size, float fontSize, TextAlignmentOptions align)
        {
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            var tmp = go.AddComponent<TextMeshProUGUI>();
            tmp.fontSize = fontSize;
            tmp.alignment = align;
            tmp.color = Color.white;
            var rect = tmp.GetComponent<RectTransform>();
            rect.anchoredPosition = pos;
            rect.sizeDelta = size;
            return tmp;
        }

        private static Button CreateButton(Transform parent, string name, Vector2 pos, string label)
        {
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            go.AddComponent<Image>().color = new Color(0.15f, 0.25f, 0.4f);
            var btn = go.AddComponent<Button>();
            var rect = go.GetComponent<RectTransform>();
            rect.anchoredPosition = pos;
            rect.sizeDelta = new Vector2(100, 34);
            CreateText(go.transform, "Label", Vector2.zero, rect.sizeDelta, 14, TextAlignmentOptions.Center).text = label;
            return btn;
        }
    }
}
#endif
