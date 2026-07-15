using System;
using SmartVirtualClassroom.Domain.Models;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

namespace SmartVirtualClassroom.Presentation.Classroom
{
    /// <summary>XR pen that draws on the whiteboard using raycast hits.</summary>
    public sealed class WhiteboardPen : MonoBehaviour
    {
        [SerializeField] private WhiteboardController whiteboard;
        [SerializeField] private XRRayInteractor rayInteractor;
        [SerializeField] private Color penColor = Color.white;
        [SerializeField] private float penWidth = 0.015f;
        [SerializeField] private float minPointDistance = 0.005f;

        private WhiteboardStroke _activeStroke;
        private Vector3 _lastPoint;
        private bool _isDrawing;

        private void Update()
        {
            if (whiteboard == null) return;

            var isPressed = IsTriggerPressed();
            if (isPressed && TryGetBoardHit(out var hitPoint))
            {
                if (!_isDrawing)
                {
                    _activeStroke = whiteboard.BeginStroke(Guid.NewGuid().ToString("N"), penColor, penWidth);
                    _isDrawing = true;
                    _lastPoint = hitPoint;
                    whiteboard.AddPoint(_activeStroke, hitPoint);
                }
                else if (Vector3.Distance(hitPoint, _lastPoint) >= minPointDistance)
                {
                    whiteboard.AddPoint(_activeStroke, hitPoint);
                    _lastPoint = hitPoint;
                }
            }
            else if (_isDrawing)
            {
                whiteboard.EndStroke(_activeStroke);
                _isDrawing = false;
                NotifyStrokeCompleted();
                _activeStroke = null;
            }
        }

        private void NotifyStrokeCompleted()
        {
            var controller = FindFirstObjectByType<SmartClassroomController>();
            controller?.MarkWhiteboardDirty();
        }

        private bool IsTriggerPressed()
        {
            if (rayInteractor != null && rayInteractor.isActiveAndEnabled)
            {
                return rayInteractor.hasSelection || Input.GetMouseButton(0);
            }

            return Input.GetMouseButton(0);
        }

        private bool TryGetBoardHit(out Vector3 hitPoint)
        {
            hitPoint = default;

            if (rayInteractor != null &&
                rayInteractor.TryGetCurrent3DRaycastHit(out var hit) &&
                hit.collider.GetComponentInParent<WhiteboardController>() == whiteboard)
            {
                hitPoint = hit.point;
                return true;
            }

            // Desktop fallback: mouse ray
            var cam = Camera.main;
            if (cam == null) return false;

            var ray = cam.ScreenPointToRay(Input.mousePosition);
            if (Physics.Raycast(ray, out var mouseHit) &&
                mouseHit.collider.GetComponentInParent<WhiteboardController>() == whiteboard)
            {
                hitPoint = mouseHit.point;
                return true;
            }

            return false;
        }
    }
}
