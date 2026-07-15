using System.Text;
using SmartVirtualClassroom.Domain.Models;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace SmartVirtualClassroom.Presentation.Interactive
{
    /// <summary>Displays AI-triggered object explanations in VR / desktop overlay.</summary>
    public sealed class ObjectExplainPanel : MonoBehaviour
    {
        [SerializeField] private GameObject panelRoot;
        [SerializeField] private TMP_Text titleText;
        [SerializeField] private TMP_Text bodyText;
        [SerializeField] private TMP_Text followUpText;
        [SerializeField] private Button closeButton;
        [SerializeField] private KeyCode toggleKey = KeyCode.O;

        private readonly StringBuilder _followUpBuilder = new();

        private void Awake()
        {
            if (closeButton != null) closeButton.onClick.AddListener(Hide);
            Hide();
        }

        private void Update()
        {
            if (Input.GetKeyDown(toggleKey) && panelRoot != null && panelRoot.activeSelf)
            {
                Hide();
            }
        }

        public void ShowLoading(string objectName)
        {
            EnsureVisible();
            if (titleText != null) titleText.text = objectName;
            if (bodyText != null) bodyText.text = "Generating explanation...";
            if (followUpText != null) followUpText.text = string.Empty;
        }

        public void ShowExplanation(string objectName, ExplainObjectResponse response)
        {
            EnsureVisible();
            if (titleText != null) titleText.text = objectName;
            if (bodyText != null) bodyText.text = response.Explanation;

            _followUpBuilder.Clear();
            if (response.FollowUpQuestions != null && response.FollowUpQuestions.Count > 0)
            {
                _followUpBuilder.AppendLine("Follow-up questions:");
                foreach (var q in response.FollowUpQuestions)
                {
                    _followUpBuilder.AppendLine($"• {q}");
                }
            }

            if (followUpText != null) followUpText.text = _followUpBuilder.ToString();
        }

        public void ShowError(string objectName, string error)
        {
            EnsureVisible();
            if (titleText != null) titleText.text = objectName;
            if (bodyText != null) bodyText.text = $"Could not explain object: {error}";
            if (followUpText != null) followUpText.text = string.Empty;
        }

        public void Hide()
        {
            if (panelRoot != null) panelRoot.SetActive(false);
        }

        private void EnsureVisible()
        {
            if (panelRoot != null) panelRoot.SetActive(true);
        }
    }
}
