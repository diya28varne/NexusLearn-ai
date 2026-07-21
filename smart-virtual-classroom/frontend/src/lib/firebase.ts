import { initializeApp } from "firebase/app";
import { getAuth, GoogleAuthProvider, signInWithPopup, signInWithEmailAndPassword, createUserWithEmailAndPassword } from "firebase/auth";
import { isFirebaseConfigured, loginWithEmailLocal } from "@/lib/api";

const firebaseConfig = {
  apiKey: import.meta.env.VITE_FIREBASE_API_KEY ?? "demo",
  authDomain: import.meta.env.VITE_FIREBASE_AUTH_DOMAIN ?? "demo.firebaseapp.com",
  projectId: import.meta.env.VITE_FIREBASE_PROJECT_ID ?? "demo",
};

const app = initializeApp(firebaseConfig);
export const auth = getAuth(app);
export const googleProvider = new GoogleAuthProvider();

export async function loginWithGoogle() {
  const result = await signInWithPopup(auth, googleProvider);
  const token = await result.user.getIdToken();
  localStorage.setItem("vc_token", token);
  return result.user;
}

export async function loginWithEmail(email: string, password: string, register = false) {
  if (!isFirebaseConfigured()) {
    if (register) {
      throw new Error("Registration requires Firebase. Use Sign in with your existing account.");
    }
    return loginWithEmailLocal(email, password);
  }
  const fn = register ? createUserWithEmailAndPassword : signInWithEmailAndPassword;
  const result = await fn(auth, email, password);
  const token = await result.user.getIdToken();
  localStorage.setItem("vc_token", token);
  return result.user;
}

export function devLogin() {
  localStorage.setItem("vc_token", "dev-token");
  localStorage.setItem("vc_user", JSON.stringify({ id: "dev-student", name: "Alex Student", email: "alex@campus.dev" }));
}
