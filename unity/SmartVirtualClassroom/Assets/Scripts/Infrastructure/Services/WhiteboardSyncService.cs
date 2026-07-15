using System;
using System.Collections;
using System.Collections.Generic;
using SmartVirtualClassroom.Core.Interfaces;
using SmartVirtualClassroom.Domain.Models;
using UnityEngine;

namespace SmartVirtualClassroom.Infrastructure.Services
{
    /// <summary>Syncs whiteboard strokes with the FastAPI backend.</summary>
    public sealed class WhiteboardSyncService
    {
        private readonly IApiClient _api;
        private readonly MonoBehaviour _runner;
        private readonly float _syncIntervalSeconds;
        private Coroutine _pollRoutine;

        public WhiteboardState LastState { get; private set; }

        public WhiteboardSyncService(IApiClient api, MonoBehaviour runner, float syncIntervalSeconds = 5f)
        {
            _api = api;
            _runner = runner;
            _syncIntervalSeconds = syncIntervalSeconds;
        }

        public void LoadState(string sessionId, Action<WhiteboardState> onLoaded, Action<string> onError = null)
        {
            _api.Get<WhiteboardState>($"/whiteboard/{sessionId}/state", result =>
            {
                if (result.Success)
                {
                    LastState = result.Data;
                    onLoaded?.Invoke(result.Data);
                }
                else
                {
                    onError?.Invoke(result.Error);
                }
            });
        }

        public void SaveState(string sessionId, List<WhiteboardStroke> strokes, Action onSaved = null)
        {
            var payload = new WhiteboardUpdateRequest { Strokes = strokes };
            _api.Put<WhiteboardUpdateRequest, WhiteboardState>(
                $"/whiteboard/{sessionId}/state",
                payload,
                result =>
                {
                    if (result.Success)
                    {
                        LastState = result.Data;
                        onSaved?.Invoke();
                    }
                });
        }

        public void StartPolling(string sessionId, Action<WhiteboardState> onRemoteUpdate)
        {
            StopPolling();
            _pollRoutine = _runner.StartCoroutine(PollLoop(sessionId, onRemoteUpdate));
        }

        public void StopPolling()
        {
            if (_pollRoutine != null)
            {
                _runner.StopCoroutine(_pollRoutine);
                _pollRoutine = null;
            }
        }

        private IEnumerator PollLoop(string sessionId, Action<WhiteboardState> onRemoteUpdate)
        {
            var wait = new WaitForSeconds(_syncIntervalSeconds);
            while (true)
            {
                yield return wait;
                LoadState(sessionId, state =>
                {
                    if (state.UpdatedAt != LastState?.UpdatedAt)
                    {
                        LastState = state;
                        onRemoteUpdate?.Invoke(state);
                    }
                });
            }
        }
    }
}
