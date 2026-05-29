import { useState } from "react";
import { useLocation } from "wouter";
import { Layout } from "@/components/Layout";
import { VideoInputForm } from "@/components/VideoInputForm";
import { VideoCard } from "@/components/VideoCard";
import { ChatPanel } from "@/components/ChatPanel";
import { useGetAnalysis } from "@workspace/api-client-react";
import { Skeleton } from "@/components/ui/skeleton";
import { AlertCircle } from "lucide-react";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";

export function Dashboard() {
  const [location, setLocation] = useLocation();
  const searchParams = new URLSearchParams(window.location.search);
  const initialId = searchParams.get("id");
  
  const [activeAnalysisId, setActiveAnalysisId] = useState<string | null>(initialId);

  const { data: analysis, isLoading, isError, error } = useGetAnalysis(
    activeAnalysisId || "", 
    { 
      query: { 
        enabled: !!activeAnalysisId,
        refetchInterval: (query) => {
          // Poll every 2s if pending/processing
          const status = query.state.data?.status;
          if (status === "pending" || status === "processing") return 2000;
          return false;
        }
      } 
    }
  );

  const handleAnalysisStarted = (id: string) => {
    setActiveAnalysisId(id);
    // Optionally update URL so it can be shared/refreshed
    window.history.replaceState({}, '', `/?id=${id}`);
  };

  const isProcessing = analysis?.status === "pending" || analysis?.status === "processing";
  
  // Determine winner for engagement rate highlighting
  let winner: "A" | "B" | null = null;
  if (analysis?.status === "complete" && analysis.video_a && analysis.video_b) {
    if (analysis.video_a.engagement_rate > analysis.video_b.engagement_rate) winner = "A";
    if (analysis.video_b.engagement_rate > analysis.video_a.engagement_rate) winner = "B";
  }

  return (
    <Layout>
      <div className="container max-w-screen-xl mx-auto py-8 px-4 space-y-8">
        
        {!activeAnalysisId ? (
          <div className="flex flex-col items-center justify-center min-h-[60vh] animate-in fade-in slide-in-from-bottom-8 duration-700">
            <div className="text-center mb-10 space-y-4 max-w-2xl">
              <h1 className="text-4xl md:text-5xl font-extrabold tracking-tight text-foreground">
                Precision Intelligence for <span className="text-primary">Content Creators</span>
              </h1>
              <p className="text-lg text-muted-foreground">
                Paste a YouTube Short and Instagram Reel. Get instant transcript analysis, engagement breakdowns, and actionable AI insights.
              </p>
            </div>
            <VideoInputForm onAnalysisStarted={handleAnalysisStarted} />
          </div>
        ) : (
          <div className="space-y-8 animate-in fade-in duration-500">
            {/* Header/Controls when analysis is active could go here */}
            
            {(isLoading || isProcessing) && (
              <div className="space-y-8">
                <div className="text-center space-y-2">
                  <h2 className="text-xl font-semibold animate-pulse">Analyzing Content...</h2>
                  <p className="text-sm text-muted-foreground">Extracting transcripts, fetching metrics, and generating embeddings.</p>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <Skeleton className="h-[400px] rounded-xl" />
                  <Skeleton className="h-[400px] rounded-xl" />
                </div>
                <Skeleton className="h-[400px] rounded-xl w-full" />
              </div>
            )}

            {analysis?.status === "error" && (
              <Alert variant="destructive" className="max-w-2xl mx-auto">
                <AlertCircle className="h-4 w-4" />
                <AlertTitle>Analysis Failed</AlertTitle>
                <AlertDescription>
                  {analysis.error_message || "An unknown error occurred during analysis."}
                  <div className="mt-4">
                    <button 
                      onClick={() => {
                        setActiveAnalysisId(null);
                        window.history.replaceState({}, '', '/');
                      }}
                      className="text-sm underline font-medium"
                    >
                      Try another comparison
                    </button>
                  </div>
                </AlertDescription>
              </Alert>
            )}

            {analysis?.status === "complete" && analysis.video_a && analysis.video_b && (
              <>
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 items-start">
                  <div className="animate-in fade-in slide-in-from-left-4 duration-500 delay-100 fill-mode-both">
                    <VideoCard 
                      label="VIDEO A" 
                      metadata={analysis.video_a} 
                      isWinner={winner === "A"} 
                    />
                  </div>
                  <div className="animate-in fade-in slide-in-from-right-4 duration-500 delay-200 fill-mode-both">
                    <VideoCard 
                      label="VIDEO B" 
                      metadata={analysis.video_b} 
                      isWinner={winner === "B"} 
                    />
                  </div>
                </div>
                
                <div className="animate-in fade-in slide-in-from-bottom-8 duration-700 delay-300 fill-mode-both">
                  <ChatPanel analysisId={analysis.id} />
                </div>
              </>
            )}
          </div>
        )}
      </div>
    </Layout>
  );
}
