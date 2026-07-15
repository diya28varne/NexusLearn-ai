using System;
using System.Collections;
using SmartVirtualClassroom.Core.Interfaces;
using SmartVirtualClassroom.Domain.Events;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace SmartVirtualClassroom.Infrastructure.Scenes
{
    /// <summary>Loads scenes via Unity SceneManager (Addressables in Phase 3+).</summary>
    public sealed class UnitySceneLoader : ISceneLoader
    {
        private readonly MonoBehaviour _runner;
        private readonly Core.Bootstrap.EventBus _eventBus;

        public bool IsLoading { get; private set; }
        public string CurrentScene { get; private set; }

        public UnitySceneLoader(MonoBehaviour runner, Core.Bootstrap.EventBus eventBus)
        {
            _runner = runner;
            _eventBus = eventBus;
        }

        public void LoadScene(string sceneName, bool additive, Action<bool> onComplete = null)
        {
            if (IsLoading)
            {
                onComplete?.Invoke(false);
                return;
            }

            _runner.StartCoroutine(LoadSceneRoutine(sceneName, additive, onComplete));
        }

        public void UnloadScene(string sceneName, Action<bool> onComplete = null)
        {
            _runner.StartCoroutine(UnloadSceneRoutine(sceneName, onComplete));
        }

        private IEnumerator LoadSceneRoutine(string sceneName, bool additive, Action<bool> onComplete)
        {
            IsLoading = true;
            _eventBus.Publish(new LoadingStatusChanged { Message = $"Loading {sceneName}...", Progress = 0f });

            var mode = additive ? LoadSceneMode.Additive : LoadSceneMode.Single;
            var op = SceneManager.LoadSceneAsync(sceneName, mode);

            while (!op.isDone)
            {
                _eventBus.Publish(new LoadingStatusChanged
                {
                    Message = $"Loading {sceneName}...",
                    Progress = op.progress
                });
                yield return null;
            }

            if (!additive)
            {
                CurrentScene = sceneName;
            }

            IsLoading = false;
            _eventBus.Publish(new SceneLoadCompleted { SceneName = sceneName, Success = true });
            onComplete?.Invoke(true);
        }

        private IEnumerator UnloadSceneRoutine(string sceneName, Action<bool> onComplete)
        {
            var op = SceneManager.UnloadSceneAsync(sceneName);
            if (op == null)
            {
                onComplete?.Invoke(false);
                yield break;
            }

            while (!op.isDone)
            {
                yield return null;
            }

            onComplete?.Invoke(true);
        }
    }
}
