using System;
using SmartVirtualClassroom.Core.Interfaces;
using SmartVirtualClassroom.Domain.Models;

namespace SmartVirtualClassroom.Application.UseCases
{
    public sealed class GetMediaListUseCase
    {
        private readonly IApiClient _api;

        public GetMediaListUseCase(IApiClient api)
        {
            _api = api;
        }

        public void Execute(string courseCode, string lessonId, Action<MediaListResponse> onSuccess, Action<string> onError)
        {
            var path = string.IsNullOrEmpty(lessonId)
                ? $"/media?course_code={courseCode}"
                : $"/media?course_code={courseCode}&lesson_id={lessonId}";

            _api.Get<MediaListResponse>(path, result =>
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
