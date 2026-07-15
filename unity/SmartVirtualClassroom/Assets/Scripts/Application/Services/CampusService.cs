using System;
using SmartVirtualClassroom.Core.Interfaces;
using SmartVirtualClassroom.Domain.Models;

namespace SmartVirtualClassroom.Application.Services
{
    public sealed class CampusService : ICampusService
    {
        private readonly IApiClient _api;

        public CampusService(IApiClient api)
        {
            _api = api;
        }

        public void GetRoadmaps(string courseCode, Action<MainTowerRoadmapsModel> onSuccess, Action<string> onError)
        {
            var path = $"/campus/roadmaps?course_code={Uri.EscapeDataString(courseCode)}";
            _api.Get<MainTowerRoadmapsModel>(path, result =>
            {
                if (result.Success && result.Data?.Subjects != null)
                {
                    onSuccess?.Invoke(result.Data);
                }
                else
                {
                    onError?.Invoke(result.Error ?? "Roadmaps unavailable");
                }
            });
        }

        public void GetSubjectRoadmap(string courseCode, string subjectKey, Action<SubjectRoadmapModel> onSuccess, Action<string> onError)
        {
            var path = $"/campus/roadmaps?course_code={Uri.EscapeDataString(courseCode)}&subject={Uri.EscapeDataString(subjectKey)}";
            _api.Get<SubjectRoadmapModel>(path, result =>
            {
                if (result.Success && result.Data != null)
                {
                    onSuccess?.Invoke(result.Data);
                }
                else
                {
                    onError?.Invoke(result.Error ?? "Subject roadmap unavailable");
                }
            });
        }
    }
}
