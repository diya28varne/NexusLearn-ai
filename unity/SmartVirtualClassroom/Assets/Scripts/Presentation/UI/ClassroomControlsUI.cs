using SmartVirtualClassroom.Presentation.Classroom;
using UnityEngine;
using UnityEngine.UI;

namespace SmartVirtualClassroom.Presentation.UI
{
    /// <summary>Instructor/student controls for slides and video playback.</summary>
    public sealed class ClassroomControlsUI : MonoBehaviour
    {
        [SerializeField] private MediaDisplayController mediaDisplay;
        [SerializeField] private Button prevSlideButton;
        [SerializeField] private Button nextSlideButton;
        [SerializeField] private Button playVideoButton;
        [SerializeField] private Button pauseVideoButton;

        private void Awake()
        {
            if (prevSlideButton != null) prevSlideButton.onClick.AddListener(() => mediaDisplay?.PreviousSlide());
            if (nextSlideButton != null) nextSlideButton.onClick.AddListener(() => mediaDisplay?.NextSlide());
            if (playVideoButton != null) playVideoButton.onClick.AddListener(() => mediaDisplay?.PlayVideo());
            if (pauseVideoButton != null) pauseVideoButton.onClick.AddListener(() => mediaDisplay?.PauseVideo());
        }
    }
}
