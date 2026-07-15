using System;
using System.Collections;
using System.Collections.Generic;
using SmartVirtualClassroom.Domain.Models;
using UnityEngine;
using UnityEngine.Networking;
using UnityEngine.UI;
using UnityEngine.Video;

namespace SmartVirtualClassroom.Presentation.Classroom
{
    /// <summary>Displays slides (images/PDF pages) and video on the projector screen.</summary>
    public sealed class MediaDisplayController : MonoBehaviour
    {
        [SerializeField] private RawImage slideDisplay;
        [SerializeField] private RawImage videoDisplay;
        [SerializeField] private VideoPlayer videoPlayer;
        [SerializeField] private TMPro.TMP_Text titleText;

        private readonly List<MediaAsset> _slides = new();
        private readonly List<MediaAsset> _videos = new();
        private int _slideIndex;

        public void LoadMediaList(MediaListResponse response)
        {
            _slides.Clear();
            _videos.Clear();

            if (response?.Items == null) return;

            foreach (var item in response.Items)
            {
                if (item.Type == "video")
                {
                    _videos.Add(item);
                }
                else
                {
                    _slides.Add(item);
                }
            }

            _slideIndex = 0;
            ShowCurrentSlide();
            if (_videos.Count > 0)
            {
                LoadVideo(_videos[0]);
            }

            if (titleText != null && _slides.Count > 0)
            {
                titleText.text = _slides[0].Title;
            }
        }

        public void NextSlide()
        {
            if (_slides.Count == 0) return;
            _slideIndex = (_slideIndex + 1) % _slides.Count;
            ShowCurrentSlide();
        }

        public void PreviousSlide()
        {
            if (_slides.Count == 0) return;
            _slideIndex = (_slideIndex - 1 + _slides.Count) % _slides.Count;
            ShowCurrentSlide();
        }

        public void PlayVideo()
        {
            if (videoPlayer != null && videoPlayer.isPrepared)
            {
                videoPlayer.Play();
            }
        }

        public void PauseVideo()
        {
            if (videoPlayer != null)
            {
                videoPlayer.Pause();
            }
        }

        private void ShowCurrentSlide()
        {
            if (_slides.Count == 0 || slideDisplay == null) return;
            StartCoroutine(LoadTexture(_slides[_slideIndex].StorageUrl, tex =>
            {
                slideDisplay.texture = tex;
                if (titleText != null)
                {
                    titleText.text = _slides[_slideIndex].Title;
                }
            }));
        }

        private void LoadVideo(MediaAsset asset)
        {
            if (videoPlayer == null) return;

            videoPlayer.source = VideoSource.Url;
            videoPlayer.url = asset.StorageUrl;
            videoPlayer.renderMode = VideoRenderMode.RenderTexture;
            videoPlayer.targetTexture = new RenderTexture(1280, 720, 0);
            if (videoDisplay != null)
            {
                videoDisplay.texture = videoPlayer.targetTexture;
            }

            videoPlayer.Prepare();
            if (titleText != null)
            {
                titleText.text = asset.Title;
            }
        }

        private static IEnumerator LoadTexture(string url, Action<Texture2D> onLoaded)
        {
            using var request = UnityWebRequestTexture.GetTexture(url);
            yield return request.SendWebRequest();

            if (request.result == UnityWebRequest.Result.Success)
            {
                onLoaded?.Invoke(DownloadHandlerTexture.GetContent(request));
            }
            else
            {
                Debug.LogWarning($"[MediaDisplay] Failed to load texture: {request.error}");
            }
        }
    }
}
