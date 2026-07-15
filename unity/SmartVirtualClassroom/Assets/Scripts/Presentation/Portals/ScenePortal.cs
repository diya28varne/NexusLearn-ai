using System;
using SmartVirtualClassroom.Application.UseCases;
using SmartVirtualClassroom.Core.Bootstrap;
using SmartVirtualClassroom.Core.Constants;
using SmartVirtualClassroom.Core.Interfaces;
using SmartVirtualClassroom.Domain.Events;
using TMPro;
using UnityEngine;

namespace SmartVirtualClassroom.Presentation.Portals
{
    /// <summary>
    /// Portal zone that validates scene availability via API, creates a session,
    /// and loads the target Unity scene additively.
    /// </summary>
    [RequireComponent(typeof(Collider))]
    public sealed class ScenePortal : MonoBehaviour
    {
        [Header("Portal Configuration")]
        [SerializeField] private string courseCode = CourseCodes.Default;
        [SerializeField] private string sceneId = SceneIds.LectureHall;
        [SerializeField] private string targetUnityScene = SceneNames.LectureHall;
        [SerializeField] private string displayName = "Lecture Hall";

        [Header("UI")]
        [SerializeField] private TMP_Text labelText;
        [SerializeField] private GameObject highlightEffect;

        [Header("Behavior")]
        [SerializeField] private bool requireSessionToken = true;
        [SerializeField] private bool unloadHubOnEnter = false;

        private bool _isLoading;
        private ISessionService _sessionService;
        private ISceneLoader _sceneLoader;
        private IEventBus _eventBus;
        private GetSceneDetailUseCase _getSceneDetail;

        private void Awake()
        {
            var col = GetComponent<Collider>();
            col.isTrigger = true;

            if (labelText != null)
            {
                labelText.text = displayName;
            }
        }

        private void Start()
        {
            _sessionService = ServiceLocator.Get<ISessionService>();
            _sceneLoader = ServiceLocator.Get<ISceneLoader>();
            _eventBus = ServiceLocator.Get<IEventBus>();
            _getSceneDetail = ServiceLocator.Get<GetSceneDetailUseCase>();

            RefreshPortalStatus();
        }

        /// <summary>Configure portal at runtime (greybox builder).</summary>
        public void Configure(string course, string scene, string unityScene, string label)
        {
            courseCode = course;
            sceneId = scene;
            targetUnityScene = unityScene;
            displayName = label;
            if (labelText != null) labelText.text = label;
        }

        public bool MatchesSceneId(string id) =>
            !string.IsNullOrEmpty(id) && string.Equals(sceneId, id, StringComparison.OrdinalIgnoreCase);

        public void SetRecommended(bool recommended)
        {
            if (highlightEffect != null)
            {
                highlightEffect.SetActive(recommended);
            }

            if (labelText != null && recommended)
            {
                labelText.text = $"{displayName}\n★ Recommended next";
            }
        }

        private void OnTriggerEnter(Collider other)
        {
            if (_isLoading || !other.CompareTag(Tags.Player)) return;
            EnterPortal();
        }

        public void EnterPortal()
        {
            if (_isLoading) return;
            _isLoading = true;

            if (highlightEffect != null) highlightEffect.SetActive(true);

            _getSceneDetail.Execute(courseCode, sceneId, sceneDetail =>
            {
                if (sceneDetail.BookingStatus == "full")
                {
                    Debug.LogWarning($"[ScenePortal] {displayName} is full.");
                    _isLoading = false;
                    return;
                }

                _sessionService.EnterScene(courseCode, sceneId, targetUnityScene, session =>
                {
                    _eventBus.Publish(new PortalEntered
                    {
                        TargetScene = targetUnityScene,
                        SceneId = sceneId,
                        CourseCode = courseCode
                    });

                    _eventBus.Publish(new SessionStarted
                    {
                        SceneId = sceneId,
                        UnitySceneName = session.UnitySceneName
                    });

                    var sceneToLoad = session.UnitySceneName ?? targetUnityScene;
                    _sceneLoader.LoadScene(sceneToLoad, additive: true, success =>
                    {
                        _isLoading = false;
                        if (highlightEffect != null) highlightEffect.SetActive(false);

                        if (success && unloadHubOnEnter)
                        {
                            _sceneLoader.UnloadScene(SceneNames.MainTower);
                        }
                    });
                }, error =>
                {
                    Debug.LogError($"[ScenePortal] Session failed: {error}");
                    _isLoading = false;
                    if (highlightEffect != null) highlightEffect.SetActive(false);
                });
            }, error =>
            {
                Debug.LogError($"[ScenePortal] Scene check failed: {error}");
                _isLoading = false;
            });
        }

        private void RefreshPortalStatus()
        {
            _getSceneDetail.Execute(courseCode, sceneId, detail =>
            {
                if (labelText != null)
                {
                    labelText.text = $"{displayName}\n{detail.BookingStatus} ({detail.CurrentOccupancy}/{detail.MaxCapacity})";
                }
            }, _ => { });
        }

        private void OnDrawGizmos()
        {
            Gizmos.color = new Color(0.2f, 0.8f, 1f, 0.35f);
            Gizmos.matrix = transform.localToWorldMatrix;
            Gizmos.DrawCube(Vector3.zero, Vector3.one);
        }
    }
}
