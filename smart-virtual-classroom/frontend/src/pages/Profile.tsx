import { AvatarEmbed } from "@/components/avatar/AvatarEmbed";
import { useAppStore } from "@/store/useAppStore";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

export function Profile() {
  const user = useAppStore((s) => s.user);

  return (
    <div className="grid gap-6 p-4 md:grid-cols-2 md:p-6">
      <Card>
        <CardHeader>
          <CardTitle>Student Profile</CardTitle>
          <CardDescription>Manage your campus identity</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="flex items-center gap-4">
            <div className="flex h-16 w-16 items-center justify-center rounded-full bg-purple/30 text-xl font-bold text-purple-lt">
              {user?.name
                ?.split(" ")
                .map((n) => n[0])
                .join("")
                .slice(0, 2)
                .toUpperCase()}
            </div>
            <div>
              <h2 className="text-lg font-semibold">{user?.name}</h2>
              <p className="text-sm text-text-sec">{user?.email}</p>
            </div>
          </div>
          <div className="rounded-lg border border-border bg-bg-raised p-4 text-sm">
            <p><span className="text-text-muted">Student ID:</span> {user?.id}</p>
          </div>
        </CardContent>
      </Card>

      <div>
        <h2 className="mb-3 text-lg font-semibold">Avatar Customization</h2>
        <p className="mb-4 text-sm text-text-sec">
          Create your Ready Player Me avatar for the virtual campus
        </p>
        <AvatarEmbed avatarUrl={user?.avatarUrl} className="min-h-[520px]" />
      </div>
    </div>
  );
}

export default Profile;
