export type VideoFormat = "long" | "shorts";

export type PrivacyStatus = "private" | "unlisted" | "public";

export type PipelineStage =
  | "script"
  | "voice"
  | "captions"
  | "media"
  | "video"
  | "thumbnail"
  | "upload";

export type StageState = "pending" | "running" | "done" | "skipped" | "failed";

export interface SceneBeat {
  index: number;
  heading: string;
  narration: string;
  visualQuery: string;
  voiceStyle: string;
  targetSeconds: number;
  audioPath?: string | null;
  mediaPath?: string | null;
  durationSec?: number | null;
}

export interface SeoPackage {
  title: string;
  altTitles: string[];
  hookText: string;
  description: string;
  tags: string[];
  chapters: string[];
  thumbnailHeadline: string;
}

export interface PublishConfig {
  privacy: PrivacyStatus;
  categoryId: string;
  publishAt?: string | null;
  madeForKids: boolean;
  dryRun: boolean;
  youtubeVideoId?: string | null;
  youtubeUrl?: string | null;
}

export interface JobOutputs {
  voiceoverPath?: string | null;
  srtPath?: string | null;
  assPath?: string | null;
  videoPath?: string | null;
  thumbnailPath?: string | null;
  uploadReceiptPath?: string | null;
}

export interface VideoJob {
  id: string;
  topic: string;
  niche: string;
  format: VideoFormat;
  tone: string;
  voiceName: string;
  createdAt: string;
  updatedAt: string;
  status: "draft" | "running" | "ready" | "published" | "failed";
  stages: Record<PipelineStage, StageState>;
  seo: SeoPackage;
  beats: SceneBeat[];
  publish: PublishConfig;
  outputs: JobOutputs;
  logs: string[];
}

export interface CreateJobInput {
  topic: string;
  niche?: string;
  format?: VideoFormat;
  tone?: string;
  voiceName?: string;
  privacy?: PrivacyStatus;
  publishAt?: string | null;
}
