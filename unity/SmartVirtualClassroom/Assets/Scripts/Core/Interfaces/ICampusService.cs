using System;
using SmartVirtualClassroom.Domain.Models;

namespace SmartVirtualClassroom.Core.Interfaces
{
    public interface ICampusService
    {
        void GetRoadmaps(string courseCode, Action<MainTowerRoadmapsModel> onSuccess, Action<string> onError);
        void GetSubjectRoadmap(string courseCode, string subjectKey, Action<SubjectRoadmapModel> onSuccess, Action<string> onError);
    }
}
