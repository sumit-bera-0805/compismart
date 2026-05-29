import { VideoMetadata } from "@workspace/api-client-react/src/generated/api.schemas";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { formatNumber, formatDuration, formatPercent } from "@/lib/utils";
import { SiYoutube, SiInstagram } from "react-icons/si";
import { Eye, Heart, MessageCircle, Users, Clock, Hash, CheckCircle2 } from "lucide-react";
import { AspectRatio } from "@/components/ui/aspect-ratio";

interface VideoCardProps {
  label: "VIDEO A" | "VIDEO B";
  metadata: VideoMetadata;
  isWinner?: boolean;
}

export function VideoCard({ label, metadata, isWinner }: VideoCardProps) {
  const Icon = metadata.platform === "youtube" ? SiYoutube : SiInstagram;
  const iconColor = metadata.platform === "youtube" ? "text-red-500" : "text-pink-500";

  return (
    <Card className={`relative overflow-hidden transition-all duration-300 ${isWinner ? 'ring-2 ring-primary/50 shadow-[0_0_15px_rgba(var(--primary),0.3)]' : 'border-border/40'}`}>
      {isWinner && (
        <div className="absolute top-0 right-0 bg-primary text-primary-foreground px-3 py-1 rounded-bl-lg text-xs font-bold tracking-wider flex items-center gap-1 z-10">
          <CheckCircle2 className="w-3 h-3" />
          HIGHER ENGAGEMENT
        </div>
      )}
      
      <CardHeader className="pb-2">
        <div className="flex items-center justify-between">
          <Badge variant="outline" className="text-xs font-mono font-medium tracking-wider bg-background/50">
            {label}
          </Badge>
          <div className={`flex items-center gap-1.5 text-sm font-medium ${iconColor}`}>
            <Icon className="w-4 h-4" />
            <span className="capitalize">{metadata.platform}</span>
          </div>
        </div>
        <CardTitle className="line-clamp-2 text-lg mt-2 leading-tight">
          {metadata.title || "Untitled Video"}
        </CardTitle>
        <p className="text-sm text-muted-foreground font-medium">@{metadata.creator}</p>
      </CardHeader>
      
      <CardContent className="space-y-4">
        {metadata.thumbnail_url && (
          <div className="rounded-md overflow-hidden bg-muted relative group">
            <AspectRatio ratio={16/9}>
              <img 
                src={metadata.thumbnail_url} 
                alt="Thumbnail" 
                className="object-cover w-full h-full transition-transform duration-500 group-hover:scale-105"
              />
            </AspectRatio>
            {metadata.duration && (
              <div className="absolute bottom-2 right-2 bg-black/80 backdrop-blur text-white text-xs px-1.5 py-0.5 rounded flex items-center gap-1 font-mono">
                <Clock className="w-3 h-3" />
                {formatDuration(metadata.duration)}
              </div>
            )}
          </div>
        )}

        <div className="grid grid-cols-2 gap-3">
          <MetricCard icon={<Eye className="w-4 h-4 text-blue-400" />} label="Views" value={formatNumber(metadata.views)} />
          <MetricCard icon={<Heart className="w-4 h-4 text-red-400" />} label="Likes" value={formatNumber(metadata.likes)} />
          <MetricCard icon={<MessageCircle className="w-4 h-4 text-green-400" />} label="Comments" value={formatNumber(metadata.comments)} />
          <MetricCard 
            icon={<Users className="w-4 h-4 text-purple-400" />} 
            label={metadata.platform === "youtube" ? "Subscribers" : "Followers"} 
            value={formatNumber(metadata.subscribers || metadata.follower_count || 0)} 
          />
        </div>

        <div className="bg-muted/30 p-3 rounded-lg border border-border/50 flex items-center justify-between">
          <span className="text-sm text-muted-foreground font-medium">Engagement Rate</span>
          <span className={`text-lg font-mono font-bold ${isWinner ? 'text-primary' : 'text-foreground'}`}>
            {formatPercent(metadata.engagement_rate)}
          </span>
        </div>

        {metadata.hashtags && metadata.hashtags.length > 0 && (
          <div className="flex flex-wrap gap-1.5 pt-1">
            {metadata.hashtags.slice(0, 5).map((tag, i) => (
              <Badge key={i} variant="secondary" className="text-xs bg-secondary/50 font-normal px-2 py-0.5">
                <Hash className="w-3 h-3 mr-0.5 opacity-50" />
                {tag.replace(/^#/, '')}
              </Badge>
            ))}
            {metadata.hashtags.length > 5 && (
              <span className="text-xs text-muted-foreground self-center px-1">+{metadata.hashtags.length - 5}</span>
            )}
          </div>
        )}
      </CardContent>
    </Card>
  );
}

function MetricCard({ icon, label, value }: { icon: React.ReactNode, label: string, value: string | number }) {
  return (
    <div className="bg-background/50 rounded p-2.5 flex items-center gap-3 border border-border/30">
      <div className="bg-muted p-1.5 rounded-md">
        {icon}
      </div>
      <div>
        <p className="text-xs text-muted-foreground font-medium uppercase tracking-wider">{label}</p>
        <p className="font-mono font-semibold text-sm">{value}</p>
      </div>
    </div>
  );
}
