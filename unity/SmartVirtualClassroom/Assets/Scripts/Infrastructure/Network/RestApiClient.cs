using System.Collections.Generic;
using System;
using System.Collections;
using System.Text;
using Newtonsoft.Json;
using SmartVirtualClassroom.Core.Interfaces;
using SmartVirtualClassroom.Domain.Models;
using UnityEngine;
using UnityEngine.Networking;

namespace SmartVirtualClassroom.Infrastructure.Network
{
    /// <summary>REST client for the FastAPI backend using UnityWebRequest.</summary>
    public sealed class RestApiClient : IApiClient
    {
        private readonly MonoBehaviour _runner;
        private string _baseUrl = "http://localhost:8000/api/v1";

        public string AuthToken { get; set; }

        public RestApiClient(MonoBehaviour runner)
        {
            _runner = runner;
        }

        public void SetBaseUrl(string baseUrl) => _baseUrl = baseUrl.TrimEnd('/');

        public void Get<T>(string path, Action<ApiResult<T>> onComplete)
        {
            _runner.StartCoroutine(SendRequest(UnityWebRequest.kHttpVerbGET, path, null, onComplete));
        }

        public void Post<TRequest, TResponse>(string path, TRequest body, Action<ApiResult<TResponse>> onComplete)
        {
            var json = JsonConvert.SerializeObject(body);
            _runner.StartCoroutine(SendRequest(UnityWebRequest.kHttpVerbPOST, path, json, onComplete));
        }

        public void Patch<TResponse>(string path, Action<ApiResult<TResponse>> onComplete)
        {
            _runner.StartCoroutine(SendRequest("PATCH", path, null, onComplete));
        }

        public void Put<TRequest, TResponse>(string path, TRequest body, Action<ApiResult<TResponse>> onComplete)
        {
            var json = JsonConvert.SerializeObject(body);
            _runner.StartCoroutine(SendRequest(UnityWebRequest.kHttpVerbPUT, path, json, onComplete));
        }

        public void PostForm<TResponse>(string path, Dictionary<string, string> formFields, Action<ApiResult<TResponse>> onComplete)
        {
            _runner.StartCoroutine(SendFormRequest(path, formFields, onComplete));
        }

        private IEnumerator SendFormRequest<T>(string path, Dictionary<string, string> formFields, Action<ApiResult<T>> onComplete)
        {
            var url = $"{_baseUrl}/{path.TrimStart('/')}";
            var form = new WWWForm();
            foreach (var pair in formFields)
            {
                form.AddField(pair.Key, pair.Value ?? string.Empty);
            }

            using var request = UnityWebRequest.Post(url, form);
            request.downloadHandler = new DownloadHandlerBuffer();

            if (!string.IsNullOrEmpty(AuthToken))
            {
                request.SetRequestHeader("Authorization", $"Bearer {AuthToken}");
            }

            request.SetRequestHeader("Accept", "application/json");
            yield return request.SendWebRequest();

            if (request.result != UnityWebRequest.Result.Success)
            {
                onComplete?.Invoke(ApiResult<T>.Fail($"HTTP {request.responseCode}: {request.error}"));
                yield break;
            }

            try
            {
                var envelope = JsonConvert.DeserializeObject<ApiEnvelope<T>>(request.downloadHandler.text);
                if (envelope != null && envelope.Success)
                {
                    onComplete?.Invoke(ApiResult<T>.Ok(envelope.Data));
                }
                else
                {
                    onComplete?.Invoke(ApiResult<T>.Fail(envelope?.Error ?? "Unknown API error"));
                }
            }
            catch (Exception ex)
            {
                onComplete?.Invoke(ApiResult<T>.Fail($"Parse error: {ex.Message}"));
            }
        }

        private IEnumerator SendRequest<T>(string method, string path, string jsonBody, Action<ApiResult<T>> onComplete)
        {
            var url = $"{_baseUrl}/{path.TrimStart('/')}";
            using var request = new UnityWebRequest(url, method);
            request.downloadHandler = new DownloadHandlerBuffer();

            if (!string.IsNullOrEmpty(jsonBody))
            {
                var raw = Encoding.UTF8.GetBytes(jsonBody);
                request.uploadHandler = new UploadHandlerRaw(raw);
                request.SetRequestHeader("Content-Type", "application/json");
            }

            if (!string.IsNullOrEmpty(AuthToken))
            {
                request.SetRequestHeader("Authorization", $"Bearer {AuthToken}");
            }

            request.SetRequestHeader("Accept", "application/json");

            yield return request.SendWebRequest();

            if (request.result != UnityWebRequest.Result.Success)
            {
                onComplete?.Invoke(ApiResult<T>.Fail($"HTTP {request.responseCode}: {request.error}"));
                yield break;
            }

            try
            {
                var envelope = JsonConvert.DeserializeObject<ApiEnvelope<T>>(request.downloadHandler.text);
                if (envelope != null && envelope.Success)
                {
                    onComplete?.Invoke(ApiResult<T>.Ok(envelope.Data));
                }
                else
                {
                    onComplete?.Invoke(ApiResult<T>.Fail(envelope?.Error ?? "Unknown API error"));
                }
            }
            catch (Exception ex)
            {
                onComplete?.Invoke(ApiResult<T>.Fail($"Parse error: {ex.Message}"));
            }
        }
    }
}
