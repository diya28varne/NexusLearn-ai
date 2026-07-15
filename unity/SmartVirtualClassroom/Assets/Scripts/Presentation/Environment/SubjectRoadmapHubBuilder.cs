using SmartVirtualClassroom.Presentation.UI;
using UnityEngine;

namespace SmartVirtualClassroom.Presentation.Environment
{
    /// <summary>Builds six subject roadmap kiosks in Main Tower (DSA, OS, CN, DBMS, SQL, Aptitude).</summary>
    public sealed class SubjectRoadmapHubBuilder : MonoBehaviour
    {
        private static readonly (string key, string label, Color color)[] Subjects =
        {
            ("dsa", "DSA", new Color(0.23f, 0.51f, 0.96f)),
            ("os", "OS", new Color(0.55f, 0.36f, 0.96f)),
            ("cn", "CN", new Color(0.02f, 0.71f, 0.83f)),
            ("dbms", "DBMS", new Color(0.96f, 0.62f, 0.04f)),
            ("sql", "SQL", new Color(0.06f, 0.73f, 0.51f)),
            ("aptitude", "APTITUDE", new Color(0.93f, 0.28f, 0.60f)),
        };

        private void Awake()
        {
            if (transform.childCount > 0) return;
            BuildHub();
        }

        private void BuildHub()
        {
            var hub = new GameObject("SubjectRoadmapHub");
            hub.transform.SetParent(transform, false);
            hub.transform.localPosition = new Vector3(0f, 0f, -4f);

            var sign = GameObject.CreatePrimitive(PrimitiveType.Cube);
            sign.name = "RoadmapSign";
            sign.transform.SetParent(hub.transform, false);
            sign.transform.localPosition = new Vector3(0f, 2.5f, 0f);
            sign.transform.localScale = new Vector3(8f, 0.5f, 0.2f);
            Destroy(sign.GetComponent<Collider>());
            sign.GetComponent<Renderer>().material.color = new Color(0.15f, 0.18f, 0.25f);

            for (var i = 0; i < Subjects.Length; i++)
            {
                var (key, label, color) = Subjects[i];
                var x = -10f + i * 4f;
                CreateKiosk(hub.transform, new Vector3(x, 0f, 0f), key, label, color);
            }
        }

        private static void CreateKiosk(Transform parent, Vector3 localPos, string subjectKey, string label, Color color)
        {
            var kiosk = new GameObject($"Kiosk_{subjectKey}");
            kiosk.transform.SetParent(parent, false);
            kiosk.transform.localPosition = localPos;

            var platform = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
            platform.name = "Platform";
            platform.transform.SetParent(kiosk.transform, false);
            platform.transform.localPosition = new Vector3(0f, 0.15f, 0f);
            platform.transform.localScale = new Vector3(1.6f, 0.1f, 1.6f);
            Destroy(platform.GetComponent<Collider>());
            platform.GetComponent<Renderer>().material.color = color * 0.6f;

            var pillar = GameObject.CreatePrimitive(PrimitiveType.Cube);
            pillar.name = "Pillar";
            pillar.transform.SetParent(kiosk.transform, false);
            pillar.transform.localPosition = new Vector3(0f, 1.2f, 0f);
            pillar.transform.localScale = new Vector3(1.2f, 2.4f, 0.4f);
            Destroy(pillar.GetComponent<Collider>());
            pillar.GetComponent<Renderer>().material.color = color;

            var trigger = new GameObject("Trigger");
            trigger.transform.SetParent(kiosk.transform, false);
            trigger.transform.localPosition = new Vector3(0f, 1.2f, 0f);
            var col = trigger.AddComponent<BoxCollider>();
            col.isTrigger = true;
            col.size = new Vector3(2f, 2.5f, 1.5f);

            var portal = trigger.AddComponent<SubjectRoadmapPortal>();
            portal.Configure(subjectKey, label);

            var textGo = new GameObject("Label");
            textGo.transform.SetParent(kiosk.transform, false);
            textGo.transform.localPosition = new Vector3(0f, 2.6f, 0f);
            var textMesh = textGo.AddComponent<TextMesh>();
            textMesh.text = label;
            textMesh.fontSize = 48;
            textMesh.characterSize = 0.08f;
            textMesh.anchor = TextAnchor.MiddleCenter;
            textMesh.color = Color.white;
        }
    }
}
