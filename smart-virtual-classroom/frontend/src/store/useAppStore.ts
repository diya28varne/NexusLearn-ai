import { create } from "zustand";
import { persist } from "zustand/middleware";
import type { CourseCode } from "@/lib/constants";
import type { ChatMessage } from "@/types";

interface AuthUser {
  id: string;
  name: string;
  email: string;
  avatarUrl?: string;
}

interface AppState {
  user: AuthUser | null;
  subject: string;
  courseCode: CourseCode;
  darkMode: boolean;
  voiceOutput: boolean;
  chatHistory: Record<string, ChatMessage[]>;
  setUser: (user: AuthUser | null) => void;
  setSubject: (subject: string) => void;
  setCourseCode: (code: CourseCode) => void;
  toggleDarkMode: () => void;
  setVoiceOutput: (v: boolean) => void;
  addMessage: (subject: string, msg: ChatMessage) => void;
  setMessages: (subject: string, msgs: ChatMessage[]) => void;
  logout: () => void;
}

export const useAppStore = create<AppState>()(
  persist(
    (set, get) => ({
      user: null,
      subject: "Data Structures",
      courseCode: "CS301",
      darkMode: true,
      voiceOutput: false,
      chatHistory: {},
      setUser: (user) => set({ user }),
      setSubject: (subject) => set({ subject }),
      setCourseCode: (courseCode) => set({ courseCode }),
      toggleDarkMode: () => set({ darkMode: !get().darkMode }),
      setVoiceOutput: (voiceOutput) => set({ voiceOutput }),
      addMessage: (subject, msg) => {
        const hist = { ...get().chatHistory };
        const list = [...(hist[subject] ?? []), msg].slice(-50);
        hist[subject] = list;
        set({ chatHistory: hist });
      },
      setMessages: (subject, msgs) =>
        set({ chatHistory: { ...get().chatHistory, [subject]: msgs.slice(-50) } }),
      logout: () => {
        localStorage.removeItem("vc_token");
        set({ user: null });
      },
    }),
    {
      name: "virtualcampus-store",
      partialize: (s) => ({
        darkMode: s.darkMode,
        chatHistory: s.chatHistory,
        subject: s.subject,
        courseCode: s.courseCode,
      }),
    },
  ),
);
