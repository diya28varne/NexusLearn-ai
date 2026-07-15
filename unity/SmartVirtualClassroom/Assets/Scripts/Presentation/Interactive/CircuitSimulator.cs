using UnityEngine;
using UnityEngine.UI;

namespace SmartVirtualClassroom.Presentation.Interactive
{
    /// <summary>Simple AND-gate simulation with toggle inputs and output indicator.</summary>
    public sealed class CircuitSimulator : MonoBehaviour
    {
        [SerializeField] private Toggle inputA;
        [SerializeField] private Toggle inputB;
        [SerializeField] private Renderer outputLed;
        [SerializeField] private Color offColor = new(0.15f, 0.15f, 0.15f);
        [SerializeField] private Color onColor = new(0.2f, 1f, 0.3f);

        private void Awake()
        {
            if (inputA != null) inputA.onValueChanged.AddListener(_ => Evaluate());
            if (inputB != null) inputB.onValueChanged.AddListener(_ => Evaluate());
            Evaluate();
        }

        public void ResetSimulation()
        {
            if (inputA != null) inputA.isOn = false;
            if (inputB != null) inputB.isOn = false;
            Evaluate();
        }

        private void Evaluate()
        {
            var result = (inputA != null && inputA.isOn) && (inputB != null && inputB.isOn);
            if (outputLed != null)
            {
                outputLed.material.color = result ? onColor : offColor;
            }
        }
    }
}
