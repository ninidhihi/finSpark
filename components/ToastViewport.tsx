"use client";

import { useAppContext } from "@/components/AppContext";

export function ToastViewport() {
  const { toasts } = useAppContext();

  return (
    <div className="toast-viewport">
      {toasts.map((toast) => <div key={toast.id} className="toast-card">{toast.message}</div>)}
    </div>
  );
}
