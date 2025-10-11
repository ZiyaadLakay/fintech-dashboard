import React, { useState } from "react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "./ui/card";
import { Button } from "./ui/button";
import { Input } from "./ui/input";
import { Label } from "./ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "./ui/select";
import { toast } from "sonner";
import { DollarSign, Loader2 } from "lucide-react";
import { createPayout, processPayment } from "@/lib/api.ts";

interface CreatePayoutProps {
  onPayoutCreated: () => void;
}

export function CreatePayout({ onPayoutCreated }: CreatePayoutProps) {
  const [amount, setAmount] = useState("");
  const [currency, setCurrency] = useState("USD");
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!amount || parseFloat(amount) <= 0) {
      toast.error("Please enter a valid amount");
      return;
    }

    setIsSubmitting(true);

    try {
      // Step 1: Create the payout in the database
      const payout = await createPayout({
        amount: parseFloat(amount).toFixed(2),
        currency,
      });

      toast.success("Payout created!", {
        description: `${currency} ${parseFloat(amount).toFixed(2)} - Sending to payment provider...`,
      });

      // Step 2: Process the payment (send to payment provider)
      // This will trigger: provider accepts -> processes async -> sends webhooks -> status updates
      try {
        await processPayment(payout.id);
        
        toast.info("Payment processing", {
          description: "Your payment has been sent to the provider. Watch the history for real-time updates!",
        });

        // Clear form
        setAmount("");
        setCurrency("USD");
        
        // Notify parent to refresh data
        onPayoutCreated();
      } catch (processingError: any) {
        toast.error("Payment processing failed", {
          description: processingError.message || "Failed to process payment",
        });
      }
    } catch (error: any) {
      console.error("Error creating payout:", error);
      toast.error("Failed to create payout", {
        description: error.message || "Please try again",
      });
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="max-w-3xl w-full">
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <DollarSign className="w-5 h-5" />
            New Payout
          </CardTitle>
          <CardDescription>Create a new payout request</CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} className="space-y-6">
            <div className="space-y-2">
              <Label htmlFor="amount">Amount</Label>
              <Input
                id="amount"
                type="number"
                step="0.01"
                min="0"
                placeholder="0.00"
                value={amount}
                onChange={(e) => setAmount(e.target.value)}
                className="h-12"
                required
              />
            </div>

            <div className="space-y-2">
              <Label htmlFor="currency">Currency</Label>
              <Select value={currency} onValueChange={setCurrency}>
                <SelectTrigger id="currency" className="h-12">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="USD">USD - US Dollar</SelectItem>
                  <SelectItem value="EUR">EUR - Euro</SelectItem>
                  <SelectItem value="ZAR">ZAR - South African Rand</SelectItem>
                  <SelectItem value="GBP">GBP - British Pound</SelectItem>
                </SelectContent>
              </Select>
            </div>

            <Button
              type="submit"
              className="w-full h-12 bg-primary hover:bg-primary/90"
              disabled={isSubmitting}
            >
              {isSubmitting ? (
                <>
                  <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                  Processing...
                </>
              ) : (
                "Send Payout"
              )}
            </Button>
          </form>
        </CardContent>
      </Card>
    </div>
  );
}
