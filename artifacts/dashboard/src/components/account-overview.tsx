import { useAccount } from "@/hooks/use-stockpilot";
import { Card, CardContent } from "@/components/ui/card";
import { formatCurrency, formatPercent } from "@/lib/utils";
import { DollarSign, Wallet, TrendingUp, TrendingDown, RefreshCcw } from "lucide-react";
import { LoadingSpinner } from "@/components/loading";

export function AccountOverview() {
  const { data: account, isLoading, isError } = useAccount();

  if (isLoading) {
    return (
      <Card className="col-span-full border-dashed bg-muted/5">
        <CardContent className="p-6 flex justify-center items-center h-[120px]">
          <LoadingSpinner />
        </CardContent>
      </Card>
    );
  }

  if (isError || !account) return null;

  const isProfitable = account.total_pnl >= 0;

  return (
    <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
      <StatCard 
        title="SIMULATED EQUITY" 
        value={formatCurrency(account.equity)} 
        icon={<DollarSign className="h-4 w-4 text-primary" />}
      />
      <StatCard 
        title="BUYING POWER" 
        value={formatCurrency(account.buying_power)} 
        icon={<Wallet className="h-4 w-4 text-muted-foreground" />}
      />
      <StatCard 
        title="OPEN POSITIONS VALUE" 
        value={formatCurrency(account.positions_market_value)} 
        icon={<RefreshCcw className="h-4 w-4 text-muted-foreground" />}
      />
      <StatCard 
        title="TOTAL P&L" 
        value={`${isProfitable ? '+' : ''}${formatCurrency(account.total_pnl)}`} 
        subValue={`${isProfitable ? '+' : ''}${formatPercent(account.total_pnl_pct)}`}
        icon={isProfitable ? <TrendingUp className="h-4 w-4 text-success" /> : <TrendingDown className="h-4 w-4 text-destructive" />}
        valueClass={isProfitable ? "text-success" : "text-destructive"}
      />
    </div>
  );
}

function StatCard({ 
  title, 
  value, 
  subValue, 
  icon, 
  valueClass 
}: { 
  title: string; 
  value: string; 
  subValue?: string; 
  icon: React.ReactNode;
  valueClass?: string;
}) {
  return (
    <Card className="bg-card/50 backdrop-blur">
      <CardContent className="p-4 md:p-5 flex flex-col justify-between h-full">
        <div className="flex items-center justify-between space-x-2 pb-2">
          <p className="text-xs font-mono font-medium text-muted-foreground uppercase tracking-wider">
            {title}
          </p>
          {icon}
        </div>
        <div className="flex items-baseline space-x-2 mt-1">
          <h2 className={`text-2xl font-bold font-mono tracking-tight ${valueClass || ''}`}>
            {value}
          </h2>
          {subValue && (
            <span className={`text-sm font-mono font-medium ${valueClass || ''}`}>
              ({subValue})
            </span>
          )}
        </div>
      </CardContent>
    </Card>
  );
}
