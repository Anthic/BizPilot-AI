export interface OrdersSummaryData {
  date?: string;
  start_date?: string;
  end_date?: string;
  order_count: number;
  total_revenue: number;
  currency: string;
}
export interface ProductItem {
  name: string;
  stock_qty: number;
  unit_cost: number;
}
export interface TopProductsData {
  products: ProductItem[];
  currency: string;
}
export interface RepeatCustomersData {
  repeat_customer_count: number;
}
export interface ProfitSummaryData {
  start_date: string;
  end_date: string;
  revenue: number;
  cost_of_goods: number;
  profit: number;
  margin_pct: number;
  order_count: number;
  currency: string;
}
export interface PaymentBreakdownItem {
  method: string;
  amount: number;
  share_pct: number;
}
export interface PaymentBreakdownData {
  start_date: string;
  end_date: string;
  total_collected: number;
  currency: string;
  breakdown: PaymentBreakdownItem[];
}

export type AgentDateResult = OrdersSummaryData | TopProductsData | RepeatCustomersData | ProfitSummaryData | PaymentBreakdownData

export interface ChatResponse {
    reply : string
    agent_used : string
    data ?: AgentDateResult
}
export interface UploadResponse {
  rows_processed: number;
  rows_failed: number;
  errors: string[];
}


export interface AuthState {
  businessId: string | null;
  businessName: string | null;
  currency: string;
  userEmail: string | null;
  isAuthenticated: boolean;
}
