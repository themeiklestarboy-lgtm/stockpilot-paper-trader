import { useStatus } from "@/hooks/use-stockpilot";
import { ShieldAlert, AlertTriangle, RefreshCcw } from "lucide-react";
import { formatTime } from "@/lib/utils";

export function SystemFooter() {
  const { data: status } = useStatus();

  if (!status) return null;

  return (
    <footer className="mt-8 border-t border-border bg-card/50 px-6 py-4 text-xs font-mono text-muted-foreground space-y-4">
      <div className="flex items-start gap-2">
        <ShieldAlert className="h-4 w-4 shrink-0 text-warning mt-0.5" />
        <p className="leading-relaxed opacity-80">
          <strong className="text-foreground">COMPLIANCE NOTICE:</strong> {status.disclaimer}
        </p>
      </div>

      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        
        {/* Data Freshness */}
        <div className="flex items-center gap-3 opacity-60">
          <div className="flex items-center gap-1.5">
            <RefreshCcw className="h-3 w-3" />
            <span>MKT: {formatTime(status.data_freshness.market_data_updated_at)}</span>
          </div>
          <div className="flex items-center gap-1.5">
            <RefreshCcw className="h-3 w-3" />
            <span>SIG: {formatTime(status.data_freshness.signals_updated_at)}</span>
          </div>
          <div className="flex items-center gap-1.5">
            <RefreshCcw className="h-3 w-3" />
            <span>NWS: {formatTime(status.data_freshness.news_updated_at)}</span>
          </div>
        </div>

        {/* Strategy Status */}
        <div className="flex flex-col items-end gap-1">
          <div className="flex items-center gap-2">
            <span>STRATEGY:</span>
            <span className="font-bold text-foreground">{status.strategy_performance.strategy_name}</span>
          </div>
          <div className="flex items-center gap-2 opacity-70">
            <AlertTriangle className="h-3 w-3" />
            <span>{status.strategy_performance.disclaimer}</span>
          </div>
        </div>
      </div>
    </footer>
  );
}
