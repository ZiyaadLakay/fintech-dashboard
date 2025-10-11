/**
 * API utilities for payout operations
 */

import { apiClient } from './auth';

export interface Payout {
  id: string;
  user_id: string;
  amount: string;
  currency: string;
  status: 'pending' | 'processing' | 'completed' | 'failed';
  provider_txn_id: string | null;
  created_at: string;
  updated_at: string;
}

export interface CreatePayoutRequest {
  amount: string;
  currency: string;
}

export interface PayoutStats {
  total_amount: number;
  pending_count: number;
  processing_count: number;
  completed_count: number;
  failed_count: number;
  completed_this_month: number;
}

/**
 * Create a new payout
 */
export async function createPayout(data: CreatePayoutRequest): Promise<Payout> {
  return apiClient.post('/payouts', data);
}

/**
 * Get all payouts for the authenticated user
 */
export async function getPayouts(page: number = 1, pageSize: number = 100): Promise<Payout[]> {
  return apiClient.get(`/payouts?page=${page}&page_size=${pageSize}`);
}

/**
 * Get a specific payout by ID
 */
export async function getPayout(payoutId: string): Promise<Payout> {
  return apiClient.get(`/payouts/${payoutId}`);
}

/**
 * Process a payout by sending it to the payment provider
 * This triggers: send to provider -> provider processes -> webhook callbacks -> status updates
 */
export async function processPayment(payoutId: string): Promise<any> {
  return apiClient.post(`/payouts/${payoutId}/process`, {});
}

/**
 * Calculate stats from payouts
 */
export function calculatePayoutStats(payouts: Payout[]): PayoutStats {
  const now = new Date();
  const currentMonth = now.getMonth();
  const currentYear = now.getFullYear();

  const stats: PayoutStats = {
    total_amount: 0,
    pending_count: 0,
    processing_count: 0,
    completed_count: 0,
    failed_count: 0,
    completed_this_month: 0,
  };

  payouts.forEach((payout) => {
    const amount = parseFloat(payout.amount);
    
    // Only count completed payouts in total amount
    if (payout.status === 'completed') {
      stats.total_amount += amount;
    }

    // Count by status
    switch (payout.status) {
      case 'pending':
        stats.pending_count++;
        break;
      case 'processing':
        stats.processing_count++;
        break;
      case 'completed':
        stats.completed_count++;
        
        // Check if completed this month
        const payoutDate = new Date(payout.updated_at);
        if (payoutDate.getMonth() === currentMonth && payoutDate.getFullYear() === currentYear) {
          stats.completed_this_month++;
        }
        break;
      case 'failed':
        stats.failed_count++;
        break;
    }
  });

  return stats;
}

