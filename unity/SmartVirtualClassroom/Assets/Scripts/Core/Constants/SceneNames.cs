namespace SmartVirtualClassroom.Core.Constants
{
    /// <summary>Unity scene names matching build settings order.</summary>
    public static class SceneNames
    {
        public const string Bootstrap = "Bootstrap";
        public const string MainTower = "MainTower";
        public const string LectureHall = "LectureHall";
        public const string TechLab = "TechLab";
        public const string Library = "Library";
    }

    /// <summary>API scene identifiers sent to the backend.</summary>
    public static class SceneIds
    {
        public const string MainTower = "main_tower";
        public const string LectureHall = "lecture_hall";
        public const string TechLab = "tech_lab";
        public const string Library = "library";
    }

    public static class CourseCodes
    {
        public const string Default = "CS301";
    }

    public static class Tags
    {
        public const string Player = "Player";
        public const string Portal = "Portal";
        public const string SpawnPoint = "SpawnPoint";
        public const string EducationalObject = "EducationalObject";
    }
}
