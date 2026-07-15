using System.Collections;
using SmartVirtualClassroom.Core.Bootstrap;
using SmartVirtualClassroom.Core.Constants;
using SmartVirtualClassroom.Core.Interfaces;
using SmartVirtualClassroom.Domain.Events;
using SmartVirtualClassroom.Domain.Models;
using TMPro;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit;
using UnityEngine.XR.Interaction.Toolkit.Interactables;

namespace SmartVirtualClassroom.Presentation.Interactive
{
    /// <summary>
    /// Clickable 3D educational prop. Highlights on hover, requests AI explanation on select,
    /// and plays simple procedural animations based on API animation triggers.
    /// </summary>
    [RequireComponent(typeof(Collider))]
    public class EducationalObject : XRSimpleInteractable
    {
        [SerializeField] private string objectId;
        [SerializeField] private string sceneId = SceneIds.TechLab;
        [SerializeField] private string displayName = "Object";
        [SerializeField] private TMP_Text label;
        [SerializeField] private Renderer highlightRenderer;
        [SerializeField] private Color highlightColor = new(0.3f, 0.85f, 1f, 1f);
        [SerializeField] private ObjectExplainPanel explainPanel;

        private IAITutorService _tutor;
        private IEventBus _eventBus;
        private Color _baseColor;
        private bool _busy;
        private Vector3 _restScale;
        private InteractiveObjectData _metadata;

        public string ObjectId => objectId;
        public string SceneId => sceneId;

        protected override void Awake()
        {
            base.Awake();
            _restScale = transform.localScale;
            if (highlightRenderer != null)
            {
                _baseColor = highlightRenderer.material.color;
            }

            if (label != null)
            {
                label.text = displayName;
            }
        }

        protected override void OnEnable()
        {
            base.OnEnable();
            hoverEntered.AddListener(OnHoverEntered);
            hoverExited.AddListener(OnHoverExited);
            selectEntered.AddListener(OnSelectEntered);
        }

        protected override void OnDisable()
        {
            hoverEntered.RemoveListener(OnHoverEntered);
            hoverExited.RemoveListener(OnHoverExited);
            selectEntered.RemoveListener(OnSelectEntered);
            base.OnDisable();
        }

        private void Start()
        {
            ServiceLocator.TryGet(out _tutor);
            ServiceLocator.TryGet(out _eventBus);
        }

        public void Configure(InteractiveObjectData data)
        {
            _metadata = data;
            objectId = data.ObjectId;
            sceneId = data.SceneId;
            displayName = data.DisplayName;
            if (label != null) label.text = data.DisplayName;
        }

        public void BindExplainPanel(ObjectExplainPanel panel)
        {
            explainPanel = panel;
        }

        private void OnHoverEntered(HoverEnterEventArgs args)
        {
            if (highlightRenderer != null)
            {
                highlightRenderer.material.color = highlightColor;
            }
        }

        private void OnHoverExited(HoverExitEventArgs args)
        {
            if (highlightRenderer != null)
            {
                highlightRenderer.material.color = _baseColor;
            }
        }

        private void OnSelectEntered(SelectEnterEventArgs args)
        {
            RequestExplanation();
        }

        private void OnMouseDown()
        {
            RequestExplanation();
        }

        public void RequestExplanation()
        {
            if (_busy || string.IsNullOrEmpty(objectId)) return;
            if (_tutor == null && !ServiceLocator.TryGet(out _tutor)) return;

            _busy = true;
            explainPanel?.ShowLoading(displayName);

            _tutor.ExplainObject(objectId, sceneId, response =>
            {
                _busy = false;
                explainPanel?.ShowExplanation(displayName, response);
                PlayAnimation(response.AnimationTrigger);
                _eventBus?.Publish(new ObjectExplained
                {
                    ObjectId = objectId,
                    Explanation = response.Explanation
                });
            }, error =>
            {
                _busy = false;
                explainPanel?.ShowError(displayName, error);
                Debug.LogWarning($"[EducationalObject] Explain failed: {error}");
            });
        }

        public void PlayAnimation(string trigger)
        {
            if (string.IsNullOrEmpty(trigger))
            {
                trigger = _metadata?.AnimationTriggers != null && _metadata.AnimationTriggers.Count > 0
                    ? _metadata.AnimationTriggers[0]
                    : "highlight";
            }

            StopAllCoroutines();
            StartCoroutine(trigger switch
            {
                "simulate" => PulseScale(1.15f, 0.35f),
                "pulse_trace" => PulseColor(new Color(0.2f, 1f, 0.4f), 0.5f),
                "highlight_pins" => Wiggle(0.08f, 0.4f),
                "zoom_in" => PulseScale(1.08f, 0.25f),
                "pour" => Tilt(new Vector3(25f, 0f, 0f), 0.6f),
                "open_cover" => Tilt(new Vector3(-35f, 0f, 0f), 0.5f),
                _ => PulseScale(1.05f, 0.2f)
            });
        }

        private IEnumerator PulseScale(float factor, float duration)
        {
            var target = _restScale * factor;
            var elapsed = 0f;
            while (elapsed < duration)
            {
                elapsed += Time.deltaTime;
                var t = Mathf.PingPong(elapsed * 4f, 1f);
                transform.localScale = Vector3.Lerp(_restScale, target, t);
                yield return null;
            }

            transform.localScale = _restScale;
        }

        private IEnumerator Wiggle(float amplitude, float duration)
        {
            var start = transform.localPosition;
            var elapsed = 0f;
            while (elapsed < duration)
            {
                elapsed += Time.deltaTime;
                var offset = Mathf.Sin(elapsed * 30f) * amplitude;
                transform.localPosition = start + new Vector3(offset, 0f, 0f);
                yield return null;
            }

            transform.localPosition = start;
        }

        private IEnumerator Tilt(Vector3 euler, float duration)
        {
            var start = transform.localRotation;
            var end = Quaternion.Euler(euler);
            var elapsed = 0f;
            while (elapsed < duration)
            {
                elapsed += Time.deltaTime;
                var t = Mathf.PingPong(elapsed * 2f, 1f);
                transform.localRotation = Quaternion.Slerp(start, end, t);
                yield return null;
            }

            transform.localRotation = start;
        }

        private IEnumerator PulseColor(Color flash, float duration)
        {
            if (highlightRenderer == null) yield break;
            var elapsed = 0f;
            while (elapsed < duration)
            {
                elapsed += Time.deltaTime;
                highlightRenderer.material.color = Color.Lerp(_baseColor, flash, Mathf.PingPong(elapsed * 4f, 1f));
                yield return null;
            }

            highlightRenderer.material.color = _baseColor;
        }
    }
}
