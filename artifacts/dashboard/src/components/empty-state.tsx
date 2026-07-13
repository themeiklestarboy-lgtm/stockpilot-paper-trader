import { FolderOpen } from "lucide-react";

export function EmptyState({ title, description }: { title: string; description?: string }) {
  return (
    <div className="flex flex-col items-center justify-center p-8 text-center h-full min-h-[150px] border border-dashed border-border/50 rounded-md bg-muted/5">
      <FolderOpen className="h-8 w-8 text-muted-foreground/50 mb-3" />
      <h3 className="font-mono text-xs font-semibold text-muted-foreground uppercase tracking-wider">{title}</h3>
      {description && <p className="text-xs text-muted-foreground/70 mt-1 max-w-[200px]">{description}</p>}
    </div>
  );
}
