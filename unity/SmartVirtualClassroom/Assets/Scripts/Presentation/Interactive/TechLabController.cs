using SmartVirtualClassroom.Core.Bootstrap;
using SmartVirtualClassroom.Core.Constants;
using SmartVirtualClassroom.Core.Interfaces;
using SmartVirtualClassroom.Presentation.Avatars;
using UnityEngine;

namespace SmartVirtualClassroom.Presentation.Interactive
{
    /// <summary>Orchestrates Tech Lab: object catalog, AI explanations, and circuit simulation.</summary>
    public sealed class TechLabController : MonoBehaviour
    {
        [SerializeField] private InteractiveObjectManager objectManager;
        [SerializeField] private ObjectExplainPanel explainPanel;
        [SerializeField] private SimulationController simulationController;
        [SerializeField] private LocalAvatarManager avatarManager;

        private ISessionService _sessionService;

        private void Start()
        {
            _sessionService = ServiceLocator.Get<ISessionService>();
            BindEducationalObjects();
            EnsureAvatar();
        }

        private void BindEducationalObjects()
        {
            if (explainPanel == null) return;

            var objects = FindObjectsByType<EducationalObject>(FindObjectsSortMode.None);
            foreach (var obj in objects)
            {
                obj.BindExplainPanel(explainPanel);
            }
        }

        private void EnsureAvatar()
        {
            if (avatarManager == null || _sessionService.CurrentUser == null) return;
            avatarManager.SpawnAvatar(_sessionService.CurrentUser);
        }
    }
}
