import { useOrders } from "@/hooks/use-stockpilot";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Table, TableHeader, TableRow, TableHead, TableBody, TableCell } from "@/components/ui/table";
import { formatCurrency, formatTime } from "@/lib/utils";
import { EmptyState } from "@/components/empty-state";
import { LoadingOverlay } from "@/components/loading";

export function OrderHistory() {
  const { data: orders, isLoading } = useOrders(8);

  return (
    <Card className="col-span-1 lg:col-span-2 flex flex-col h-full min-h-[300px]">
      <CardHeader className="py-4">
        <CardTitle className="text-sm font-mono uppercase tracking-wider">Order Ledger</CardTitle>
      </CardHeader>
      <CardContent className="flex-1 p-0 relative">
        {isLoading && <LoadingOverlay />}
        
        {!orders || orders.length === 0 ? (
          <div className="p-6 h-full">
             <EmptyState title="No orders executed yet" />
          </div>
        ) : (
          <div className="overflow-auto max-h-[300px]">
            <Table>
              <TableHeader className="sticky top-0 bg-card z-10">
                <TableRow>
                  <TableHead className="font-mono text-xs w-[100px]">TIME</TableHead>
                  <TableHead className="font-mono text-xs">SYM</TableHead>
                  <TableHead className="font-mono text-xs">SIDE</TableHead>
                  <TableHead className="text-right font-mono text-xs">QTY</TableHead>
                  <TableHead className="text-right font-mono text-xs">PRICE</TableHead>
                  <TableHead className="text-right font-mono text-xs">STATUS</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {orders.map((order) => (
                  <TableRow key={order.id}>
                    <TableCell className="font-mono text-xs text-muted-foreground">
                      {formatTime(order.created_at)}
                    </TableCell>
                    <TableCell className="font-bold font-mono text-xs">{order.symbol}</TableCell>
                    <TableCell>
                      <span className={`font-mono text-xs font-bold ${order.side === 'BUY' ? 'text-success' : 'text-destructive'}`}>
                        {order.side}
                      </span>
                    </TableCell>
                    <TableCell className="text-right font-mono text-xs">{order.quantity}</TableCell>
                    <TableCell className="text-right font-mono text-xs">{formatCurrency(order.price)}</TableCell>
                    <TableCell className="text-right">
                      <Badge 
                        variant={order.status === 'filled' ? 'success' : 'danger'}
                        className="text-[10px] px-1.5 py-0 uppercase font-mono rounded-sm"
                      >
                        {order.status}
                      </Badge>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
