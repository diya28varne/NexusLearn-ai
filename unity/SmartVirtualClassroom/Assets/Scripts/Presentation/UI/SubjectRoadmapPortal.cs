using SmartVirtualClassroom.Core.Bootstrap;
using SmartVirtualClassroom.Core.Constants;
using SmartVirtualClassroom.Core.Interfaces;
using SmartVirtualClassroom.Domain.Models;
using UnityEngine;

namespace SmartVirtualClassroom.Presentation.UI
{
    /// <summary>
    /// Walk-up subject kiosk in Main Tower — shows placement prep roadmap on trigger.
    /// </summary>
    public sealed class SubjectRoadmapPortal : MonoBehaviour
    {
        [SerializeField] private string subjectKey = "dsa";
        [SerializeField] private string displayLabel = "DSA";

        public void Configure(string key, string label)
        {
            subjectKey = key;
            displayLabel = label;
        }

        private ICampusService _campus;
        private SubjectRoadmapModel _activeRoadmap;
        private string _statusMessage = "Walk in to view roadmap";
        private bool _showPanel;

        private void Start()
        {
            ServiceLocator.TryGet<ICampusService>(out _campus);
        }

        private void OnTriggerEnter(Collider other)
        {
            if (!other.CompareTag(Tags.Player)) return;
            LoadRoadmap();
        }

        private void LoadRoadmap()
        {
            if (_campus == null)
            {
                _statusMessage = "Campus service unavailable";
                _showPanel = true;
                return;
            }

            _statusMessage = $"Loading {displayLabel} roadmap...";
            _showPanel = true;
            _campus.GetSubjectRoadmap(CourseCodes.Default, subjectKey, roadmap =>
            {
                _activeRoadmap = roadmap;
                _statusMessage = roadmap.RecommendedNext != null
                    ? $"Next: {roadmap.RecommendedNext}"
                    : "Roadmap ready";
            }, err =>
            {
                _statusMessage = err;
                _activeRoadmap = null;
            });
        }

        private void OnGUI()
        {
            if (!_showPanel) return;

            var box = new Rect(20, 20, 420, 360);
            GUI.Box(box, $"{displayLabel} Roadmap");

            var y = 50f;
            GUI.Label(new Rect(30, y, 380, 24), _statusMessage);
            y += 28f;

            if (_activeRoadmap?.Steps == null) return;

            GUI.Label(new Rect(30, y, 380, 24), $"Progress: {_activeRoadmap.ProgressPercent:0}%");
            y += 28f;

            foreach (var step in _activeRoadmap.Steps)
            {
                if (y > 320f) break;
                GUI.Label(new Rect(30, y, 380, 22), $"• [{step.Status}] {step.Title} (~{step.EstimatedHours}h)");
                y += 22f;
            }

            if (GUI.Button(new Rect(340, 330, 80, 24), "Close"))
            {
                _showPanel = false;
            }
        }
    }
}
