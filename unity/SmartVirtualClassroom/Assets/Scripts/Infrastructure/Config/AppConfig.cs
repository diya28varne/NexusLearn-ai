using UnityEngine;

namespace SmartVirtualClassroom.Infrastructure.Config
{
    /// <summary>Runtime configuration loaded from Resources/Config/AppConfig.</summary>
    [CreateAssetMenu(fileName = "AppConfig", menuName = "Smart Virtual Classroom/App Config")]
    public class AppConfig : ScriptableObject
    {
        [Header("API")]
        [Tooltip("FastAPI base URL including /api/v1")]
        public string ApiBaseUrl = "http://localhost:8000/api/v1";

        [Tooltip("Dev auth token (maps to backend DEV_AUTH_BYPASS)")]
        public string DevAuthToken = "dev-token";

        [Header("Defaults")]
        public string DefaultCourseCode = "CS301";
        public string DefaultLessonId = "week_1_intro";

        [Header("AI Tutor")]
        public int QuizQuestionCount = 3;
        public bool EnableVoiceInput = true;
        public int VoiceRecordSeconds = 5;

        [Header("Session")]
        public float HeartbeatIntervalSeconds = 30f;

        [Header("Locomotion")]
        public float MoveSpeed = 2.5f;
        public bool TeleportEnabled = true;

        [Header("Quest Performance (Phase 7)")]
        [Tooltip("Target frame rate for Quest builds (72 recommended)")]
        public int TargetFrameRate = 72;

        [Tooltip("Log warning when FPS drops below this value")]
        public int FpsWarningThreshold = 60;

        [Tooltip("Show FPS overlay in Play mode")]
        public bool ShowFpsOverlay = true;
    }
}
