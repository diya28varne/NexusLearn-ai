using SmartVirtualClassroom.Domain.Models;
using UnityEngine;

namespace SmartVirtualClassroom.Presentation.Avatars
{
    /// <summary>Controls local avatar representation and outfit colors.</summary>
    public sealed class AvatarController : MonoBehaviour
    {
        public UserProfile Profile { get; private set; }

        public void Initialize(UserProfile profile)
        {
            Profile = profile;
        }

        public void SetVisible(bool visible)
        {
            foreach (var renderer in GetComponentsInChildren<Renderer>())
            {
                renderer.enabled = visible;
            }
        }
    }
}
