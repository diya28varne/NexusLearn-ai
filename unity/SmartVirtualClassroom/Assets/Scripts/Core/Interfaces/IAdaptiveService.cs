using System;
using SmartVirtualClassroom.Domain.Models;

namespace SmartVirtualClassroom.Core.Interfaces
{
    public interface IAdaptiveService
    {
        void GetNext(string courseCode, int minutesAvailable, Action<AdaptiveNextResponse> onSuccess, Action<string> onError);
    }
}
