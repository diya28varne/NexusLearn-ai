using System;
using SmartVirtualClassroom.Core.Interfaces;
using SmartVirtualClassroom.Domain.Models;
using SmartVirtualClassroom.Infrastructure.Config;

namespace SmartVirtualClassroom.Application.Services
{
    public sealed class AITutorService : IAITutorService
    {
        private readonly IApiClient _api;
        private readonly ISessionService _sessions;
        private readonly AppConfig _config;

        public AITutorService(IApiClient api, ISessionService sessions, AppConfig config)
        {
            _api = api;
            _sessions = sessions;
            _config = config;
        }

        public void Chat(string message, TutorContext context, Action<ChatResponse> onSuccess, Action<string> onError)
        {
            var request = new ChatRequest
            {
                Message = message,
                SessionId = _sessions.ActiveSession?.SessionId,
                Context = BuildContext(context)
            };

            _api.Post<ChatRequest, ChatResponse>("/ai/chat", request, result =>
            {
                if (result.Success) onSuccess?.Invoke(result.Data);
                else onError?.Invoke(result.Error);
            });
        }

        public void SendVoice(string transcript, TutorContext context, Action<SpeechResponse> onSuccess, Action<string> onError)
        {
            var form = new System.Collections.Generic.Dictionary<string, string>
            {
                { "transcript", transcript },
                { "session_id", _sessions.ActiveSession?.SessionId ?? "" },
                { "context_json", Newtonsoft.Json.JsonConvert.SerializeObject(BuildContext(context)) }
            };

            _api.PostForm<SpeechResponse>("/ai/speech", form, result =>
            {
                if (result.Success) onSuccess?.Invoke(result.Data);
                else onError?.Invoke(result.Error);
            });
        }

        public void GenerateQuiz(
            string courseCode,
            string lessonId,
            int count,
            Action<GenerateQuizResponse> onSuccess,
            Action<string> onError)
        {
            var request = new GenerateQuizRequest
            {
                CourseCode = courseCode,
                LessonId = lessonId,
                QuestionCount = count,
                Difficulty = "medium"
            };

            _api.Post<GenerateQuizRequest, GenerateQuizResponse>("/ai/generate-quiz", request, result =>
            {
                if (result.Success) onSuccess?.Invoke(result.Data);
                else onError?.Invoke(result.Error);
            });
        }

        public void SubmitQuiz(
            string quizId,
            SubmitQuizRequest request,
            Action<SubmitQuizResponse> onSuccess,
            Action<string> onError)
        {
            _api.Post<SubmitQuizRequest, SubmitQuizResponse>($"/quizzes/{quizId}/submit", request, result =>
            {
                if (result.Success) onSuccess?.Invoke(result.Data);
                else onError?.Invoke(result.Error);
            });
        }

        public void ExplainObject(
            string objectId,
            string sceneId,
            Action<ExplainObjectResponse> onSuccess,
            Action<string> onError)
        {
            var request = new ExplainObjectRequest
            {
                ObjectId = objectId,
                SceneId = sceneId,
                SessionId = _sessions.ActiveSession?.SessionId
            };

            _api.Post<ExplainObjectRequest, ExplainObjectResponse>("/ai/explain-object", request, result =>
            {
                if (result.Success) onSuccess?.Invoke(result.Data);
                else onError?.Invoke(result.Error);
            });
        }

        private TutorContext BuildContext(TutorContext context)
        {
            if (context == null) context = new TutorContext();
            if (string.IsNullOrEmpty(context.CourseCode))
            {
                context.CourseCode = _sessions.ActiveSession?.CourseCode ?? _config.DefaultCourseCode;
            }
            if (string.IsNullOrEmpty(context.SceneId))
            {
                context.SceneId = _sessions.ActiveSession?.SceneId ?? "lecture_hall";
            }
            if (string.IsNullOrEmpty(context.LessonId))
            {
                context.LessonId = _config.DefaultLessonId;
            }
            return context;
        }
    }
}
