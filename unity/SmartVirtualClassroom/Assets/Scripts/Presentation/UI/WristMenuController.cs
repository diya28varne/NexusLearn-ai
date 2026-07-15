using SmartVirtualClassroom.Core.Bootstrap;
using SmartVirtualClassroom.Core.Constants;
using SmartVirtualClassroom.Core.Interfaces;
using SmartVirtualClassroom.Infrastructure.Config;
using TMPro;
using UnityEngine;

namespace SmartVirtualClassroom.Presentation.UI
{
    /// <summary>Simple wrist-attached menu showing user info and course context.</summary>
    public sealed class WristMenuController : MonoBehaviour
    {
        [SerializeField] private TMP_Text userNameText;
        [SerializeField] private TMP_Text courseText;
        [SerializeField] private TMP_Text sessionText;
        [SerializeField] private TMP_Text adaptiveText;
        [SerializeField] private Canvas canvas;
        [SerializeField] private KeyCode toggleKey = KeyCode.M;

        private bool _adaptiveFetched;

        private void Update()
        {
            if (Input.GetKeyDown(toggleKey) && canvas != null)
            {
                canvas.enabled = !canvas.enabled;
            }

            RefreshDisplay();
        }

        private void RefreshDisplay()
        {
            if (!ServiceLocator.TryGet<ISessionService>(out var sessionService)) return;

            if (userNameText != null && sessionService.CurrentUser != null)
            {
                userNameText.text = sessionService.CurrentUser.DisplayName;
            }

            if (courseText != null)
            {
                var courses = sessionService.CurrentUser?.EnrolledCourses;
                courseText.text = courses != null && courses.Count > 0
                    ? string.Join(", ", courses)
                    : CourseCodes.Default;
            }

            if (sessionText != null)
            {
                var session = sessionService.ActiveSession;
                sessionText.text = session != null
                    ? $"Session: {session.SceneId}"
                    : "No active session";
            }

            if (!_adaptiveFetched && adaptiveText != null && ServiceLocator.TryGet<IAdaptiveService>(out var adaptive))
            {
                _adaptiveFetched = true;
                var course = sessionService.CurrentUser?.EnrolledCourses?.Count > 0
                    ? sessionService.CurrentUser.EnrolledCourses[0]
                    : CourseCodes.Default;
                adaptive.GetNext(course, 60, response =>
                {
                    if (adaptiveText != null && response.Primary != null)
                    {
                        adaptiveText.text = $"Next: {response.Primary.Title}";
                    }
                }, _ => { _adaptiveFetched = false; });
            }
        }
    }
}
