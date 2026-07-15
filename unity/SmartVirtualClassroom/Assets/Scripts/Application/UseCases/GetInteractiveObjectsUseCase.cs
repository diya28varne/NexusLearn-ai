using System;
using SmartVirtualClassroom.Core.Interfaces;
using SmartVirtualClassroom.Domain.Models;

namespace SmartVirtualClassroom.Application.UseCases
{
    public sealed class GetInteractiveObjectsUseCase
    {
        private readonly IApiClient _api;

        public GetInteractiveObjectsUseCase(IApiClient api)
        {
            _api = api;
        }

        public void Execute(string courseCode, string sceneId, Action<InteractiveObjectListResponse> onSuccess, Action<string> onError)
        {
            _api.Get<InteractiveObjectListResponse>(
                $"/objects?course_code={courseCode}&scene_id={sceneId}",
                result =>
                {
                    if (result.Success) onSuccess?.Invoke(result.Data);
                    else onError?.Invoke(result.Error);
                });
        }
    }
}
