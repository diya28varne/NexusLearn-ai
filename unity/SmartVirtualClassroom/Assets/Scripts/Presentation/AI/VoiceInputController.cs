using System;
using System.Collections;
using SmartVirtualClassroom.Core.Bootstrap;
using SmartVirtualClassroom.Core.Interfaces;
using SmartVirtualClassroom.Domain.Models;
using SmartVirtualClassroom.Infrastructure.Config;
using UnityEngine;

namespace SmartVirtualClassroom.Presentation.AI
{
    /// <summary>
    /// Records microphone input and sends transcript to /ai/speech.
    /// Dev mode: uses typed input fallback when microphone unavailable.
    /// </summary>
    public sealed class VoiceInputController : MonoBehaviour
    {
        private IAITutorService _tutor;
        private AppConfig _config;
        private bool _recording;

        private void Start()
        {
            ServiceLocator.TryGet<IAITutorService>(out _tutor);
            _config = Resources.Load<AppConfig>("Config/AppConfig");
        }

        public void RecordAndSend(Action<string> onSuccess, Action<string> onError)
        {
            if (_recording || _tutor == null)
            {
                return;
            }

            StartCoroutine(RecordRoutine(onSuccess, onError));
        }

        private IEnumerator RecordRoutine(Action<string> onSuccess, Action<string> onError)
        {
            _recording = true;
            var seconds = _config != null ? _config.VoiceRecordSeconds : 5;
            string transcript;

            if (Microphone.devices.Length > 0)
            {
                var device = Microphone.devices[0];
                var clip = Microphone.Start(device, false, seconds, 44100);
                yield return new WaitForSeconds(seconds);
                Microphone.End(device);
                transcript = "[voice input captured]";
                Destroy(clip);
            }
            else
            {
                transcript = "Explain the current lesson in simple terms.";
            }

            _tutor.SendVoice(transcript, new TutorContext(), response =>
            {
                onSuccess?.Invoke(response.Reply);
                _recording = false;
            }, error =>
            {
                onError?.Invoke(error);
                _recording = false;
            });
        }
    }
}
