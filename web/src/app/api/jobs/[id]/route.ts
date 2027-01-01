import { NextResponse } from "next/server";
import { deleteJob, getJob, saveJob } from "@/lib/store";
import type { VideoJob } from "@/types/job";

interface RouteContext {
  params: Promise<{ id: string }>;
}

export async function GET(_request: Request, context: RouteContext) {
  const { id } = await context.params;
  const job = getJob(id);
  if (!job) {
    return NextResponse.json({ error: "Job not found" }, { status: 404 });
  }
  return NextResponse.json({ job });
}

export async function PATCH(request: Request, context: RouteContext) {
  const { id } = await context.params;
  const existing = getJob(id);
  if (!existing) {
    return NextResponse.json({ error: "Job not found" }, { status: 404 });
  }

  try {
    const patch = (await request.json()) as Partial<VideoJob>;
    const merged: VideoJob = {
      ...existing,
      topic: patch.topic ?? existing.topic,
      niche: patch.niche ?? existing.niche,
      tone: patch.tone ?? existing.tone,
      voiceName: patch.voiceName ?? existing.voiceName,
      seo: patch.seo ? { ...existing.seo, ...patch.seo } : existing.seo,
      beats: patch.beats ?? existing.beats,
      publish: patch.publish
        ? { ...existing.publish, ...patch.publish }
        : existing.publish,
    };
    const saved = saveJob(merged);
    return NextResponse.json({ job: saved });
  } catch (err) {
    const message = err instanceof Error ? err.message : "Failed to update job";
    return NextResponse.json({ error: message }, { status: 400 });
  }
}

export async function DELETE(_request: Request, context: RouteContext) {
  const { id } = await context.params;
  const removed = deleteJob(id);
  if (!removed) {
    return NextResponse.json({ error: "Job not found" }, { status: 404 });
  }
  return NextResponse.json({ deleted: true, id });
}
