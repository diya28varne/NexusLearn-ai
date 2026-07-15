using System.Collections.Generic;
using SmartVirtualClassroom.Application.UseCases;
using SmartVirtualClassroom.Core.Bootstrap;
using SmartVirtualClassroom.Core.Constants;
using SmartVirtualClassroom.Core.Interfaces;
using SmartVirtualClassroom.Domain.Events;
using SmartVirtualClassroom.Domain.Models;
using SmartVirtualClassroom.Infrastructure.Config;
using SmartVirtualClassroom.Infrastructure.Services;
using SmartVirtualClassroom.Presentation.Avatars;
using UnityEngine;

namespace SmartVirtualClassroom.Presentation.Classroom
{
    /// <summary>
    /// Orchestrates Lecture Hall systems: whiteboard sync, media display, and avatars.
    /// Attach to the LectureHall scene root.
    /// </summary>
    public sealed class SmartClassroomController : MonoBehaviour
    {
        [SerializeField] private WhiteboardController whiteboard;
        [SerializeField] private MediaDisplayController mediaDisplay;
        [SerializeField] private LocalAvatarManager avatarManager;
        [SerializeField] private string lessonId = "week_1_intro";
        [SerializeField] private float whiteboardSaveDelay = 2f;

        private WhiteboardSyncService _whiteboardSync;
        private GetMediaListUseCase _getMediaList;
        private ISessionService _sessionService;
        private float _saveTimer;
        private bool _dirty;

        private void Start()
        {
            _sessionService = ServiceLocator.Get<ISessionService>();
            var api = ServiceLocator.Get<IApiClient>();
            _getMediaList = new GetMediaListUseCase(api);
            _whiteboardSync = new WhiteboardSyncService(api, this, syncIntervalSeconds: 5f);

            LoadMedia();
            LoadWhiteboard();
            EnsureAvatar();
        }

        private void OnDestroy()
        {
            _whiteboardSync?.StopPolling();
        }

        private void Update()
        {
            if (!_dirty) return;

            _saveTimer += Time.deltaTime;
            if (_saveTimer >= whiteboardSaveDelay)
            {
                SaveWhiteboard();
                _saveTimer = 0f;
                _dirty = false;
            }
        }

        public void MarkWhiteboardDirty()
        {
            _dirty = true;
        }

        private void LoadMedia()
        {
            var course = _sessionService.ActiveSession?.CourseCode ?? CourseCodes.Default;
            _getMediaList.Execute(course, lessonId, response =>
            {
                mediaDisplay?.LoadMediaList(response);
                if (ServiceLocator.TryGet<IEventBus>(out var bus))
                {
                    var slides = 0;
                    var videos = 0;
                    foreach (var item in response.Items)
                    {
                        if (item.Type == "video") videos++;
                        else slides++;
                    }

                    bus.Publish(new MediaLoaded { SlideCount = slides, VideoCount = videos });
                }
            }, error => Debug.LogWarning($"[SmartClassroom] Media load failed: {error}"));
        }

        private void LoadWhiteboard()
        {
            var session = _sessionService.ActiveSession;
            if (session == null || whiteboard == null) return;

            _whiteboardSync.LoadState(session.SessionId, state =>
            {
                whiteboard.LoadState(state);
                _whiteboardSync.StartPolling(session.SessionId, remoteState =>
                {
                    whiteboard.LoadState(remoteState);
                });
            }, error => Debug.LogWarning($"[SmartClassroom] Whiteboard load: {error}"));
        }

        private void SaveWhiteboard()
        {
            var session = _sessionService.ActiveSession;
            if (session == null || whiteboard == null) return;

            var strokes = new List<WhiteboardStroke>(whiteboard.Strokes);
            _whiteboardSync.SaveState(session.SessionId, strokes);
        }

        private void EnsureAvatar()
        {
            if (avatarManager == null || _sessionService.CurrentUser == null) return;
            avatarManager.SpawnAvatar(_sessionService.CurrentUser);
        }
    }
}
