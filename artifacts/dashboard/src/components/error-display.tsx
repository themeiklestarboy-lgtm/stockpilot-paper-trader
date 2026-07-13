import { AlertCircle, TerminalSquare } from "lucide-react";
import { Button } from "@/components/ui/button";

interface ErrorDisplayProps {
  error: Error | unknown;
  onRetry?: () => void;
}

export function ErrorDisplay({ error, onRetry }: ErrorDisplayProps) {
  return (
    <div className="flex flex-col items-center justify-center p-6 text-center h-full min-h-[200px]">
      <div className="mb-4 rounded-full bg-destructive/10 p-3">
        <AlertCircle className="h-6 w-6 text-destructive" />
      </div>
      <h3 className="mb-1 font-mono text-sm font-semibold tracking-tight">System Error</h3>
      <p className="mb-4 text-xs text-muted-foreground max-w-[250px] truncate">
        {error instanceof Error ? error.message : "An unexpected error occurred"}
      </p>
      {onRetry && (
        <Button variant="outline" size="sm" onClick={onRetry} className="font-mono text-xs">
          <TerminalSquare className="mr-2 h-3 w-3" />
          RETRY_CONNECTION
        </Button>
      )}
    </div>
  );
}
