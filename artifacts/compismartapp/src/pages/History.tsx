import { useListAnalyses } from "@workspace/api-client-react";
import { Layout } from "@/components/Layout";
import { Card, CardContent, CardFooter, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { formatDistanceToNow } from "date-fns";
import { Link, useLocation } from "wouter";
import { SiYoutube, SiInstagram } from "react-icons/si";
import { ArrowRight, History as HistoryIcon, LayoutGrid } from "lucide-react";
import { Skeleton } from "@/components/ui/skeleton";
import { formatPercent } from "@/lib/utils";

export function History() {
  const { data: analyses, isLoading } = useListAnalyses({ limit: 20 });
  const [, setLocation] = useLocation();

  return (
    <Layout>
      <div className="container max-w-screen-xl mx-auto py-8 px-4">
        <div className="flex items-center gap-3 mb-8">
          <div className="bg-primary/20 p-2 rounded-lg">
            <HistoryIcon className="w-6 h-6 text-primary" />
          </div>
          <div>
            <h1 className="text-3xl font-bold tracking-tight">Analysis History</h1>
            <p className="text-muted-foreground">Review your past video comparisons and chat insights.</p>
          </div>
        </div>

        {isLoading ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {[1, 2, 3, 4, 5, 6].map(i => (
              <Skeleton key={i} className="h-[200px] rounded-xl" />
            ))}
          </div>
        ) : analyses && analyses.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {analyses.map((analysis) => {
              // Ensure we have metadata before rendering
              if (!analysis.video_a || !analysis.video_b) return null;
              
              return (
                <Card key={analysis.id} className="bg-card/40 backdrop-blur hover:bg-card/60 transition-colors border-border/50 group flex flex-col">
                  <CardHeader className="pb-3 border-b border-border/30">
                    <CardTitle className="text-sm font-medium text-muted-foreground flex items-center justify-between">
                      <span>{formatDistanceToNow(new Date(analysis.created_at), { addSuffix: true })}</span>
                      <span className={`text-xs px-2 py-0.5 rounded-full capitalize ${
                        analysis.status === 'complete' ? 'bg-green-500/20 text-green-400' : 
                        analysis.status === 'error' ? 'bg-red-500/20 text-red-400' : 
                        'bg-yellow-500/20 text-yellow-400'
                      }`}>
                        {analysis.status}
                      </span>
                    </CardTitle>
                  </CardHeader>
                  <CardContent className="flex-1 py-4 space-y-4">
                    {/* Video A summary */}
                    <div className="flex items-start gap-3">
                      <div className="bg-red-500/10 p-2 rounded shrink-0 mt-1">
                        <SiYoutube className="w-4 h-4 text-red-500" />
                      </div>
                      <div className="min-w-0 flex-1">
                        <p className="text-sm font-medium truncate" title={analysis.video_a.title || "Unknown"}>
                          {analysis.video_a.title || "Unknown"}
                        </p>
                        <p className="text-xs text-muted-foreground">@{analysis.video_a.creator}</p>
                        <p className="text-xs font-mono text-primary mt-1">{formatPercent(analysis.video_a.engagement_rate)} ER</p>
                      </div>
                    </div>
                    
                    <div className="flex justify-center">
                      <div className="h-4 w-px bg-border/50"></div>
                    </div>

                    {/* Video B summary */}
                    <div className="flex items-start gap-3">
                      <div className="bg-pink-500/10 p-2 rounded shrink-0 mt-1">
                        <SiInstagram className="w-4 h-4 text-pink-500" />
                      </div>
                      <div className="min-w-0 flex-1">
                        <p className="text-sm font-medium truncate" title={analysis.video_b.title || "Unknown"}>
                          {analysis.video_b.title || "Unknown"}
                        </p>
                        <p className="text-xs text-muted-foreground">@{analysis.video_b.creator}</p>
                        <p className="text-xs font-mono text-primary mt-1">{formatPercent(analysis.video_b.engagement_rate)} ER</p>
                      </div>
                    </div>
                  </CardContent>
                  <CardFooter className="pt-0 pb-4 px-4 mt-auto">
                    <Button 
                      className="w-full group-hover:bg-primary" 
                      variant="secondary"
                      onClick={() => setLocation(`/?id=${analysis.id}`)}
                    >
                      View Analysis <ArrowRight className="w-4 h-4 ml-2 transition-transform group-hover:translate-x-1" />
                    </Button>
                  </CardFooter>
                </Card>
              );
            })}
          </div>
        ) : (
          <div className="flex flex-col items-center justify-center py-20 text-center border border-dashed border-border/50 rounded-xl bg-card/10">
            <LayoutGrid className="w-12 h-12 text-muted-foreground/50 mb-4" />
            <h3 className="text-xl font-semibold mb-2">No history yet</h3>
            <p className="text-muted-foreground max-w-md mb-6">
              You haven't run any video comparisons yet. Head over to the dashboard to start your first analysis.
            </p>
            <Button onClick={() => setLocation('/')}>Go to Dashboard</Button>
          </div>
        )}
      </div>
    </Layout>
  );
}
