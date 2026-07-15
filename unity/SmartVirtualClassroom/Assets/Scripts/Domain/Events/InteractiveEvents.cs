namespace SmartVirtualClassroom.Domain.Events
{
    public struct ObjectExplained
    {
        public string ObjectId;
        public string Explanation;
    }

    public struct SimulationStarted
    {
        public string SimulationId;
    }

    public struct InteractiveObjectsLoaded
    {
        public int Count;
        public string SceneId;
    }
}
