using System.Collections.Generic;
using SmartVirtualClassroom.Application.UseCases;
using SmartVirtualClassroom.Core.Bootstrap;
using SmartVirtualClassroom.Core.Constants;
using SmartVirtualClassroom.Core.Interfaces;
using SmartVirtualClassroom.Domain.Events;
using SmartVirtualClassroom.Domain.Models;
using UnityEngine;

namespace SmartVirtualClassroom.Presentation.Interactive
{
    /// <summary>Preloads interactive object metadata from the backend and binds it to scene props.</summary>
    public sealed class InteractiveObjectManager : MonoBehaviour
    {
        [SerializeField] private string sceneId = SceneIds.TechLab;
        [SerializeField] private string courseCode = CourseCodes.Default;

        private readonly Dictionary<string, InteractiveObjectData> _catalog = new();
        private GetInteractiveObjectsUseCase _getObjects;

        public IReadOnlyDictionary<string, InteractiveObjectData> Catalog => _catalog;

        private void Start()
        {
            var api = ServiceLocator.Get<IApiClient>();
            _getObjects = new GetInteractiveObjectsUseCase(api);
            LoadCatalog();
        }

        public void LoadCatalog()
        {
            _getObjects.Execute(courseCode, sceneId, response =>
            {
                _catalog.Clear();
                foreach (var item in response.Items)
                {
                    _catalog[item.ObjectId] = item;
                }

                BindSceneObjects();

                if (ServiceLocator.TryGet<IEventBus>(out var bus))
                {
                    bus.Publish(new InteractiveObjectsLoaded
                    {
                        Count = _catalog.Count,
                        SceneId = sceneId
                    });
                }

                Debug.Log($"[InteractiveObjectManager] Loaded {_catalog.Count} objects for {sceneId}");
            }, error => Debug.LogWarning($"[InteractiveObjectManager] Load failed: {error}"));
        }

        private void BindSceneObjects()
        {
            var objects = FindObjectsByType<EducationalObject>(FindObjectsSortMode.None);
            foreach (var obj in objects)
            {
                if (_catalog.TryGetValue(obj.ObjectId, out var data))
                {
                    obj.Configure(data);
                }
            }
        }

        public bool TryGet(string objectId, out InteractiveObjectData data) =>
            _catalog.TryGetValue(objectId, out data);
    }
}
