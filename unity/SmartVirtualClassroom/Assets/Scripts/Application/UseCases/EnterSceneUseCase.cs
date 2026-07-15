using System;
using SmartVirtualClassroom.Core.Interfaces;
using SmartVirtualClassroom.Domain.Models;
using UnityEngine;

namespace SmartVirtualClassroom.Application.UseCases
{
    /// <summary>Creates a backend VR session before entering a scene.</summary>
    public sealed class EnterSceneUseCase
    {
        private readonly IApiClient _api;

        public EnterSceneUseCase(IApiClient api)
        {
            _api = api;
        }

        public void Execute(
            string courseCode,
            string sceneId,
            string unitySceneName,
            Action<SessionContext> onSuccess,
            Action<string> onError)
        {
            var request = new CreateSessionRequest
            {
                CourseCode = courseCode,
                SceneId = sceneId,
                Platform = DetectPlatform(),
                UnityVersion = Application.unityVersion
            };

            _api.Post<CreateSessionRequest, SessionResponse>("/sessions", request, result =>
            {
                if (!result.Success)
                {
                    onError?.Invoke(result.Error);
                    return;
                }

                var response = result.Data;
                onSuccess?.Invoke(new SessionContext
                {
                    SessionId = response.SessionId,
                    SessionToken = response.SessionToken,
                    CourseCode = courseCode,
                    SceneId = sceneId,
                    UnitySceneName = response.UnitySceneName ?? unitySceneName,
                    ExpiresAt = response.ExpiresAt
                });
            });
        }

        private static string DetectPlatform()
        {
#if UNITY_ANDROID
            return "quest";
#elif UNITY_STANDALONE
            return "pcvr";
#else
            return "desktop";
#endif
        }
    }
}
