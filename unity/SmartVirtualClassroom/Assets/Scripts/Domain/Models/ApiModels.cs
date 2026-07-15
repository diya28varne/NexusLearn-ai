using System;
using System.Collections.Generic;
using Newtonsoft.Json;

namespace SmartVirtualClassroom.Domain.Models
{
    [Serializable]
    public class ApiEnvelope<T>
    {
        [JsonProperty("success")] public bool Success;
        [JsonProperty("data")] public T Data;
        [JsonProperty("error")] public string Error;
    }

    [Serializable]
    public class UserProfile
    {
        [JsonProperty("id")] public string Id;
        [JsonProperty("display_name")] public string DisplayName;
        [JsonProperty("email")] public string Email;
        [JsonProperty("role")] public string Role;
        [JsonProperty("avatar_config")] public AvatarConfigModel AvatarConfig = new();
        [JsonProperty("enrolled_courses")] public List<string> EnrolledCourses = new();
    }

    [Serializable]
    public class CourseSummary
    {
        [JsonProperty("code")] public string Code;
        [JsonProperty("title")] public string Title;
        [JsonProperty("description")] public string Description;
        [JsonProperty("scene_count")] public int SceneCount;
    }

    [Serializable]
    public class SceneDetail
    {
        [JsonProperty("scene_id")] public string SceneId;
        [JsonProperty("display_name")] public string DisplayName;
        [JsonProperty("unity_scene_name")] public string UnitySceneName;
        [JsonProperty("booking_status")] public string BookingStatus;
        [JsonProperty("current_occupancy")] public int CurrentOccupancy;
        [JsonProperty("max_capacity")] public int MaxCapacity;
    }

    [Serializable]
    public class CreateSessionRequest
    {
        [JsonProperty("course_code")] public string CourseCode;
        [JsonProperty("scene_id")] public string SceneId;
        [JsonProperty("platform")] public string Platform;
        [JsonProperty("unity_version")] public string UnityVersion;
    }

    [Serializable]
    public class SessionResponse
    {
        [JsonProperty("session_id")] public string SessionId;
        [JsonProperty("session_token")] public string SessionToken;
        [JsonProperty("unity_scene_name")] public string UnitySceneName;
        [JsonProperty("expires_at")] public string ExpiresAt;
    }

    /// <summary>Runtime session state held by the client.</summary>
    public class SessionContext
    {
        public string SessionId { get; set; }
        public string SessionToken { get; set; }
        public string CourseCode { get; set; }
        public string SceneId { get; set; }
        public string UnitySceneName { get; set; }
        public string ExpiresAt { get; set; }
    }
}
