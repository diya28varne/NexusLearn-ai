using System;
using System.Collections.Generic;
using Newtonsoft.Json;

namespace SmartVirtualClassroom.Domain.Models
{
    [Serializable]
    public class TutorContext
    {
        [JsonProperty("course_code")] public string CourseCode = "CS301";
        [JsonProperty("scene_id")] public string SceneId;
        [JsonProperty("lesson_id")] public string LessonId;
        [JsonProperty("object_id")] public string ObjectId;
    }

    [Serializable]
    public class ChatRequest
    {
        [JsonProperty("message")] public string Message;
        [JsonProperty("session_id")] public string SessionId;
        [JsonProperty("context")] public TutorContext Context = new();
    }

    [Serializable]
    public class ChatResponse
    {
        [JsonProperty("reply")] public string Reply;
        [JsonProperty("suggested_actions")] public List<string> SuggestedActions = new();
        [JsonProperty("personalization_notes")] public List<string> PersonalizationNotes = new();
        [JsonProperty("latency_ms")] public int LatencyMs;
    }

    [Serializable]
    public class SpeechResponse
    {
        [JsonProperty("transcript")] public string Transcript;
        [JsonProperty("reply")] public string Reply;
        [JsonProperty("suggested_actions")] public List<string> SuggestedActions = new();
        [JsonProperty("latency_ms")] public int LatencyMs;
    }

    [Serializable]
    public class GenerateQuizRequest
    {
        [JsonProperty("course_code")] public string CourseCode;
        [JsonProperty("lesson_id")] public string LessonId;
        [JsonProperty("question_count")] public int QuestionCount = 5;
        [JsonProperty("difficulty")] public string Difficulty = "medium";
    }

    [Serializable]
    public class QuizQuestion
    {
        [JsonProperty("question_id")] public string QuestionId;
        [JsonProperty("prompt")] public string Prompt;
        [JsonProperty("options")] public List<string> Options = new();
        [JsonProperty("topic_tag")] public string TopicTag;
    }

    [Serializable]
    public class GenerateQuizResponse
    {
        [JsonProperty("quiz_id")] public string QuizId;
        [JsonProperty("questions")] public List<QuizQuestion> Questions = new();
    }

    [Serializable]
    public class QuizAnswerSubmission
    {
        [JsonProperty("question_id")] public string QuestionId;
        [JsonProperty("selected")] public string Selected;
    }

    [Serializable]
    public class SubmitQuizRequest
    {
        [JsonProperty("answers")] public List<QuizAnswerSubmission> Answers = new();
    }

    [Serializable]
    public class RevisionRecommendation
    {
        [JsonProperty("topic")] public string Topic;
        [JsonProperty("priority")] public string Priority;
    }

    [Serializable]
    public class SubmitQuizResponse
    {
        [JsonProperty("score")] public int Score;
        [JsonProperty("weak_topics")] public List<string> WeakTopics = new();
        [JsonProperty("revision_recommendations")] public List<RevisionRecommendation> RevisionRecommendations = new();
    }
}
