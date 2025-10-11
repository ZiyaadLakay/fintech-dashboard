import { Sidebar } from "./Sidebar";
import { CreatePayout } from "./CreatePayout";
import { PayoutHistory } from "./PayoutHistory";
import { Card, CardContent } from "./ui/card";
import { Bell, TrendingUp, DollarSign, Clock, CheckCircle } from "lucide-react";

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
                        <h3 className="text-2xl mt-1">$12,450.50</h3>
                        <p className="text-xs text-success mt-1 flex items-center gap-1">
                          <TrendingUp className="w-3 h-3" />
                          +12% from last month
                        </p>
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
                        <h3 className="text-2xl mt-1">3</h3>
                        <p className="text-xs text-muted-foreground mt-1">
                          Awaiting processing
                        </p>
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
                        <h3 className="text-2xl mt-1">18</h3>
                        <p className="text-xs text-muted-foreground mt-1">
                          This month
                        </p>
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
              <CreatePayout onPayoutCreated={onPayoutCreated} />
            </div>
          )}

          {activeView === "history" && <PayoutHistory />}
        </div>
      </div>
    </div>
  );
}
