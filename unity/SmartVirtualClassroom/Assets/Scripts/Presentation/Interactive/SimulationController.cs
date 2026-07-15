using SmartVirtualClassroom.Core.Bootstrap;
using SmartVirtualClassroom.Core.Interfaces;
using SmartVirtualClassroom.Domain.Events;
using UnityEngine;

namespace SmartVirtualClassroom.Presentation.Interactive
{
    /// <summary>Activates scene simulations (e.g. logic gate demo) when educational objects request them.</summary>
    public sealed class SimulationController : MonoBehaviour
    {
        [SerializeField] private CircuitSimulator circuitSimulator;
        [SerializeField] private GameObject simulationZoneHighlight;

        private IEventBus _eventBus;
        private System.Action<ObjectExplained> _explainedHandler;

        private void Start()
        {
            if (ServiceLocator.TryGet(out _eventBus))
            {
                _explainedHandler = OnObjectExplained;
                _eventBus.Subscribe(_explainedHandler);
            }
        }

        private void OnDestroy()
        {
            if (_eventBus != null && _explainedHandler != null)
            {
                _eventBus.Unsubscribe(_explainedHandler);
            }
        }

        private void OnObjectExplained(ObjectExplained evt)
        {
            if (evt.ObjectId != "logic_gate_01") return;
            StartCircuitSimulation();
        }

        public void StartCircuitSimulation()
        {
            if (simulationZoneHighlight != null)
            {
                simulationZoneHighlight.SetActive(true);
            }

            circuitSimulator?.ResetSimulation();
            _eventBus?.Publish(new SimulationStarted { SimulationId = "logic_gate_and" });
        }
    }
}
