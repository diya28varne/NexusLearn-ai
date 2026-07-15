namespace SmartVirtualClassroom.Domain.Events
{
    public struct LoadingStatusChanged
    {
        public string Message;
        public float Progress;
    }

    public struct SessionStarted
    {
        public string SceneId;
        public string UnitySceneName;
    }

    public struct SceneLoadCompleted
    {
        public string SceneName;
        public bool Success;
    }

    public struct PortalEntered
    {
        public string TargetScene;
        public string SceneId;
        public string CourseCode;
    }
}
