import { Loader2 } from "lucide-react";
import { cn } from "@/lib/utils";

export function LoadingSpinner({ className }: { className?: string }) {
  return (
    <Loader2 className={cn("h-4 w-4 animate-spin text-muted-foreground", className)} />
  );
}

export function LoadingOverlay() {
  return (
    <div className="absolute inset-0 z-50 flex items-center justify-center bg-background/50 backdrop-blur-sm">
      <div className="flex flex-col items-center gap-2">
        <LoadingSpinner className="h-8 w-8 text-primary" />
        <span className="text-sm font-medium text-muted-foreground">Loading data...</span>
      </div>
    </div>
  );
}
