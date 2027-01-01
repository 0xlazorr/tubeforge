import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import { isValidJobId } from "@/lib/security";
import type { PipelineStage, StageState, VideoJob } from "@/types/job";

const DEFAULT_STAGES: Record<PipelineStage, StageState> = {
  script: "pending",
  voice: "pending",
  captions: "pending",
  media: "pending",
  video: "pending",
  thumbnail: "pending",
  upload: "pending",
};

export function getRepoRoot(): string {
  return path.resolve(process.cwd(), "..");
}

export function getJobsDir(): string {
  const configured = process.env.TUBEFORGE_JOBS_DIR;
  if (configured) {
    return path.isAbsolute(configured)
      ? configured
      : path.resolve(getRepoRoot(), configured);
  }
  return path.join(getRepoRoot(), "jobs");
}

function ensureDir(dir: string): void {
  if (!fs.existsSync(dir)) {
    fs.mkdirSync(dir, { recursive: true });
  }
}

export function generateJobId(topic: string): string {
  const slug = topic
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "")
    .slice(0, 28);
  const rand = crypto.randomBytes(3).toString("hex");
  return `${slug || "video"}-${rand}`;
}

export function getJobFilePath(jobId: string): string {
  if (!isValidJobId(jobId)) {
    throw new Error("Invalid job ID");
  }
  const root = path.resolve(getJobsDir());
  const targetDir = path.resolve(root, jobId);
  if (path.dirname(targetDir) !== root) {
    throw new Error("Invalid job path");
  }
  return path.join(targetDir, "job.json");
}

export function listJobs(): VideoJob[] {
  const root = getJobsDir();
  ensureDir(root);
  const entries = fs.readdirSync(root, { withFileTypes: true });
  const jobs: VideoJob[] = [];

  for (const entry of entries) {
    if (!entry.isDirectory()) continue;
    const fp = path.join(root, entry.name, "job.json");
    if (!fs.existsSync(fp)) continue;
    try {
      const parsed = JSON.parse(fs.readFileSync(fp, "utf-8")) as VideoJob;
      jobs.push(parsed);
    } catch {
      // Skip malformed job manifests
    }
  }

  return jobs.sort(
    (a, b) => new Date(b.createdAt).getTime() - new Date(a.createdAt).getTime()
  );
}

export function getJob(jobId: string): VideoJob | null {
  try {
    const fp = getJobFilePath(jobId);
    if (!fs.existsSync(fp)) return null;
    return JSON.parse(fs.readFileSync(fp, "utf-8")) as VideoJob;
  } catch {
    return null;
  }
}

export function saveJob(job: VideoJob): VideoJob {
  const fp = getJobFilePath(job.id);
  ensureDir(path.dirname(fp));
  const updated: VideoJob = {
    ...job,
    stages: { ...DEFAULT_STAGES, ...job.stages },
    updatedAt: new Date().toISOString(),
  };
  const tmp = `${fp}.tmp`;
  fs.writeFileSync(tmp, JSON.stringify(updated, null, 2), "utf-8");
  fs.renameSync(tmp, fp);
  return updated;
}

export function deleteJob(jobId: string): boolean {
  try {
    const fp = getJobFilePath(jobId);
    const dir = path.dirname(fp);
    if (!fs.existsSync(dir)) return false;
    fs.rmSync(dir, { recursive: true, force: true });
    return true;
  } catch {
    return false;
  }
}
