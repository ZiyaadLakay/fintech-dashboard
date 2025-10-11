import { useState } from "react";
import { LoginPage } from "./components/LoginPage";
import { Dashboard } from "./components/Dashboard";
import { Toaster } from "./components/ui/sonner";

export default function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [activeView, setActiveView] = useState<"dashboard" | "create" | "history">("dashboard");
  const [user, setUser] = useState({
    name: "Sarah Johnson",
    email: "sarah.johnson@example.com",
    avatar: "https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=400&h=400&fit=crop",
  });

  const handleLogin = (provider: "google" | "github") => {
    // Simulate OAuth login
    if (provider === "google") {
      setUser({
        name: "Sarah Johnson",
        email: "sarah.johnson@gmail.com",
        avatar: "https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=400&h=400&fit=crop",
      });
    } else {
      setUser({
        name: "Alex Chen",
        email: "alexchen@users.github.com",
        avatar: "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=400&h=400&fit=crop",
      });
    }
    setIsAuthenticated(true);
    setActiveView("dashboard");
  };

  const handleLogout = () => {
    setIsAuthenticated(false);
    setActiveView("dashboard");
  };

  const handlePayoutCreated = () => {
    // Navigate to history after creating a payout
    setActiveView("history");
  };

  if (!isAuthenticated) {
    return (
      <>
        <LoginPage onLogin={handleLogin} />
        <Toaster />
      </>
    );
  }

  return (
    <>
      <Dashboard
        activeView={activeView}
        onNavigate={setActiveView}
        onLogout={handleLogout}
        user={user}
        onPayoutCreated={handlePayoutCreated}
      />
      <Toaster />
    </>
  );
}
