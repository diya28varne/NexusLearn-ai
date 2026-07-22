import type { ReactNode } from "react";
import { useEffect } from "react";
import { Navigate, Route, Routes, useLocation } from "react-router-dom";
import { AnimatePresence, motion } from "framer-motion";
import { useAppStore } from "@/store/useAppStore";
import { AppShell } from "@/components/layout/AppShell";
import Login from "@/pages/Login";
import Dashboard from "@/pages/Dashboard";
import Campus from "@/pages/Campus";
import Classroom from "@/pages/Classroom";
import Analytics from "@/pages/Analytics";
import Tutor from "@/pages/Tutor";
import Labs from "@/pages/Labs";
import LabsPage from "@/pages/LabsPage";
import Profile from "@/pages/Profile";
import Notes from "@/pages/Notes";
import MainTower from "@/pages/MainTower";

function ProtectedRoute({ children }: { children: ReactNode }) {
  const user = useAppStore((s) => s.user);
  if (!user) return <Navigate to="/login" replace />;
  return <>{children}</>;
}

function AnimatedRoutes() {
  const location = useLocation();

  return (
    <AnimatePresence mode="wait">
      <motion.div
        key={location.pathname}
        initial={{ opacity: 0, y: 8 }}
        animate={{ opacity: 1, y: 0 }}
        exit={{ opacity: 0, y: -8 }}
        transition={{ duration: 0.2, ease: "easeInOut" }}
        className="h-full"
      >
        <Routes location={location}>
          <Route path="/login" element={<Login />} />
          <Route
            element={
              <ProtectedRoute>
                <AppShell />
              </ProtectedRoute>
            }
          >
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/tower" element={<MainTower />} />
            <Route path="/campus" element={<Campus />} />
            <Route path="/classroom/:roomId" element={<Classroom />} />
            <Route path="/tutor" element={<Tutor />} />
            <Route path="/labs" element={<Labs />} />
            <Route path="/labs/:labType" element={<LabsPage />} />
            <Route path="/analytics" element={<Analytics />} />
            <Route path="/profile" element={<Profile />} />
            <Route path="/notes" element={<Notes />} />
          </Route>
          <Route path="/" element={<Navigate to="/dashboard" replace />} />
          <Route path="*" element={<Navigate to="/dashboard" replace />} />
        </Routes>
      </motion.div>
    </AnimatePresence>
  );
}

export function App() {
  const { darkMode } = useAppStore();

  useEffect(() => {
    document.documentElement.classList.toggle("dark", darkMode);
  }, [darkMode]);

  return <AnimatedRoutes />;
}

export default App;
