using System;
using System.Collections.Generic;
using Newtonsoft.Json;

namespace SmartVirtualClassroom.Domain.Models
{
    [Serializable]
    public class InteractiveObjectData
    {
        [JsonProperty("id")] public string Id;
        [JsonProperty("object_id")] public string ObjectId;
        [JsonProperty("scene_id")] public string SceneId;
        [JsonProperty("course_code")] public string CourseCode;
        [JsonProperty("display_name")] public string DisplayName;
        [JsonProperty("description")] public string Description;
        [JsonProperty("knowledge_tags")] public List<string> KnowledgeTags = new();
        [JsonProperty("animation_triggers")] public List<string> AnimationTriggers = new();
        [JsonProperty("difficulty_level")] public int DifficultyLevel = 1;
        [JsonProperty("prefab_reference")] public string PrefabReference;
    }

    [Serializable]
    public class InteractiveObjectListResponse
    {
        [JsonProperty("items")] public List<InteractiveObjectData> Items = new();
    }

    [Serializable]
    public class ExplainObjectRequest
    {
        [JsonProperty("object_id")] public string ObjectId;
        [JsonProperty("scene_id")] public string SceneId;
        [JsonProperty("session_id")] public string SessionId;
    }

    [Serializable]
    public class ExplainObjectResponse
    {
        [JsonProperty("explanation")] public string Explanation;
        [JsonProperty("animation_trigger")] public string AnimationTrigger;
        [JsonProperty("follow_up_questions")] public List<string> FollowUpQuestions = new();
    }
}
