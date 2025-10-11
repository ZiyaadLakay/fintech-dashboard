import { useState } from "react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "./ui/card";
import { Input } from "./ui/input";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "./ui/table";
import { Button } from "./ui/button";
import { StatusBadge } from "./StatusBadge";
import { Search, ChevronLeft, ChevronRight, Clock } from "lucide-react";

interface Payout {
  id: string;
  amount: number;
  currency: string;
  status: "pending" | "processing" | "completed" | "failed";
  createdDate: string;
}

// Mock data
const mockPayouts: Payout[] = [
  {
    id: "PAY-2025-001",
    amount: 1250.0,
    currency: "USD",
    status: "completed",
    createdDate: "2025-10-10",
  },
  {
    id: "PAY-2025-002",
    amount: 850.5,
    currency: "EUR",
    status: "processing",
    createdDate: "2025-10-09",
  },
  {
    id: "PAY-2025-003",
    amount: 2100.0,
    currency: "GBP",
    status: "pending",
    createdDate: "2025-10-09",
  },
  {
    id: "PAY-2025-004",
    amount: 500.0,
    currency: "USD",
    status: "failed",
    createdDate: "2025-10-08",
  },
  {
    id: "PAY-2025-005",
    amount: 3250.75,
    currency: "ZAR",
    status: "completed",
    createdDate: "2025-10-07",
  },
  {
    id: "PAY-2025-006",
    amount: 1800.0,
    currency: "USD",
    status: "completed",
    createdDate: "2025-10-06",
  },
  {
    id: "PAY-2025-007",
    amount: 950.25,
    currency: "EUR",
    status: "processing",
    createdDate: "2025-10-05",
  },
];

export function PayoutHistory() {
  const [searchTerm, setSearchTerm] = useState("");
  const [currentPage, setCurrentPage] = useState(1);
  const itemsPerPage = 5;

  // Filter payouts based on search
  const filteredPayouts = mockPayouts.filter(
    (payout) =>
      payout.id.toLowerCase().includes(searchTerm.toLowerCase()) ||
      payout.currency.toLowerCase().includes(searchTerm.toLowerCase()) ||
      payout.status.toLowerCase().includes(searchTerm.toLowerCase())
  );

  // Pagination
  const totalPages = Math.ceil(filteredPayouts.length / itemsPerPage);
  const startIndex = (currentPage - 1) * itemsPerPage;
  const endIndex = startIndex + itemsPerPage;
  const currentPayouts = filteredPayouts.slice(startIndex, endIndex);

  // Empty state
  if (mockPayouts.length === 0) {
    return (
      <Card>
        <CardContent className="py-16">
          <div className="flex flex-col items-center justify-center text-center space-y-4">
            <div className="w-16 h-16 bg-muted rounded-full flex items-center justify-center">
              <Clock className="w-8 h-8 text-muted-foreground" />
            </div>
            <div>
              <h3>No payouts yet</h3>
              <p className="text-sm text-muted-foreground">
                Create your first payout to get started
              </p>
            </div>
          </div>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card>
      <CardHeader>
        <div className="flex items-center justify-between">
          <div>
            <CardTitle>Payout History</CardTitle>
            <CardDescription>View and manage your payout requests</CardDescription>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-2 h-2 bg-success rounded-full animate-pulse" />
            <span className="text-xs text-muted-foreground">Live</span>
          </div>
        </div>
      </CardHeader>
      <CardContent className="space-y-4">
        {/* Search */}
        <div className="relative">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
          <Input
            placeholder="Search by ID, currency, or status..."
            value={searchTerm}
            onChange={(e) => {
              setSearchTerm(e.target.value);
              setCurrentPage(1);
            }}
            className="pl-10 h-11"
          />
        </div>

        {/* Table */}
        <div className="border rounded-xl overflow-hidden">
          <Table>
            <TableHeader>
              <TableRow className="bg-muted/50">
                <TableHead>Payout ID</TableHead>
                <TableHead>Amount</TableHead>
                <TableHead>Currency</TableHead>
                <TableHead>Status</TableHead>
                <TableHead>Created Date</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {currentPayouts.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={5} className="text-center py-8 text-muted-foreground">
                    No payouts found
                  </TableCell>
                </TableRow>
              ) : (
                currentPayouts.map((payout) => (
                  <TableRow key={payout.id}>
                    <TableCell className="font-mono text-sm">{payout.id}</TableCell>
                    <TableCell>
                      {payout.amount.toLocaleString("en-US", {
                        minimumFractionDigits: 2,
                        maximumFractionDigits: 2,
                      })}
                    </TableCell>
                    <TableCell>{payout.currency}</TableCell>
                    <TableCell>
                      <StatusBadge status={payout.status} />
                    </TableCell>
                    <TableCell className="text-muted-foreground">
                      {new Date(payout.createdDate).toLocaleDateString("en-US", {
                        year: "numeric",
                        month: "short",
                        day: "numeric",
                      })}
                    </TableCell>
                  </TableRow>
                ))
              )}
            </TableBody>
          </Table>
        </div>

        {/* Pagination */}
        {totalPages > 1 && (
          <div className="flex items-center justify-between">
            <p className="text-sm text-muted-foreground">
              Showing {startIndex + 1}-{Math.min(endIndex, filteredPayouts.length)} of{" "}
              {filteredPayouts.length} payouts
            </p>
            <div className="flex items-center gap-2">
              <Button
                variant="outline"
                size="sm"
                onClick={() => setCurrentPage((p) => Math.max(1, p - 1))}
                disabled={currentPage === 1}
              >
                <ChevronLeft className="w-4 h-4" />
              </Button>
              <span className="text-sm">
                Page {currentPage} of {totalPages}
              </span>
              <Button
                variant="outline"
                size="sm"
                onClick={() => setCurrentPage((p) => Math.min(totalPages, p + 1))}
                disabled={currentPage === totalPages}
              >
                <ChevronRight className="w-4 h-4" />
              </Button>
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
