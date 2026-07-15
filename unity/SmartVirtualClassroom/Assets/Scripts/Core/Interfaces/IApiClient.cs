using System;
using System.Collections.Generic;

namespace SmartVirtualClassroom.Core.Interfaces
{
    public interface IApiClient
    {
        string AuthToken { get; set; }
        void SetBaseUrl(string baseUrl);

        void Get<T>(string path, Action<ApiResult<T>> onComplete);
        void Post<TRequest, TResponse>(string path, TRequest body, Action<ApiResult<TResponse>> onComplete);
        void Put<TRequest, TResponse>(string path, TRequest body, Action<ApiResult<TResponse>> onComplete);
        void Patch<TResponse>(string path, Action<ApiResult<TResponse>> onComplete);
        void PostForm<TResponse>(string path, System.Collections.Generic.Dictionary<string, string> formFields, Action<ApiResult<TResponse>> onComplete);
    }

    public interface ISceneLoader
    {
        bool IsLoading { get; }
        string CurrentScene { get; }
        void LoadScene(string sceneName, bool additive, Action<bool> onComplete = null);
        void UnloadScene(string sceneName, Action<bool> onComplete = null);
    }

    public interface ISessionService
    {
        Domain.Models.SessionContext ActiveSession { get; }
        Domain.Models.UserProfile CurrentUser { get; }
        bool IsAuthenticated { get; }

        void Initialize(Action<bool> onComplete);
        void EnterScene(string courseCode, string sceneId, string unitySceneName, Action<Domain.Models.SessionContext> onSuccess, Action<string> onError);
        void EndActiveSession(Action onComplete = null);
    }

    public interface IEventBus
    {
        void Publish<T>(T eventData) where T : struct;
        void Subscribe<T>(Action<T> handler) where T : struct;
        void Unsubscribe<T>(Action<T> handler) where T : struct;
    }

    /// <summary>Standard API result wrapper.</summary>
    public readonly struct ApiResult<T>
    {
        public bool Success { get; }
        public T Data { get; }
        public string Error { get; }

        public ApiResult(bool success, T data, string error)
        {
            Success = success;
            Data = data;
            Error = error;
        }

        public static ApiResult<T> Ok(T data) => new(true, data, null);
        public static ApiResult<T> Fail(string error) => new(false, default, error);
    }
}
