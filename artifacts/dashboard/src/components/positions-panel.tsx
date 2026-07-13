import { usePositions } from "@/hooks/use-stockpilot";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Table, TableHeader, TableRow, TableHead, TableBody, TableCell } from "@/components/ui/table";
import { formatCurrency, formatPercent } from "@/lib/utils";
import { EmptyState } from "@/components/empty-state";
import { LoadingOverlay } from "@/components/loading";
import { ErrorDisplay } from "@/components/error-display";

export function PositionsPanel() {
  const { data: positions, isLoading, isError, error, refetch } = usePositions();

  return (
    <Card className="col-span-1 lg:col-span-2 flex flex-col h-full min-h-[300px]">
      <CardHeader className="py-4">
        <CardTitle className="text-sm font-mono uppercase tracking-wider flex items-center justify-between">
          <span>Active Positions</span>
          <span className="text-xs text-muted-foreground font-normal">{positions?.length || 0} Open</span>
        </CardTitle>
      </CardHeader>
      <CardContent className="flex-1 p-0 relative">
        {isLoading && <LoadingOverlay />}
        
        {isError ? (
          <ErrorDisplay error={error} onRetry={() => refetch()} />
        ) : !positions || positions.length === 0 ? (
          <div className="p-6 h-full">
             <EmptyState title="No Open Positions" description="Algorithm is waiting for signals." />
          </div>
        ) : (
          <div className="overflow-auto max-h-[400px]">
            <Table>
              <TableHeader className="sticky top-0 bg-card z-10">
                <TableRow>
                  <TableHead className="w-[80px] font-mono text-xs">SYM</TableHead>
                  <TableHead className="text-right font-mono text-xs">QTY</TableHead>
                  <TableHead className="text-right font-mono text-xs">AVG_PX</TableHead>
                  <TableHead className="text-right font-mono text-xs">CUR_PX</TableHead>
                  <TableHead className="text-right font-mono text-xs">MKT_VAL</TableHead>
                  <TableHead className="text-right font-mono text-xs">UNREAL_P&L</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {positions.map((pos) => {
                  const isProfitable = pos.unrealized_pnl >= 0;
                  const pnlClass = isProfitable ? "text-success" : "text-destructive";
                  
                  return (
                    <TableRow key={pos.symbol}>
                      <TableCell className="font-bold font-mono">{pos.symbol}</TableCell>
                      <TableCell className="text-right font-mono">{pos.quantity}</TableCell>
                      <TableCell className="text-right font-mono text-muted-foreground">{formatCurrency(pos.avg_entry_price)}</TableCell>
                      <TableCell className="text-right font-mono">{formatCurrency(pos.current_price)}</TableCell>
                      <TableCell className="text-right font-mono">{formatCurrency(pos.market_value)}</TableCell>
                      <TableCell className={`text-right font-mono ${pnlClass}`}>
                        {isProfitable ? '+' : ''}{formatCurrency(pos.unrealized_pnl)}
                        <span className="ml-2 text-xs opacity-80">
                          ({isProfitable ? '+' : ''}{formatPercent(pos.unrealized_pnl_pct)})
                        </span>
                      </TableCell>
                    </TableRow>
                  );
                })}
              </TableBody>
            </Table>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
