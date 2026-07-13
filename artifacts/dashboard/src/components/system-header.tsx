import { Activity, ShieldAlert, Cpu, Power, Server, Clock } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { useStatus, useStartAutomation, useStopAutomation, useEmergencyStop } from "@/hooks/use-stockpilot";
import { formatTime } from "@/lib/utils";

export function SystemHeader() {
  const { data: status, isLoading } = useStatus();
  const startAutomation = useStartAutomation();
  const stopAutomation = useStopAutomation();
  const emergencyStop = useEmergencyStop();

  if (isLoading || !status) return <div className="h-16 border-b border-border bg-card animate-pulse" />;

  return (
    <header className="sticky top-0 z-50 flex items-center justify-between border-b border-border bg-background/95 px-4 md:px-6 h-16 backdrop-blur supports-[backdrop-filter]:bg-background/60">
      
      {/* LEFT: Branding & Safety Badge */}
      <div className="flex items-center gap-4">
        <div className="flex items-center gap-2">
          <div className="flex h-8 w-8 items-center justify-center rounded-md bg-primary/20 text-primary">
            <Activity className="h-5 w-5" />
          </div>
          <span className="font-mono font-bold tracking-tight text-lg hidden sm:inline-block">
            {status.app_name}
          </span>
        </div>
        
        {status.is_paper_trading && (
          <Badge variant="paper" className="animate-in fade-in slide-in-from-left-4">
            <ShieldAlert className="mr-1.5 h-3.5 w-3.5" />
            PAPER TRADING ONLY
          </Badge>
        )}

        <div className="hidden lg:flex items-center gap-1.5 ml-4 pl-4 border-l border-border">
          <span className="text-[10px] text-muted-foreground font-mono uppercase">MONITORING:</span>
          <div className="flex items-center gap-1">
            {status.monitored_symbols.map(sym => (
              <span key={sym} className="text-xs font-mono font-bold text-muted-foreground/80">{sym}</span>
            ))}
          </div>
        </div>
      </div>

      {/* RIGHT: Controls & Status */}
      <div className="flex items-center gap-4">
        
        {/* Status Indicators */}
        <div className="hidden md:flex items-center gap-4 text-xs font-mono mr-2">
          <div className="flex items-center gap-1.5">
            <Server className="h-3.5 w-3.5 text-muted-foreground" />
            <span className={status.broker_connected ? "text-success" : "text-destructive"}>
              {status.broker_connected ? status.broker_name : "DISCONNECTED"}
            </span>
          </div>
          <div className="flex items-center gap-1.5 text-muted-foreground">
            <Clock className="h-3.5 w-3.5" />
            <span>{formatTime(status.server_time)}</span>
          </div>
        </div>

        {/* Automation Controls */}
        <div className="flex items-center gap-2 border-l border-border pl-4">
          {status.emergency_stop_active ? (
            <Badge variant="danger" className="h-9 px-3 text-xs font-mono animate-pulse">
              E-STOP ACTIVE
            </Badge>
          ) : (
            <>
              {status.automation_running ? (
                <Button 
                  variant="outline" 
                  size="sm" 
                  onClick={() => stopAutomation.mutate()}
                  disabled={stopAutomation.isPending}
                  className="font-mono text-xs border-warning text-warning hover:bg-warning hover:text-warning-foreground"
                >
                  <Power className="mr-2 h-3.5 w-3.5" />
                  HALT_AUTO
                </Button>
              ) : (
                <Button 
                  variant="outline" 
                  size="sm" 
                  onClick={() => startAutomation.mutate()}
                  disabled={startAutomation.isPending || !status.broker_connected}
                  className="font-mono text-xs border-success text-success hover:bg-success hover:text-success-foreground"
                >
                  <Cpu className="mr-2 h-3.5 w-3.5" />
                  START_AUTO
                </Button>
              )}
            </>
          )}

          {/* Emergency Stop - Always visible, distinct style */}
          <Button
            variant="emergency"
            size="sm"
            onClick={() => emergencyStop.mutate()}
            disabled={emergencyStop.isPending || status.emergency_stop_active}
            className="font-mono text-xs uppercase ml-1"
          >
            <ShieldAlert className="mr-1.5 h-4 w-4" />
            E-STOP
          </Button>
        </div>
      </div>
    </header>
  );
}
