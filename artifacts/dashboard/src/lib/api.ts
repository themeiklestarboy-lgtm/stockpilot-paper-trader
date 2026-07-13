/**
 * Typed client for the StockPilot AI backend (simulated paper trading only).
 *
 * The backend is a Python/FastAPI service reachable through the shared
 * proxy at the "/api" path prefix - never call it via localhost or a
 * hardcoded host. All data returned here describes a SIMULATED account:
 * no real brokerage, no real orders, no real money.
 */

const API_BASE = '/api';

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...init,
  });
  if (!response.ok) {
    const text = await response.text().catch(() => '');
    throw new Error(`API error ${response.status} on ${path}: ${text}`);
  }
  return response.json() as Promise<T>;
}

export type SignalAction = 'BUY' | 'SELL' | 'HOLD';
export type Sentiment = 'positive' | 'neutral' | 'negative';
export type OrderSide = 'BUY' | 'SELL';

export interface DataFreshness {
  market_data_updated_at: string | null;
  news_updated_at: string | null;
  signals_updated_at: string | null;
}

export interface StrategyPerformance {
  strategy_name: string;
  total_signals_generated: number;
  resolved_signals: number;
  historical_accuracy: number | null;
  win_rate: number | null;
  disclaimer: string;
}

export interface Status {
  app_name: string;
  is_paper_trading: boolean;
  broker_connected: boolean;
  broker_name: string;
  automation_running: boolean;
  emergency_stop_active: boolean;
  monitored_symbols: string[];
  data_freshness: DataFreshness;
  strategy_performance: StrategyPerformance;
  server_time: string;
  disclaimer: string;
}

export interface Account {
  is_paper: boolean;
  currency: string;
  starting_balance: number;
  cash: number;
  buying_power: number;
  positions_market_value: number;
  equity: number;
  total_pnl: number;
  total_pnl_pct: number;
}

export interface Position {
  symbol: string;
  quantity: number;
  avg_entry_price: number;
  current_price: number;
  market_value: number;
  unrealized_pnl: number;
  unrealized_pnl_pct: number;
}

export interface Order {
  id: number;
  symbol: string;
  side: OrderSide;
  quantity: number;
  price: number;
  order_type: 'market';
  status: 'filled' | 'rejected';
  is_paper: boolean;
  created_at: string;
  reason: string | null;
}

export interface Signal {
  id: number;
  symbol: string;
  action: SignalAction;
  confidence: number;
  historical_accuracy: number | null;
  rationale: string;
  price_at_signal: number;
  generated_at: string;
  resolved: boolean;
  resolved_correct: boolean | null;
}

export interface NewsItem {
  id: number;
  symbol: string;
  headline: string;
  summary: string;
  source: string;
  sentiment: Sentiment;
  sentiment_score: number;
  published_at: string;
}

export interface AutomationAction {
  automation_running: boolean;
  emergency_stop_active: boolean;
  message: string;
}

export interface EmergencyStopResult {
  automation_running: boolean;
  emergency_stop_active: boolean;
  open_orders_cancelled: number;
  message: string;
}

export const api = {
  getHealth: () => request<{ status: 'ok' }>('/health'),
  getStatus: () => request<Status>('/status'),
  getAccount: () => request<Account>('/account'),
  getPositions: () => request<Position[]>('/positions'),
  getOrders: (limit = 25) => request<Order[]>(`/orders?limit=${limit}`),
  getSignals: (limit = 25) => request<Signal[]>(`/signals?limit=${limit}`),
  getNews: (limit = 25) => request<NewsItem[]>(`/news?limit=${limit}`),
  startAutomation: () =>
    request<AutomationAction>('/automation/start', { method: 'POST' }),
  stopAutomation: () =>
    request<AutomationAction>('/automation/stop', { method: 'POST' }),
  emergencyStop: () =>
    request<EmergencyStopResult>('/emergency-stop', { method: 'POST' }),
};
