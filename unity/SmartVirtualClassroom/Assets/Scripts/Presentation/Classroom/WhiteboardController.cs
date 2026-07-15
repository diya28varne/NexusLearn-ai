using System.Collections.Generic;
using SmartVirtualClassroom.Domain.Models;
using UnityEngine;

namespace SmartVirtualClassroom.Presentation.Classroom
{
    /// <summary>Renders and manages whiteboard strokes using LineRenderers.</summary>
    public sealed class WhiteboardController : MonoBehaviour
    {
        [SerializeField] private Transform strokeRoot;
        [SerializeField] private Material strokeMaterial;
        [SerializeField] private float boardWidth = 4f;
        [SerializeField] private float boardHeight = 2.25f;

        private readonly Dictionary<string, LineRenderer> _strokeLines = new();
        private readonly List<WhiteboardStroke> _strokes = new();

        public IReadOnlyList<WhiteboardStroke> Strokes => _strokes;

        public void LoadState(WhiteboardState state)
        {
            ClearLocal();
            if (state?.Strokes == null) return;

            foreach (var stroke in state.Strokes)
            {
                _strokes.Add(stroke);
                CreateLineRenderer(stroke);
                UpdateLineRenderer(stroke);
            }
        }

        public WhiteboardStroke BeginStroke(string strokeId, Color color, float width)
        {
            var stroke = new WhiteboardStroke
            {
                StrokeId = strokeId,
                Color = "#" + ColorUtility.ToHtmlStringRGB(color),
                Width = width,
                Points = new List<WhiteboardPoint>()
            };
            _strokes.Add(stroke);
            CreateLineRenderer(stroke);
            return stroke;
        }

        public void AddPoint(WhiteboardStroke stroke, Vector3 worldPoint)
        {
            stroke.Points.Add(NormalizeWorldPoint(worldPoint));
            UpdateLineRenderer(stroke);
        }

        public void EndStroke(WhiteboardStroke stroke)
        {
            UpdateLineRenderer(stroke);
        }

        public void ClearBoard() => ClearLocal();

        private void ClearLocal()
        {
            _strokes.Clear();
            foreach (var line in _strokeLines.Values)
            {
                if (line != null) Destroy(line.gameObject);
            }
            _strokeLines.Clear();
        }

        private void CreateLineRenderer(WhiteboardStroke stroke)
        {
            var go = new GameObject($"Stroke_{stroke.StrokeId}");
            go.transform.SetParent(strokeRoot != null ? strokeRoot : transform, false);

            var line = go.AddComponent<LineRenderer>();
            line.material = strokeMaterial != null ? strokeMaterial : new Material(Shader.Find("Sprites/Default"));
            line.startWidth = stroke.Width;
            line.endWidth = stroke.Width;
            line.useWorldSpace = false;
            line.numCapVertices = 4;

            if (ColorUtility.TryParseHtmlString(stroke.Color, out var color))
            {
                line.startColor = color;
                line.endColor = color;
            }

            _strokeLines[stroke.StrokeId] = line;
        }

        private void UpdateLineRenderer(WhiteboardStroke stroke)
        {
            if (!_strokeLines.TryGetValue(stroke.StrokeId, out var line) || stroke.Points.Count == 0)
            {
                return;
            }

            line.positionCount = stroke.Points.Count;
            for (var i = 0; i < stroke.Points.Count; i++)
            {
                line.SetPosition(i, DenormalizePoint(stroke.Points[i]));
            }
        }

        private WhiteboardPoint NormalizeWorldPoint(Vector3 worldPoint)
        {
            var local = transform.InverseTransformPoint(worldPoint);
            var nx = Mathf.InverseLerp(-boardWidth * 0.5f, boardWidth * 0.5f, local.x);
            var ny = Mathf.InverseLerp(-boardHeight * 0.5f, boardHeight * 0.5f, local.y);
            return new WhiteboardPoint(Mathf.Clamp01(nx), Mathf.Clamp01(ny));
        }

        private Vector3 DenormalizePoint(WhiteboardPoint point)
        {
            var x = Mathf.Lerp(-boardWidth * 0.5f, boardWidth * 0.5f, point.X);
            var y = Mathf.Lerp(-boardHeight * 0.5f, boardHeight * 0.5f, point.Y);
            return new Vector3(x, y, 0.01f);
        }
    }
}
