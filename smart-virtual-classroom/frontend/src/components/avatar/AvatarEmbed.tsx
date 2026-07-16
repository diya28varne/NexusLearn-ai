import { useEffect, useRef } from "react";
import { cn } from "@/lib/utils";

interface AvatarEmbedProps {
  avatarUrl?: string;
  className?: string;
}

export function AvatarEmbed({ avatarUrl, className }: AvatarEmbedProps) {
  const iframeRef = useRef<HTMLIFrameElement>(null);
  const subdomain = import.meta.env.VITE_RPM_SUBDOMAIN ?? "demo";

  const src =
    avatarUrl ??
    `https://${subdomain}.readyplayer.me/avatar?frameApi&bodyType=fullbody&quickStart=true`;

  useEffect(() => {
    const handler = (event: MessageEvent) => {
      if (event.origin.includes("readyplayer.me") && event.data?.source === "readyplayerme") {
        if (event.data.eventName === "v1.avatar.exported") {
          const url = event.data.data?.url as string | undefined;
          if (url) {
            localStorage.setItem("rpm_avatar_url", url);
          }
        }
      }
    };
    window.addEventListener("message", handler);
    return () => window.removeEventListener("message", handler);
  }, []);

  return (
    <div className={cn("overflow-hidden rounded-xl border border-border bg-bg-surface", className)}>
      <iframe
        ref={iframeRef}
        title="Ready Player Me Avatar"
        src={src}
        className="h-full min-h-[480px] w-full border-0"
        allow="camera *; microphone *; clipboard-write"
      />
    </div>
  );
}

export default AvatarEmbed;
