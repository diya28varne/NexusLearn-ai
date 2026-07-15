using System;
using System.Collections.Generic;
using Newtonsoft.Json;

namespace SmartVirtualClassroom.Domain.Models
{
    [Serializable]
    public class RoadmapStepModel
    {
        [JsonProperty("step_key")] public string StepKey;
        [JsonProperty("title")] public string Title;
        [JsonProperty("estimated_hours")] public int EstimatedHours;
        [JsonProperty("topic_tag")] public string TopicTag;
        [JsonProperty("status")] public string Status;
        [JsonProperty("mastery")] public float Mastery;
    }

    [Serializable]
    public class SubjectRoadmapModel
    {
        [JsonProperty("subject_key")] public string SubjectKey;
        [JsonProperty("display_name")] public string DisplayName;
        [JsonProperty("description")] public string Description;
        [JsonProperty("color")] public string Color;
        [JsonProperty("progress_percent")] public float ProgressPercent;
        [JsonProperty("steps")] public List<RoadmapStepModel> Steps = new();
        [JsonProperty("recommended_next")] public string RecommendedNext;
    }

    [Serializable]
    public class MainTowerRoadmapsModel
    {
        [JsonProperty("course_code")] public string CourseCode;
        [JsonProperty("hub_scene")] public string HubScene;
        [JsonProperty("subjects")] public List<SubjectRoadmapModel> Subjects = new();
    }
}
