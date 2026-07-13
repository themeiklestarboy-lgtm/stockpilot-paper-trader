import { useNews } from "@/hooks/use-stockpilot";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { formatTime } from "@/lib/utils";
import { EmptyState } from "@/components/empty-state";
import { LoadingOverlay } from "@/components/loading";
import { Newspaper, TrendingUp, TrendingDown, Minus } from "lucide-react";
import type { NewsItem, Sentiment } from "@/lib/api";

const SentimentIcon = ({ sentiment }: { sentiment: Sentiment }) => {
  switch (sentiment) {
    case 'positive': return <TrendingUp className="h-3.5 w-3.5 text-success" />;
    case 'negative': return <TrendingDown className="h-3.5 w-3.5 text-destructive" />;
    case 'neutral': return <Minus className="h-3.5 w-3.5 text-muted-foreground" />;
  }
};

const SentimentColor = (sentiment: Sentiment) => {
   switch (sentiment) {
    case 'positive': return "text-success border-success/20 bg-success/5";
    case 'negative': return "text-destructive border-destructive/20 bg-destructive/5";
    case 'neutral': return "text-muted-foreground border-border/50 bg-muted/5";
  }
}

export function NewsTerminal() {
  const { data: news, isLoading } = useNews(15);

  return (
    <Card className="col-span-1 flex flex-col h-full min-h-[300px]">
      <CardHeader className="py-4">
        <CardTitle className="text-sm font-mono uppercase tracking-wider flex items-center gap-2">
          <Newspaper className="h-4 w-4 text-muted-foreground" />
          Market Intel
        </CardTitle>
      </CardHeader>
      <CardContent className="flex-1 p-0 relative overflow-hidden">
        {isLoading && <LoadingOverlay />}
        
        {!news || news.length === 0 ? (
          <div className="p-6 h-full">
             <EmptyState title="No recent intel" />
          </div>
        ) : (
          <div className="overflow-y-auto max-h-[300px] p-2 space-y-2">
            {news.map((item) => (
              <NewsArticle key={item.id} item={item} />
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  );
}

function NewsArticle({ item }: { item: NewsItem }) {
  return (
    <div className="p-3 rounded-md border border-border/40 bg-card hover:bg-muted/10 transition-colors group">
      <div className="flex justify-between items-start mb-1.5 gap-2">
        <div className="flex items-center gap-2 shrink-0">
          <Badge variant="outline" className="font-mono text-[10px] bg-secondary/50 rounded-sm px-1.5">
            {item.symbol}
          </Badge>
          <span className="text-[10px] text-muted-foreground font-mono">{formatTime(item.published_at)}</span>
        </div>
        <div className={`flex items-center gap-1 px-1.5 py-0.5 rounded border text-[10px] font-mono uppercase tracking-tight shrink-0 ${SentimentColor(item.sentiment)}`}>
           <SentimentIcon sentiment={item.sentiment} />
           {item.sentiment}
        </div>
      </div>
      
      <h4 className="text-sm font-medium leading-tight mb-1 group-hover:text-primary transition-colors line-clamp-2">
        {item.headline}
      </h4>
      <p className="text-xs text-muted-foreground line-clamp-2 leading-relaxed">
        {item.summary}
      </p>
      <div className="mt-2 text-[10px] text-muted-foreground/50 font-mono uppercase">
        SRC: {item.source}
      </div>
    </div>
  );
}
