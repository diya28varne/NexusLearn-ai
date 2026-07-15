using SmartVirtualClassroom.Core.Bootstrap;
using SmartVirtualClassroom.Core.Constants;
using SmartVirtualClassroom.Core.Interfaces;
using SmartVirtualClassroom.Domain.Events;
using SmartVirtualClassroom.Domain.Models;
using UnityEngine;

namespace SmartVirtualClassroom.Presentation.Avatars
{
    /// <summary>Spawns the local student avatar in classroom scenes.</summary>
    public sealed class LocalAvatarManager : MonoBehaviour
    {
        [SerializeField] private Transform avatarAnchor;
        [SerializeField] private bool mirrorPlayerPosition = true;

        private GameObject _avatarInstance;

        private void Start()
        {
            if (!ServiceLocator.TryGet<ISessionService>(out var sessionService)) return;
            if (sessionService.CurrentUser == null) return;

            SpawnAvatar(sessionService.CurrentUser);
        }

        public void SpawnAvatar(UserProfile profile)
        {
            if (_avatarInstance != null)
            {
                Destroy(_avatarInstance);
            }

            var anchor = avatarAnchor != null ? avatarAnchor : transform;
            _avatarInstance = AvatarFactory.CreateLocalAvatar(profile, anchor);

            if (mirrorPlayerPosition)
            {
                PositionNearPlayer(_avatarInstance.transform);
            }

            if (ServiceLocator.TryGet<IEventBus>(out var bus))
            {
                bus.Publish(new AvatarSpawned { DisplayName = profile.DisplayName });
            }
        }

        private static void PositionNearPlayer(Transform avatarTransform)
        {
            var player = GameObject.FindGameObjectWithTag(Tags.Player);
            if (player == null) return;

            avatarTransform.position = player.transform.position + player.transform.right * 0.8f;
            avatarTransform.rotation = Quaternion.LookRotation(-player.transform.forward, Vector3.up);
        }
    }
}
