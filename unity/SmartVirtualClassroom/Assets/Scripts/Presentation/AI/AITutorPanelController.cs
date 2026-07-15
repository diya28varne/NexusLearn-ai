using System.Collections.Generic;
using System.Text;
using SmartVirtualClassroom.Core.Bootstrap;
using SmartVirtualClassroom.Core.Interfaces;
using SmartVirtualClassroom.Domain.Models;
using SmartVirtualClassroom.Infrastructure.Config;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace SmartVirtualClassroom.Presentation.AI
{
    /// <summary>World-space / screen AI tutor chat panel for VR and desktop.</summary>
    public sealed class AITutorPanelController : MonoBehaviour
    {
        [SerializeField] private GameObject panelRoot;
        [SerializeField] private TMP_InputField inputField;
        [SerializeField] private TMP_Text chatLog;
        [SerializeField] private TMP_Text statusText;
        [SerializeField] private Button sendButton;
        [SerializeField] private Button voiceButton;
        [SerializeField] private Button quizButton;
        [SerializeField] private KeyCode toggleKey = KeyCode.T;

        private IAITutorService _tutor;
        private AppConfig _config;
        private readonly StringBuilder _logBuilder = new();
        private VoiceInputController _voice;

        private void Awake()
        {
            if (sendButton != null) sendButton.onClick.AddListener(SendMessage);
            if (voiceButton != null) voiceButton.onClick.AddListener(OnVoicePressed);
            if (quizButton != null) quizButton.onClick.AddListener(StartQuiz);
            _voice = GetComponent<VoiceInputController>();
        }

        private void Start()
        {
            if (ServiceLocator.TryGet<IAITutorService>(out var tutor))
            {
                _tutor = tutor;
            }

            _config = Resources.Load<AppConfig>("Config/AppConfig");
            AppendLine("AI Tutor ready. Ask a question or request a quiz.");
            SetStatus(string.Empty);
        }

        private void Update()
        {
            if (Input.GetKeyDown(toggleKey) && panelRoot != null)
            {
                panelRoot.SetActive(!panelRoot.activeSelf);
            }
        }

        public void SendMessage()
        {
            if (_tutor == null || inputField == null) return;
            var message = inputField.text.Trim();
            if (string.IsNullOrEmpty(message)) return;

            AppendLine($"You: {message}");
            inputField.text = string.Empty;
            SetStatus("Thinking...");

            _tutor.Chat(message, new TutorContext(), response =>
            {
                AppendLine($"Tutor: {response.Reply}");
                SetStatus($"Responded in {response.LatencyMs}ms");

                if (response.SuggestedActions != null &&
                    response.SuggestedActions.Contains("start_quiz"))
                {
                    AppendLine("[Suggested: start quiz]");
                }
            }, error =>
            {
                AppendLine($"Error: {error}");
                SetStatus(string.Empty);
            });
        }

        private void OnVoicePressed()
        {
            if (_voice == null || !_config.EnableVoiceInput)
            {
                SendMessage();
                return;
            }

            SetStatus("Listening...");
            _voice.RecordAndSend(reply =>
            {
                AppendLine($"Tutor (voice): {reply}");
                SetStatus(string.Empty);
            }, error =>
            {
                AppendLine($"Voice error: {error}");
                SetStatus(string.Empty);
            });
        }

        private void StartQuiz()
        {
            var quizUi = FindFirstObjectByType<QuizUIController>();
            if (quizUi != null)
            {
                quizUi.BeginQuiz();
                return;
            }

            AppendLine("Quiz UI not found in scene.");
        }

        private void AppendLine(string line)
        {
            _logBuilder.AppendLine(line);
            if (chatLog != null)
            {
                chatLog.text = _logBuilder.ToString();
            }
        }

        private void SetStatus(string status)
        {
            if (statusText != null) statusText.text = status;
        }
    }
}
