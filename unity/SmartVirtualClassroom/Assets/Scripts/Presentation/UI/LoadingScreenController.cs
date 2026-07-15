using SmartVirtualClassroom.Core.Bootstrap;
using SmartVirtualClassroom.Core.Interfaces;
using SmartVirtualClassroom.Domain.Events;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace SmartVirtualClassroom.Presentation.UI
{
    /// <summary>Loading overlay driven by the event bus.</summary>
    public sealed class LoadingScreenController : MonoBehaviour
    {
        [SerializeField] private GameObject root;
        [SerializeField] private TMP_Text statusText;
        [SerializeField] private Slider progressBar;

        private void Awake()
        {
            if (ServiceLocator.TryGet<IEventBus>(out var bus))
            {
                bus.Subscribe<LoadingStatusChanged>(OnLoadingChanged);
            }
        }

        public void Show(string message, float progress = -1f)
        {
            if (root != null) root.SetActive(true);
            if (statusText != null) statusText.text = message;
            if (progressBar != null)
            {
                progressBar.gameObject.SetActive(progress >= 0f);
                if (progress >= 0f) progressBar.value = progress;
            }
        }

        public void Hide()
        {
            if (root != null) root.SetActive(false);
        }

        private void OnLoadingChanged(LoadingStatusChanged evt)
        {
            Show(evt.Message, evt.Progress);
        }
    }
}
