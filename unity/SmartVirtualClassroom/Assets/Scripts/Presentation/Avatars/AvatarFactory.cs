using SmartVirtualClassroom.Domain.Models;
using UnityEngine;
using TMPro;

namespace SmartVirtualClassroom.Presentation.Avatars
{
    /// <summary>Builds a simple student avatar from primitives and user profile data.</summary>
    public static class AvatarFactory
    {
        public static GameObject CreateLocalAvatar(UserProfile profile, Transform parent)
        {
            var root = new GameObject($"Avatar_{profile.DisplayName}");
            root.transform.SetParent(parent, false);

            var body = GameObject.CreatePrimitive(PrimitiveType.Capsule);
            body.name = "Body";
            body.transform.SetParent(root.transform, false);
            body.transform.localPosition = new Vector3(0f, 1f, 0f);
            body.transform.localScale = new Vector3(0.5f, 0.9f, 0.35f);
            ApplyColor(body, ResolveOutfitColor(profile));

            var head = GameObject.CreatePrimitive(PrimitiveType.Sphere);
            head.name = "Head";
            head.transform.SetParent(root.transform, false);
            head.transform.localPosition = new Vector3(0f, 1.85f, 0f);
            head.transform.localScale = Vector3.one * 0.35f;
            ApplyColor(head, ResolveSkinColor(profile));

            var nameplateGo = new GameObject("Nameplate");
            nameplateGo.transform.SetParent(root.transform, false);
            nameplateGo.transform.localPosition = new Vector3(0f, 2.3f, 0f);
            nameplateGo.transform.localScale = Vector3.one * 0.05f;

            var text = nameplateGo.AddComponent<TextMeshPro>();
            text.text = profile.DisplayName;
            text.fontSize = 24;
            text.alignment = TextAlignmentOptions.Center;
            text.color = Color.white;

            var controller = root.AddComponent<AvatarController>();
            controller.Initialize(profile);

            return root;
        }

        private static Color ResolveSkinColor(UserProfile profile)
        {
            var tone = profile?.AvatarConfig?.SkinTone?.ToLower() ?? "medium";
            return tone switch
            {
                "light" => new Color(0.95f, 0.82f, 0.72f),
                "dark" => new Color(0.45f, 0.3f, 0.22f),
                _ => new Color(0.78f, 0.6f, 0.45f)
            };
        }

        private static Color ResolveOutfitColor(UserProfile profile)
        {
            var outfit = profile?.AvatarConfig?.OutfitId ?? "default_01";
            return outfit.Contains("lab") ? new Color(0.9f, 0.9f, 0.95f) : new Color(0.2f, 0.35f, 0.55f);
        }

        private static void ApplyColor(GameObject go, Color color)
        {
            var renderer = go.GetComponent<Renderer>();
            if (renderer != null)
            {
                renderer.material.color = color;
            }
        }
    }
}
