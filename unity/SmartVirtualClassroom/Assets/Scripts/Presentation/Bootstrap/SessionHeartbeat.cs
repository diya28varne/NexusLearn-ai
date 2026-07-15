using System.Collections;
using SmartVirtualClassroom.Core.Bootstrap;
using SmartVirtualClassroom.Core.Interfaces;
using SmartVirtualClassroom.Infrastructure.Config;
using UnityEngine;

namespace SmartVirtualClassroom.Presentation.Bootstrap
{
    /// <summary>Sends periodic heartbeats for the active VR session.</summary>
    public sealed class SessionHeartbeat : MonoBehaviour
    {
        private AppConfig _config;
        private ISessionService _sessionService;
        private IApiClient _apiClient;
        private Coroutine _routine;

        public void Initialize(AppConfig config)
        {
            _config = config;
            _sessionService = ServiceLocator.Get<ISessionService>();
            _apiClient = ServiceLocator.Get<IApiClient>();
            _routine = StartCoroutine(HeartbeatLoop());
        }

        private void OnDestroy()
        {
            if (_routine != null)
            {
                StopCoroutine(_routine);
            }
        }

        private IEnumerator HeartbeatLoop()
        {
            var wait = new WaitForSeconds(_config.HeartbeatIntervalSeconds);
            while (true)
            {
                yield return wait;
                var session = _sessionService.ActiveSession;
                if (session == null) continue;

                _apiClient.Patch<object>($"/sessions/{session.SessionId}/heartbeat", _ => { });
            }
        }
    }
}
