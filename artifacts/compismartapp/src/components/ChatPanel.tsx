import { useState, useRef, useEffect } from "react";
import { ChatMessage, ChatSource } from "@workspace/api-client-react/src/generated/api.schemas";
import { Card, CardContent, CardFooter, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Badge } from "@/components/ui/badge";
import { Send, Sparkles, AlertCircle, Loader2 } from "lucide-react";

interface ChatPanelProps {
  analysisId: string;
}

const SUGGESTED_QUESTIONS = [
  "Summarize the key differences in content strategy.",
  "Which video had better hook retention?",
  "What tone did each creator use?",
  "How did the visual styles compare?"
];

export function ChatPanel({ analysisId }: ChatPanelProps) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const scrollRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom
  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages, isLoading]);

  const handleSubmit = async (e?: React.FormEvent, overrideText?: string) => {
    e?.preventDefault();
    const textToSubmit = overrideText || input;
    if (!textToSubmit.trim() || isLoading) return;

    const newUserMessage: ChatMessage = { role: "user", content: textToSubmit };
    setMessages(prev => [...prev, newUserMessage]);
    setInput("");
    setIsLoading(true);

    try {
      // Add a temporary empty assistant message that we will stream into
      setMessages(prev => [...prev, { role: "assistant", content: "" }]);

      const response = await fetch('/api/chat/stream', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          analysis_id: analysisId,
          message: textToSubmit,
          history: messages,
        }),
      });

      if (!response.ok) throw new Error('Network response was not ok');
      if (!response.body) throw new Error('No readable stream');

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let accumulatedContent = "";
      let finalSources: ChatSource[] = [];

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        const chunk = decoder.decode(value, { stream: true });
        const lines = chunk.split('\n');

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const dataStr = line.substring(6);
            if (dataStr === '[DONE]') {
              continue;
            }
            try {
              const data = JSON.parse(dataStr);
              if (data.type === 'token') {
                accumulatedContent += data.text;
                // Update the last message
                setMessages(prev => {
                  const newMessages = [...prev];
                  newMessages[newMessages.length - 1] = {
                    role: "assistant",
                    content: accumulatedContent,
                    sources: finalSources
                  };
                  return newMessages;
                });
              } else if (data.type === 'sources') {
                finalSources = data.sources;
                setMessages(prev => {
                  const newMessages = [...prev];
                  newMessages[newMessages.length - 1] = {
                    role: "assistant",
                    content: accumulatedContent,
                    sources: finalSources
                  };
                  return newMessages;
                });
              }
            } catch (err) {
              console.error("Error parsing SSE data", err, dataStr);
            }
          }
        }
      }
    } catch (error) {
      console.error("Chat streaming error:", error);
      setMessages(prev => {
        const newMessages = [...prev];
        newMessages[newMessages.length - 1] = {
          role: "assistant",
          content: "Sorry, I encountered an error while processing your request. Please try again."
        };
        return newMessages;
      });
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <Card className="flex flex-col h-full bg-card/30 backdrop-blur border-border/50 shadow-xl overflow-hidden">
      <CardHeader className="border-b border-border/40 py-3 bg-background/50">
        <CardTitle className="text-lg flex items-center gap-2">
          <Sparkles className="w-5 h-5 text-primary" />
          AI Analysis Assistant
        </CardTitle>
      </CardHeader>
      
      <CardContent className="flex-1 p-0 overflow-hidden relative">
        <ScrollArea className="h-[400px] md:h-[500px] p-4" ref={scrollRef}>
          {messages.length === 0 ? (
            <div className="h-full flex flex-col items-center justify-center text-center p-8 text-muted-foreground space-y-4">
              <Sparkles className="w-12 h-12 opacity-20" />
              <p className="max-w-sm">
                I've analyzed both videos. Ask me anything about their content, style, pacing, or engagement strategies.
              </p>
              <div className="flex flex-wrap justify-center gap-2 mt-4">
                {SUGGESTED_QUESTIONS.map((q, i) => (
                  <Badge 
                    key={i} 
                    variant="secondary" 
                    className="cursor-pointer hover:bg-secondary hover:text-secondary-foreground py-1.5 px-3"
                    onClick={() => handleSubmit(undefined, q)}
                  >
                    {q}
                  </Badge>
                ))}
              </div>
            </div>
          ) : (
            <div className="space-y-6 pb-4">
              {messages.map((msg, i) => (
                <div key={i} className={`flex flex-col ${msg.role === 'user' ? 'items-end' : 'items-start'}`}>
                  <div 
                    className={`max-w-[85%] rounded-2xl px-4 py-2.5 ${
                      msg.role === 'user' 
                        ? 'bg-primary text-primary-foreground rounded-tr-sm' 
                        : 'bg-muted/50 border border-border/50 text-foreground rounded-tl-sm'
                    }`}
                  >
                    {msg.role === 'assistant' && msg.content === '' ? (
                      <span className="flex items-center gap-2 text-muted-foreground h-6">
                        <Loader2 className="w-4 h-4 animate-spin" /> Thinking...
                      </span>
                    ) : (
                      <div className="prose prose-sm dark:prose-invert max-w-none">
                         {msg.content}
                      </div>
                    )}
                  </div>
                  
                  {msg.sources && msg.sources.length > 0 && (
                    <div className="mt-2 flex flex-wrap gap-1.5 max-w-[85%]">
                      {msg.sources.map((src, idx) => (
                        <Badge key={idx} variant="outline" className="text-[10px] bg-background/50 text-muted-foreground">
                          Video {src.video} [{src.timestamp}]
                        </Badge>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </ScrollArea>
      </CardContent>
      
      <CardFooter className="p-3 bg-background/50 border-t border-border/40">
        <form onSubmit={handleSubmit} className="flex w-full gap-2">
          <Input 
            value={input} 
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask about the comparison..." 
            className="flex-1 bg-background"
            disabled={isLoading}
          />
          <Button type="submit" disabled={!input.trim() || isLoading} size="icon">
            <Send className="w-4 h-4" />
          </Button>
        </form>
      </CardFooter>
    </Card>
  );
}
