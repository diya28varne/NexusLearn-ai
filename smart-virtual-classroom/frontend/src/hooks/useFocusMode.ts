import { useCallback, useEffect, useState } from "react";

const INACTIVITY_MS = 10 * 60 * 1000;

interface UseFocusModeReturn {
  inactive: boolean;
  dismiss: () => void;
  resetActivity: () => void;
}

export function useFocusMode(): UseFocusModeReturn {
  const [inactive, setInactive] = useState(false);
  const [lastActivity, setLastActivity] = useState(Date.now());

  const resetActivity = useCallback(() => {
    setLastActivity(Date.now());
    setInactive(false);
  }, []);

  const dismiss = useCallback(() => {
    resetActivity();
  }, [resetActivity]);

  useEffect(() => {
    const events = ["mousemove", "keydown", "click", "scroll", "touchstart"] as const;
    const handler = () => resetActivity();
    events.forEach((e) => window.addEventListener(e, handler, { passive: true }));
    return () => events.forEach((e) => window.removeEventListener(e, handler));
  }, [resetActivity]);

  useEffect(() => {
    const interval = window.setInterval(() => {
      if (Date.now() - lastActivity >= INACTIVITY_MS) {
        setInactive(true);
      }
    }, 5000);
    return () => clearInterval(interval);
  }, [lastActivity]);

  return { inactive, dismiss, resetActivity };
}

export default useFocusMode;
