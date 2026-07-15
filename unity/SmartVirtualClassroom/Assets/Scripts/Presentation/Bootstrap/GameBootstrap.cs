using System.Collections;
using SmartVirtualClassroom.Application.Services;
using SmartVirtualClassroom.Application.UseCases;
using SmartVirtualClassroom.Core.Bootstrap;
using SmartVirtualClassroom.Core.Constants;
using SmartVirtualClassroom.Core.Interfaces;
using SmartVirtualClassroom.Domain.Events;
using SmartVirtualClassroom.Infrastructure.Config;
using SmartVirtualClassroom.Infrastructure.Network;
using SmartVirtualClassroom.Infrastructure.Scenes;
using SmartVirtualClassroom.Presentation.UI;
using UnityEngine;

namespace SmartVirtualClassroom.Presentation.Bootstrap
{
    /// <summary>
    /// Application entry point. Initializes DI, authenticates with the API,
    /// persists across scenes, and loads the campus hub.
    /// </summary>
    public sealed class GameBootstrap : MonoBehaviour
    {
        [SerializeField] private AppConfig appConfig;
        [SerializeField] private LoadingScreenController loadingScreen;
        [SerializeField] private string initialScene = SceneNames.MainTower;

        private EventBus _eventBus;
        private SessionService _sessionService;
        private ISceneLoader _sceneLoader;
        private SessionHeartbeat _heartbeat;

        private void Awake()
        {
            DontDestroyOnLoad(gameObject);
            PersistXrRig();
            EnsureAppConfig();
            RegisterServices();
            SubscribeEvents();
        }

        private static void PersistXrRig()
        {
            var xrOrigin = FindFirstObjectByType<Unity.XR.CoreUtils.XROrigin>();
            if (xrOrigin != null && xrOrigin.gameObject.transform.root != null)
            {
                DontDestroyOnLoad(xrOrigin.gameObject.transform.root.gameObject);
            }
        }

        private void Start()
        {
            loadingScreen?.Show("Connecting to Virtual Campus...");
            _sessionService.Initialize(success =>
            {
                if (!success)
                {
                    loadingScreen?.Show("API connection failed. Check backend and AppConfig.");
                    return;
                }

                loadingScreen?.Show("Loading campus...");
                _sceneLoader.LoadScene(initialScene, additive: false, loaded =>
                {
                    if (loaded)
                    {
                        loadingScreen?.Hide();
                        _heartbeat = gameObject.AddComponent<SessionHeartbeat>();
                        _heartbeat.Initialize(appConfig);
                    }
                });
            });
        }

        private void EnsureAppConfig()
        {
            if (appConfig != null) return;

            appConfig = Resources.Load<AppConfig>("Config/AppConfig");
            if (appConfig == null)
            {
                Debug.LogWarning("[GameBootstrap] AppConfig not found in Resources/Config/. Using defaults.");
                appConfig = ScriptableObject.CreateInstance<AppConfig>();
            }
        }

        private void RegisterServices()
        {
            _eventBus = new EventBus();
            var apiClient = new RestApiClient(this);
            var enterScene = new EnterSceneUseCase(apiClient);
            _sessionService = new SessionService(apiClient, appConfig, enterScene);
            _sceneLoader = new UnitySceneLoader(this, _eventBus);

            ServiceLocator.Register<IEventBus>(_eventBus);
            ServiceLocator.Register<IApiClient>(apiClient);
            ServiceLocator.Register<ISessionService>(_sessionService);
            ServiceLocator.Register<ISceneLoader>(_sceneLoader);
            ServiceLocator.Register<GetSceneDetailUseCase>(new GetSceneDetailUseCase(apiClient));
            ServiceLocator.Register<IAITutorService>(new AITutorService(apiClient, _sessionService, appConfig));
            ServiceLocator.Register<GetInteractiveObjectsUseCase>(new GetInteractiveObjectsUseCase(apiClient));
            ServiceLocator.Register<IAdaptiveService>(new AdaptiveService(apiClient));
            ServiceLocator.Register<ICampusService>(new CampusService(apiClient));
        }

        private void SubscribeEvents()
        {
            _eventBus.Subscribe<LoadingStatusChanged>(evt =>
            {
                loadingScreen?.Show(evt.Message, evt.Progress);
            });

            _eventBus.Subscribe<SceneLoadCompleted>(evt =>
            {
                if (evt.Success)
                {
                    loadingScreen?.Hide();
                }
            });
        }

        private void OnDestroy()
        {
            ServiceLocator.Clear();
        }
    }
}
