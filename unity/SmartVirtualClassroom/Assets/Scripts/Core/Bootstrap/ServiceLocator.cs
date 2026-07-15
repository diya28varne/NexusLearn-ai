using System;
using System.Collections.Generic;
using SmartVirtualClassroom.Core.Interfaces;

namespace SmartVirtualClassroom.Core.Bootstrap
{
    /// <summary>Simple service locator for runtime dependency injection.</summary>
    public static class ServiceLocator
    {
        private static readonly Dictionary<Type, object> Services = new();

        public static void Register<T>(T service) where T : class
        {
            Services[typeof(T)] = service;
        }

        public static T Get<T>() where T : class
        {
            if (Services.TryGetValue(typeof(T), out var service))
            {
                return (T)service;
            }

            throw new InvalidOperationException($"Service not registered: {typeof(T).Name}");
        }

        public static bool TryGet<T>(out T service) where T : class
        {
            if (Services.TryGetValue(typeof(T), out var obj))
            {
                service = (T)obj;
                return true;
            }

            service = null;
            return false;
        }

        public static void Clear() => Services.Clear();
    }

    /// <summary>Application-wide event bus for decoupled communication.</summary>
    public sealed class EventBus : IEventBus
    {
        private readonly Dictionary<Type, Delegate> _handlers = new();

        public void Publish<T>(T eventData) where T : struct
        {
            if (_handlers.TryGetValue(typeof(T), out var del))
            {
                ((Action<T>)del)?.Invoke(eventData);
            }
        }

        public void Subscribe<T>(Action<T> handler) where T : struct
        {
            if (_handlers.TryGetValue(typeof(T), out var existing))
            {
                _handlers[typeof(T)] = Delegate.Combine(existing, handler);
            }
            else
            {
                _handlers[typeof(T)] = handler;
            }
        }

        public void Unsubscribe<T>(Action<T> handler) where T : struct
        {
            if (_handlers.TryGetValue(typeof(T), out var existing))
            {
                var combined = Delegate.Remove(existing, handler);
                if (combined == null)
                {
                    _handlers.Remove(typeof(T));
                }
                else
                {
                    _handlers[typeof(T)] = combined;
                }
            }
        }
    }
}
