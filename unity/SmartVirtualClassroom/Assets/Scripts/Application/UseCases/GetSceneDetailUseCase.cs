using System;
using SmartVirtualClassroom.Core.Interfaces;
using SmartVirtualClassroom.Domain.Models;

namespace SmartVirtualClassroom.Application.UseCases
{
    /// <summary>Fetches scene booking status before portal entry.</summary>
    public sealed class GetSceneDetailUseCase
    {
        private readonly IApiClient _api;

        public GetSceneDetailUseCase(IApiClient api)
        {
            _api = api;
        }

        public void Execute(string courseCode, string sceneId, Action<SceneDetail> onSuccess, Action<string> onError)
        {
            _api.Get<SceneDetail>($"/courses/{courseCode}/scenes/{sceneId}", result =>
            {
                if (result.Success)
                {
                    onSuccess?.Invoke(result.Data);
                }
                else
                {
                    onError?.Invoke(result.Error);
                }
            });
        }
    }
}
