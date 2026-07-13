import { useSignals } from "@/hooks/use-stockpilot";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { formatTime, formatPercent } from "@/lib/utils";
import { EmptyState } from "@/components/empty-state";
import { LoadingOverlay } from "@/components/loading";
import { Target, CheckCircle2, XCircle, HelpCircle } from "lucide-react";
import type { Signal, SignalAction } from "@/lib/api";

const actionColors: Record<SignalAction, string> = {
  BUY: "bg-success/10 text-success border-success/20",
  SELL: "bg-destructive/10 text-destructive border-destructive/20",
  HOLD: "bg-warning/10 text-warning border-warning/20",
};

export function SignalsFeed() {
  const { data: signals, isLoading } = useSignals(10);

  return (
    <Card className="col-span-1 flex flex-col h-full min-h-[300px]">
      <CardHeader className="py-4">
        <CardTitle className="text-sm font-mono uppercase tracking-wider flex items-center gap-2">
          <Target className="h-4 w-4 text-primary" />
          Signal Intel
        </CardTitle>
      </CardHeader>
      <CardContent className="flex-1 p-0 relative overflow-hidden">
        {isLoading && <LoadingOverlay />}
        
        {!signals || signals.length === 0 ? (
          <div className="p-6 h-full">
             <EmptyState title="No recent signals" />
          </div>
        ) : (
          <div className="overflow-y-auto max-h-[400px] p-2 space-y-2">
            {signals.map((signal) => (
              <SignalCard key={signal.id} signal={signal} />
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  );
}

function SignalCard({ signal }: { signal: Signal }) {
  return (
    <div className="p-3 rounded-md border border-border/50 bg-muted/10 hover:bg-muted/20 transition-colors">
      <div className="flex justify-between items-start mb-2">
        <div className="flex items-center gap-2">
          <span className="font-bold font-mono text-sm">{signal.symbol}</span>
          <Badge variant="outline" className={`font-mono text-[10px] uppercase border px-1.5 ${actionColors[signal.action]}`}>
            {signal.action}
          </Badge>
        </div>
        <span className="text-xs text-muted-foreground font-mono">{formatTime(signal.generated_at)}</span>
      </div>
      
      <p className="text-xs text-muted-foreground mb-3 leading-relaxed">
        {signal.rationale}
      </p>
      
      <div className="grid grid-cols-2 gap-2 mt-2 pt-2 border-t border-border/30">
        <div className="flex flex-col">
          <span className="text-[10px] text-muted-foreground/70 uppercase font-mono mb-1">Predicted Confidence</span>
          <div className="flex items-center gap-1.5">
            <div className="h-1.5 flex-1 bg-secondary rounded-full overflow-hidden">
              <div 
                className="h-full bg-primary" 
                style={{ width: `${signal.confidence * 100}%` }}
              />
            </div>
            <span className="text-xs font-mono">{Math.round(signal.confidence * 100)}%</span>
          </div>
        </div>
        
        <div className="flex flex-col border-l border-border/30 pl-2">
           <span className="text-[10px] text-muted-foreground/70 uppercase font-mono mb-1">Historical Accuracy</span>
           <div className="flex items-center gap-1">
             {signal.historical_accuracy === null ? (
               <span className="text-xs font-mono text-muted-foreground">Insuff. Data</span>
             ) : (
               <>
                 <span className="text-xs font-mono font-medium">{formatPercent(signal.historical_accuracy * 100)}</span>
                 {signal.resolved && (
                   signal.resolved_correct 
                    ? <CheckCircle2 className="h-3 w-3 text-success ml-auto" />
                    : <XCircle className="h-3 w-3 text-destructive ml-auto" />
                 )}
               </>
             )}
           </div>
        </div>
      </div>
    </div>
  );
}
