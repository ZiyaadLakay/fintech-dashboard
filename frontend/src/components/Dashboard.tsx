import React, { useState, useEffect } from "react";
import { Sidebar } from "./Sidebar";
import { CreatePayout } from "./CreatePayout";
import { PayoutHistory } from "./PayoutHistory";
import { Card, CardContent } from "./ui/card";
import { Bell, TrendingUp, DollarSign, Clock, CheckCircle } from "lucide-react";
import { getPayouts, calculatePayoutStats, type PayoutStats } from "@/lib/api.ts";

interface DashboardProps {
  activeView: "dashboard" | "create" | "history";
  onNavigate: (view: "dashboard" | "create" | "history") => void;
  onLogout: () => void;
  user: {
    name: string;
    email: string;
    avatar: string;
  };
  onPayoutCreated: () => void;
}

export function Dashboard({
  activeView,
  onNavigate,
  onLogout,
  user,
  onPayoutCreated,
}: DashboardProps) {
  const firstName = user.name.split(" ")[0];
  const [stats, setStats] = useState<PayoutStats>({
    total_amount: 0,
    pending_count: 0,
    processing_count: 0,
    completed_count: 0,
    failed_count: 0,
    completed_this_month: 0,
  });
  const [isLoadingStats, setIsLoadingStats] = useState(true);

  // Fetch payouts and calculate stats
  const fetchStats = async () => {
    try {
      const payouts = await getPayouts();
      const calculatedStats = calculatePayoutStats(payouts);
      setStats(calculatedStats);
    } catch (error) {
      console.error("Error fetching stats:", error);
    } finally {
      setIsLoadingStats(false);
    }
  };

  // Fetch stats on mount and when a payout is created
  useEffect(() => {
    fetchStats();
    
    // Poll for updates every 5 seconds
    const interval = setInterval(fetchStats, 5000);
    
    return () => clearInterval(interval);
  }, []);

  // Refetch when payout is created
  const handlePayoutCreated = () => {
    fetchStats();
    onPayoutCreated();
  };

  return (
    <div className="flex h-screen bg-background">
      <Sidebar
        activeView={activeView}
        onNavigate={onNavigate}
        onLogout={onLogout}
        user={user}
      />

      {/* Main Content */}
      <div className="flex-1 overflow-auto">
        {/* Header */}
        <div className="border-b bg-card sticky top-0 z-10">
          <div className="px-8 py-4 flex items-center justify-between">
            <div>
              <h2>Welcome, {firstName}</h2>
              <p className="text-sm text-muted-foreground">
                {activeView === "dashboard" && "Here's an overview of your payouts"}
                {activeView === "create" && "Create a new payout request"}
                {activeView === "history" && "View all your payout transactions"}
              </p>
            </div>
            <button className="relative p-2 hover:bg-muted rounded-lg transition-colors">
              <Bell className="w-5 h-5" />
              <span className="absolute top-1.5 right-1.5 w-2 h-2 bg-destructive rounded-full" />
            </button>
          </div>
        </div>

        {/* Content */}
        <div className="p-8">
          {activeView === "dashboard" && (
            <div className="space-y-6">
              {/* Stats Cards */}
              <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                <Card>
                  <CardContent className="pt-6">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm text-muted-foreground">Total Payouts</p>
                        {isLoadingStats ? (
                          <div className="h-8 w-32 bg-muted animate-pulse rounded mt-1" />
                        ) : (
                          <>
                            <h3 className="text-2xl mt-1">
                              ${stats.total_amount.toLocaleString('en-US', {
                                minimumFractionDigits: 2,
                                maximumFractionDigits: 2,
                              })}
                            </h3>
                            <p className="text-xs text-muted-foreground mt-1">
                              {stats.completed_count} completed
                            </p>
                          </>
                        )}
                      </div>
                      <div className="w-12 h-12 bg-primary/10 rounded-xl flex items-center justify-center">
                        <DollarSign className="w-6 h-6 text-primary" />
                      </div>
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardContent className="pt-6">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm text-muted-foreground">Pending</p>
                        {isLoadingStats ? (
                          <div className="h-8 w-16 bg-muted animate-pulse rounded mt-1" />
                        ) : (
                          <>
                            <h3 className="text-2xl mt-1">
                              {stats.pending_count + stats.processing_count}
                            </h3>
                            <p className="text-xs text-muted-foreground mt-1">
                              {stats.processing_count > 0 
                                ? `${stats.processing_count} processing` 
                                : 'Awaiting processing'}
                            </p>
                          </>
                        )}
                      </div>
                      <div className="w-12 h-12 bg-warning/10 rounded-xl flex items-center justify-center">
                        <Clock className="w-6 h-6 text-warning" />
                      </div>
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardContent className="pt-6">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm text-muted-foreground">Completed</p>
                        {isLoadingStats ? (
                          <div className="h-8 w-16 bg-muted animate-pulse rounded mt-1" />
                        ) : (
                          <>
                            <h3 className="text-2xl mt-1">{stats.completed_this_month}</h3>
                            <p className="text-xs text-muted-foreground mt-1">
                              This month
                            </p>
                          </>
                        )}
                      </div>
                      <div className="w-12 h-12 bg-success/10 rounded-xl flex items-center justify-center">
                        <CheckCircle className="w-6 h-6 text-success" />
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </div>

              {/* Recent Payouts */}
              <div>
                <div className="flex items-center justify-between mb-4">
                  <h3>Recent Payouts</h3>
                  <button
                    onClick={() => onNavigate("history")}
                    className="text-sm text-primary hover:underline"
                  >
                    View all
                  </button>
                </div>
                <PayoutHistory />
              </div>
            </div>
          )}

          {activeView === "create" && (
            <div className="flex justify-center">
              <CreatePayout onPayoutCreated={handlePayoutCreated} />
            </div>
          )}

          {activeView === "history" && <PayoutHistory />}
        </div>
      </div>
    </div>
  );
}
