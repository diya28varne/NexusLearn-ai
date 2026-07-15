using SmartVirtualClassroom.Core.Constants;
using SmartVirtualClassroom.Presentation.Portals;
using SmartVirtualClassroom.Presentation.UI;
using UnityEngine;

namespace SmartVirtualClassroom.Presentation.Environment
{
    /// <summary>
    /// Runtime greybox builder for Main Tower when scenes are opened without editor setup.
    /// Disabled automatically if portal zones already exist.
    /// </summary>
    public sealed class MainTowerGreyboxBuilder : MonoBehaviour
    {
        [SerializeField] private Material floorMaterial;
        [SerializeField] private Material wallMaterial;
        [SerializeField] private Material portalMaterial;

        private void Awake()
        {
            if (FindFirstObjectByType<ScenePortal>() != null)
            {
                EnsureAdaptiveHighlighter();
                return;
            }
            BuildGreybox();
            EnsureAdaptiveHighlighter();
        }

        private static void EnsureAdaptiveHighlighter()
        {
            if (FindFirstObjectByType<AdaptivePortalHighlighter>() != null) return;
            var host = new GameObject("AdaptivePortalHighlighter");
            host.AddComponent<AdaptivePortalHighlighter>();
        }

        private void BuildGreybox()
        {
            var root = new GameObject("Greybox_Root");
            root.transform.SetParent(transform, false);

            CreateFloor(root.transform);
            CreateTowerBlock(root.transform, new Vector3(0f, 5f, 0f), new Vector3(12f, 10f, 12f), "MainTower_Building");
            CreatePortal(root.transform, new Vector3(-8f, 1.5f, 0f), SceneIds.LectureHall, SceneNames.LectureHall, "Lecture Hall");
            CreatePortal(root.transform, new Vector3(8f, 1.5f, 0f), SceneIds.TechLab, SceneNames.TechLab, "Tech Lab");
            CreatePortal(root.transform, new Vector3(0f, 1.5f, 10f), SceneIds.Library, SceneNames.Library, "Library");

            var roadmapHub = new GameObject("SubjectRoadmapHubBuilder");
            roadmapHub.transform.SetParent(root.transform, false);
            roadmapHub.AddComponent<SubjectRoadmapHubBuilder>();

            var spawn = new GameObject("DefaultSpawn");
            spawn.transform.SetParent(root.transform, false);
            spawn.transform.position = new Vector3(0f, 0.1f, -6f);
            spawn.tag = Tags.SpawnPoint;
        }

        private void CreateFloor(Transform parent)
        {
            var floor = GameObject.CreatePrimitive(PrimitiveType.Plane);
            floor.name = "Ground";
            floor.transform.SetParent(parent, false);
            floor.transform.localScale = new Vector3(4f, 1f, 4f);
            ApplyMaterial(floor, floorMaterial, new Color(0.25f, 0.28f, 0.32f));
        }

        private void CreateTowerBlock(Transform parent, Vector3 position, Vector3 scale, string name)
        {
            var block = GameObject.CreatePrimitive(PrimitiveType.Cube);
            block.name = name;
            block.transform.SetParent(parent, false);
            block.transform.position = position;
            block.transform.localScale = scale;
            ApplyMaterial(block, wallMaterial, new Color(0.35f, 0.38f, 0.45f));
        }

        private void CreatePortal(Transform parent, Vector3 position, string sceneId, string unityScene, string label)
        {
            var portalGo = new GameObject($"Portal_{unityScene}");
            portalGo.transform.SetParent(parent, false);
            portalGo.transform.position = position;
            portalGo.transform.localScale = new Vector3(2.5f, 3f, 0.5f);

            var col = portalGo.AddComponent<BoxCollider>();
            col.isTrigger = true;
            portalGo.tag = Tags.Portal;

            var visual = GameObject.CreatePrimitive(PrimitiveType.Cube);
            visual.name = "Visual";
            visual.transform.SetParent(portalGo.transform, false);
            visual.transform.localPosition = Vector3.zero;
            Destroy(visual.GetComponent<Collider>());
            ApplyMaterial(visual, portalMaterial, new Color(0.1f, 0.6f, 0.95f, 0.6f));

            var portal = portalGo.AddComponent<ScenePortal>();
            portal.Configure(CourseCodes.Default, sceneId, unityScene, label);
        }

        private static void ApplyMaterial(GameObject go, Material mat, Color fallback)
        {
            var renderer = go.GetComponent<Renderer>();
            if (renderer == null) return;

            if (mat != null)
            {
                renderer.material = mat;
            }
            else
            {
                renderer.material.color = fallback;
            }
        }
    }
}
