namespace SmartVirtualClassroom.Domain.Events
{
    public struct WhiteboardUpdated
    {
        public int StrokeCount;
    }

    public struct MediaLoaded
    {
        public int SlideCount;
        public int VideoCount;
    }

    public struct AvatarSpawned
    {
        public string DisplayName;
    }
}
