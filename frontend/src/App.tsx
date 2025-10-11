import { Routes, Route, Navigate } from "react-router-dom";
import { LoginPage } from "@/components/LoginPage.tsx";
import { Dashboard } from "@/components/Dashboard.tsx";
import { AuthCallback } from "@/pages/AuthCallback.tsx";
import { Toaster } from "@/components/ui/sonner.tsx";
import { useAuth } from "@/contexts/AuthContext.tsx";
import { useState } from "react";

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const { isAuthenticated, isLoading } = useAuth();

  if (isLoading) {
    return (
      <div className="min-h-screen w-full flex items-center justify-center">
        <div className="text-center">
          <div className="inline-block h-8 w-8 animate-spin rounded-full border-4 border-solid border-current border-r-transparent mb-4"></div>
          <p className="text-lg">Loading...</p>
        </div>
      </div>
    );
  }

  if (!isAuthenticated) {
    return <Navigate to="/" replace />;
  }

  return <>{children}</>;
}

function DashboardPage() {
  const { user, logout } = useAuth();
  const [activeView, setActiveView] = useState<"dashboard" | "create" | "history">("dashboard");

  const handlePayoutCreated = () => {
    setActiveView("history");
  };

  return (
    <Dashboard
      activeView={activeView}
      onNavigate={setActiveView}
      onLogout={logout}
      user={{
        name: user?.name || "",
        email: user?.email || "",
        avatar: user?.profile_picture || `https://ui-avatars.com/api/?name=${encodeURIComponent(user?.name || "")}&background=random`,
      }}
      onPayoutCreated={handlePayoutCreated}
    />
  );
}

export default function App() {
  const { isAuthenticated, isLoading } = useAuth();

  // Show loading while checking auth
  if (isLoading) {
    return (
      <div className="min-h-screen w-full flex items-center justify-center">
        <div className="text-center">
          <div className="inline-block h-8 w-8 animate-spin rounded-full border-4 border-solid border-current border-r-transparent mb-4"></div>
          <p className="text-lg">Loading...</p>
        </div>
      </div>
    );
  }

  return (
    <>
      <Routes>
        <Route
          path="/"
          element={
            isAuthenticated ? <Navigate to="/dashboard" replace /> : <LoginPage />
          }
        />
        <Route path="/auth/callback" element={<AuthCallback />} />
        <Route
          path="/dashboard"
          element={
            <ProtectedRoute>
              <DashboardPage />
            </ProtectedRoute>
          }
        />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
      <Toaster />
    </>
  );
}
