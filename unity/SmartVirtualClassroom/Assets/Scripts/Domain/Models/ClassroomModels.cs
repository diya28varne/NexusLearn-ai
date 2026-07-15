using System;
using System.Collections.Generic;
using Newtonsoft.Json;

namespace SmartVirtualClassroom.Domain.Models
{
    [Serializable]
    public class AvatarConfigModel
    {
        [JsonProperty("skin_tone")] public string SkinTone = "medium";
        [JsonProperty("outfit_id")] public string OutfitId = "default_01";
        [JsonProperty("accessory_ids")] public List<string> AccessoryIds = new();
    }

    [Serializable]
    public class MediaAsset
    {
        [JsonProperty("id")] public string Id;
        [JsonProperty("course_code")] public string CourseCode;
        [JsonProperty("lesson_id")] public string LessonId;
        [JsonProperty("type")] public string Type;
        [JsonProperty("title")] public string Title;
        [JsonProperty("storage_url")] public string StorageUrl;
        [JsonProperty("thumbnail_url")] public string ThumbnailUrl;
        [JsonProperty("page_count")] public int? PageCount;
        [JsonProperty("duration_seconds")] public int? DurationSeconds;
    }

    [Serializable]
    public class MediaListResponse
    {
        [JsonProperty("items")] public List<MediaAsset> Items = new();
    }

    [Serializable]
    public class WhiteboardPoint
    {
        [JsonProperty("x")] public float X;
        [JsonProperty("y")] public float Y;

        public WhiteboardPoint() { }

        public WhiteboardPoint(float x, float y)
        {
            X = x;
            Y = y;
        }
    }

    [Serializable]
    public class WhiteboardStroke
    {
        [JsonProperty("stroke_id")] public string StrokeId;
        [JsonProperty("color")] public string Color = "#FFFFFF";
        [JsonProperty("width")] public float Width = 0.02f;
        [JsonProperty("points")] public List<WhiteboardPoint> Points = new();
    }

    [Serializable]
    public class WhiteboardState
    {
        [JsonProperty("session_id")] public string SessionId;
        [JsonProperty("strokes")] public List<WhiteboardStroke> Strokes = new();
        [JsonProperty("updated_at")] public string UpdatedAt;
    }

    [Serializable]
    public class WhiteboardUpdateRequest
    {
        [JsonProperty("strokes")] public List<WhiteboardStroke> Strokes = new();
    }
}
