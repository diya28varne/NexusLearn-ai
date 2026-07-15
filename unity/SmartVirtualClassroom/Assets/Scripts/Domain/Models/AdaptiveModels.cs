using System;
using System.Collections.Generic;
using Newtonsoft.Json;

namespace SmartVirtualClassroom.Domain.Models
{
    [Serializable]
    public class AdaptiveRecommendation
    {
        [JsonProperty("activity_type")] public string ActivityType;
        [JsonProperty("resource_id")] public string ResourceId;
        [JsonProperty("title")] public string Title;
        [JsonProperty("reason")] public string Reason;
        [JsonProperty("priority")] public string Priority;
        [JsonProperty("estimated_minutes")] public int EstimatedMinutes;
        [JsonProperty("delivery_mode")] public string DeliveryMode;
        [JsonProperty("scene_id")] public string SceneId;
        [JsonProperty("node_key")] public string NodeKey;
    }

    [Serializable]
    public class AdaptiveNextResponse
    {
        [JsonProperty("course_code")] public string CourseCode;
        [JsonProperty("learning_style")] public string LearningStyle;
        [JsonProperty("primary")] public AdaptiveRecommendation Primary;
        [JsonProperty("alternates")] public List<AdaptiveRecommendation> Alternates = new();
    }
}
