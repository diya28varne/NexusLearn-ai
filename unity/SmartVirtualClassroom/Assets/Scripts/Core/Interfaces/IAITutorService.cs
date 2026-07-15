using System;
using SmartVirtualClassroom.Domain.Models;

namespace SmartVirtualClassroom.Core.Interfaces
{
    public interface IAITutorService
    {
        void Chat(string message, TutorContext context, Action<ChatResponse> onSuccess, Action<string> onError);
        void SendVoice(string transcript, TutorContext context, Action<SpeechResponse> onSuccess, Action<string> onError);
        void GenerateQuiz(string courseCode, string lessonId, int count, Action<GenerateQuizResponse> onSuccess, Action<string> onError);
        void SubmitQuiz(string quizId, SubmitQuizRequest request, Action<SubmitQuizResponse> onSuccess, Action<string> onError);
        void ExplainObject(string objectId, string sceneId, Action<ExplainObjectResponse> onSuccess, Action<string> onError);
    }
}
