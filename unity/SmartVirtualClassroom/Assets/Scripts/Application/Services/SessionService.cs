using System;
using SmartVirtualClassroom.Application.UseCases;
using SmartVirtualClassroom.Core.Interfaces;
using SmartVirtualClassroom.Domain.Models;
using SmartVirtualClassroom.Infrastructure.Config;
using UnityEngine;

namespace SmartVirtualClassroom.Application.Services
{
    /// <summary>Manages auth, user profile, and VR session lifecycle with the backend.</summary>
    public sealed class SessionService : ISessionService
    {
        private readonly IApiClient _api;
        private readonly AppConfig _config;
        private readonly EnterSceneUseCase _enterScene;

        public SessionContext ActiveSession { get; private set; }
        public UserProfile CurrentUser { get; private set; }
        public bool IsAuthenticated => CurrentUser != null;

        public SessionService(IApiClient api, AppConfig config, EnterSceneUseCase enterScene)
        {
            _api = api;
            _config = config;
            _enterScene = enterScene;
            _api.AuthToken = config.DevAuthToken;
            _api.SetBaseUrl(config.ApiBaseUrl);
        }

        public void Initialize(Action<bool> onComplete)
        {
            _api.Get<UserProfile>("/users/me", result =>
            {
                if (result.Success)
                {
                    CurrentUser = result.Data;
                    Debug.Log($"[SessionService] Authenticated as {CurrentUser.DisplayName}");
                    onComplete?.Invoke(true);
                }
                else
                {
                    Debug.LogError($"[SessionService] Auth failed: {result.Error}");
                    onComplete?.Invoke(false);
                }
            });
        }

        public void EnterScene(
            string courseCode,
            string sceneId,
            string unitySceneName,
            Action<SessionContext> onSuccess,
            Action<string> onError)
        {
            _enterScene.Execute(courseCode, sceneId, unitySceneName, session =>
            {
                ActiveSession = session;
                onSuccess?.Invoke(session);
            }, onError);
        }

        public void EndActiveSession(Action onComplete = null)
        {
            if (ActiveSession == null)
            {
                onComplete?.Invoke();
                return;
            }

            var sessionId = ActiveSession.SessionId;
            _api.Post<object, object>($"/sessions/{sessionId}/end", new { }, _ =>
            {
                ActiveSession = null;
                onComplete?.Invoke();
            });
        }
    }
}
