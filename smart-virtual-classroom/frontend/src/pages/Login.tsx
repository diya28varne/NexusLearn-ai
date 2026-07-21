import { useState } from "react";
import { Navigate, useNavigate } from "react-router-dom";
import { toast } from "sonner";
import { Mail, Chrome, Code2 } from "lucide-react";
import { loginWithGoogle, loginWithEmail, devLogin } from "@/lib/firebase";
import { apiFetch } from "@/lib/api";
import { useAppStore } from "@/store/useAppStore";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import type { Student } from "@/types";

interface AuthResponse {
  valid: boolean;
  student: Student;
  token: string;
}

export function Login() {
  const navigate = useNavigate();
  const user = useAppStore((s) => s.user);
  const setUser = useAppStore((s) => s.setUser);
  const [email, setEmail] = useState("diyavarne28@gmail.com");
  const [password, setPassword] = useState("Diya@28");
  const [loading, setLoading] = useState<string | null>(null);
  const [register, setRegister] = useState(false);

  if (user) return <Navigate to="/dashboard" replace />;

  const verifyAndEnter = async (token: string) => {
    const res = await apiFetch<AuthResponse>("/api/auth/verify", {
      method: "POST",
      body: JSON.stringify({ idToken: token }),
    });
    if (res.valid) {
      localStorage.setItem("vc_token", res.token);
      setUser({
        id: res.student.id,
        name: res.student.name,
        email: res.student.email,
        avatarUrl: res.student.avatarUrl ?? undefined,
      });
      navigate("/dashboard");
    }
  };

  const handleGoogle = async () => {
    setLoading("google");
    try {
      const user = await loginWithGoogle();
      await verifyAndEnter(await user.getIdToken());
    } catch (err) {
      toast.error(err instanceof Error ? err.message : "Google login failed");
    } finally {
      setLoading(null);
    }
  };

  const handleEmail = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading("email");
    try {
      const result = await loginWithEmail(email, password, register);
      const token =
        typeof result === "string" ? result : await result.getIdToken();
      await verifyAndEnter(token);
    } catch (err) {
      toast.error(err instanceof Error ? err.message : "Email login failed");
    } finally {
      setLoading(null);
    }
  };

  const handleDev = async () => {
    setLoading("dev");
    try {
      devLogin();
      await verifyAndEnter("dev-token");
    } catch (err) {
      toast.error(err instanceof Error ? err.message : "Dev login failed");
    } finally {
      setLoading(null);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-bg-deep p-4">
      <div className="absolute inset-0 overflow-hidden">
        <div className="absolute -left-32 -top-32 h-96 w-96 rounded-full bg-purple/10 blur-3xl" />
        <div className="absolute -bottom-32 -right-32 h-96 w-96 rounded-full bg-teal/10 blur-3xl" />
      </div>

      <Card className="relative z-10 w-full max-w-md glow-purple">
        <CardHeader className="text-center">
          <div className="mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-full bg-gradient-to-br from-purple to-purple/60 text-2xl font-bold text-white glow-purple">
            V
          </div>
          <CardTitle className="text-2xl">VirtualCampus AI</CardTitle>
          <CardDescription>Sign in to enter the virtual campus</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <Button
            className="w-full"
            variant="secondary"
            onClick={handleGoogle}
            disabled={!!loading}
          >
            <Chrome className="h-4 w-4" />
            {loading === "google" ? "Signing in…" : "Continue with Google"}
          </Button>

          <div className="relative">
            <div className="absolute inset-0 flex items-center">
              <span className="w-full border-t border-border" />
            </div>
            <div className="relative flex justify-center text-xs uppercase">
              <span className="bg-bg-surface px-2 text-text-muted">or email</span>
            </div>
          </div>

          <form onSubmit={handleEmail} className="space-y-3">
            <Input
              type="email"
              placeholder="Email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
            <Input
              type="password"
              placeholder="Password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
            <Button type="submit" className="w-full" disabled={!!loading}>
              <Mail className="h-4 w-4" />
              {loading === "email"
                ? "Signing in…"
                : register
                  ? "Create account"
                  : "Sign in with Email"}
            </Button>
          </form>

          <button
            type="button"
            className="w-full text-center text-sm text-text-sec hover:text-purple-lt"
            onClick={() => setRegister(!register)}
          >
            {register ? "Already have an account? Sign in" : "Need an account? Register"}
          </button>

          <div className="relative">
            <div className="absolute inset-0 flex items-center">
              <span className="w-full border-t border-border" />
            </div>
            <div className="relative flex justify-center text-xs uppercase">
              <span className="bg-bg-surface px-2 text-text-muted">dev</span>
            </div>
          </div>

          <Button variant="outline" className="w-full" onClick={handleDev} disabled={!!loading}>
            <Code2 className="h-4 w-4" />
            {loading === "dev" ? "Entering…" : "Dev Login (no Firebase)"}
          </Button>
        </CardContent>
      </Card>
    </div>
  );
}

export default Login;
