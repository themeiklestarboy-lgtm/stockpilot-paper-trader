import { AccountOverview } from "@/components/account-overview";
import { PositionsPanel } from "@/components/positions-panel";
import { SignalsFeed } from "@/components/signals-feed";
import { OrderHistory } from "@/components/order-history";
import { NewsTerminal } from "@/components/news-terminal";
import { SystemHeader } from "@/components/system-header";
import { SystemFooter } from "@/components/system-footer";

export default function DashboardPage() {
  return (
    <div className="min-h-screen w-full bg-background text-foreground flex flex-col selection:bg-primary/30">
      <SystemHeader />
      
      <main className="flex-1 p-4 md:p-6 lg:p-8 w-full max-w-[1600px] mx-auto space-y-6">
        <AccountOverview />
        
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 space-y-6 flex flex-col">
            <PositionsPanel />
            <OrderHistory />
          </div>
          
          <div className="space-y-6 flex flex-col">
            <SignalsFeed />
            <NewsTerminal />
          </div>
        </div>
      </main>

      <SystemFooter />
    </div>
  );
}
