import { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import * as z from "zod";
import { useStartAnalysis } from "@workspace/api-client-react";
import { Button } from "@/components/ui/button";
import { Form, FormControl, FormField, FormItem, FormLabel, FormMessage } from "@/components/ui/form";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { SiYoutube, SiInstagram } from "react-icons/si";
import { Loader2 } from "lucide-react";

const formSchema = z.object({
  youtubeUrl: z.string().url("Must be a valid URL").includes("youtube.com", { message: "Must be a YouTube URL" }).or(z.string().includes("youtu.be", { message: "Must be a YouTube URL" })),
  instagramUrl: z.string().url("Must be a valid URL").includes("instagram.com", { message: "Must be an Instagram URL" }),
});

export function VideoInputForm({ onAnalysisStarted }: { onAnalysisStarted: (id: string) => void }) {
  const form = useForm<z.infer<typeof formSchema>>({
    resolver: zodResolver(formSchema),
    defaultValues: {
      youtubeUrl: "",
      instagramUrl: "",
    },
  });

  const startAnalysis = useStartAnalysis();

  async function onSubmit(values: z.infer<typeof formSchema>) {
    startAnalysis.mutate({
      data: {
        youtube_url: values.youtubeUrl,
        instagram_url: values.instagramUrl,
      }
    }, {
      onSuccess: (data) => {
        onAnalysisStarted(data.id);
      }
    });
  }

  return (
    <Card className="w-full max-w-2xl mx-auto bg-card/50 backdrop-blur border-border/50">
      <CardHeader>
        <CardTitle>Compare Content</CardTitle>
        <CardDescription>Enter a YouTube Short and Instagram Reel URL to begin analysis.</CardDescription>
      </CardHeader>
      <CardContent>
        <Form {...form}>
          <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <FormField
                control={form.control}
                name="youtubeUrl"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel className="flex items-center gap-2">
                      <SiYoutube className="text-red-500" />
                      YouTube Short URL
                    </FormLabel>
                    <FormControl>
                      <Input placeholder="https://youtube.com/shorts/..." {...field} className="bg-background/50" />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />
              <FormField
                control={form.control}
                name="instagramUrl"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel className="flex items-center gap-2">
                      <SiInstagram className="text-pink-500" />
                      Instagram Reel URL
                    </FormLabel>
                    <FormControl>
                      <Input placeholder="https://instagram.com/reel/..." {...field} className="bg-background/50" />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />
            </div>
            
            <Button 
              type="submit" 
              className="w-full" 
              disabled={startAnalysis.isPending}
            >
              {startAnalysis.isPending && <Loader2 className="mr-2 h-4 w-4 animate-spin" />}
              {startAnalysis.isPending ? "Starting Analysis..." : "Analyze Videos"}
            </Button>
            
            {startAnalysis.isError && (
              <p className="text-sm text-destructive text-center">
                Failed to start analysis. Please try again.
              </p>
            )}
          </form>
        </Form>
      </CardContent>
    </Card>
  );
}
