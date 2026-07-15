using System;
using SmartVirtualClassroom.Core.Interfaces;
using SmartVirtualClassroom.Domain.Models;

namespace SmartVirtualClassroom.Application.Services
{
    public sealed class AdaptiveService : IAdaptiveService
    {
        private readonly IApiClient _api;

        public AdaptiveService(IApiClient api)
        {
            _api = api;
        }

        public void GetNext(string courseCode, int minutesAvailable, Action<AdaptiveNextResponse> onSuccess, Action<string> onError)
        {
            var path = $"/adaptive/next?course_code={Uri.EscapeDataString(courseCode)}&minutes_available={minutesAvailable}";
            _api.Get<AdaptiveNextResponse>(path, result =>
            {
                if (result.Success && result.Data?.Primary != null)
                {
                    onSuccess?.Invoke(result.Data);
                }
                else
                {
                    onError?.Invoke(result.Error ?? "Adaptive recommendation unavailable");
                }
            });
        }
    }
}
