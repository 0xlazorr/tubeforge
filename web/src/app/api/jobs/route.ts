import { NextResponse } from "next/server";
import { generateVideoBlueprint } from "@/lib/gemini";
import { generateJobId, listJobs, saveJob } from "@/lib/store";
import type { CreateJobInput, VideoJob } from "@/types/job";

export async function GET() {
  const jobs = listJobs();
  return NextResponse.json({ jobs });
}

export async function POST(request: Request) {
  try {
    const body = (await request.json()) as CreateJobInput;
    const topic = body.topic?.trim();
    if (!topic) {
      return NextResponse.json(
        { error: "Topic is required." },
        { status: 400 }
      );
    }

    const niche = body.niche?.trim() || "Tech & AI";
    const format = body.format === "shorts" ? "shorts" : "long";
    const tone = body.tone?.trim() || "engaging documentary";
    const voiceName = body.voiceName?.trim() || "Kore";
    const privacy = body.privacy || "private";

    const blueprint = await generateVideoBlueprint({
      topic,
      niche,
      format,
      tone,
    });

    const now = new Date().toISOString();
    const job: VideoJob = {
      id: generateJobId(topic),
      topic,
      niche,
      format,
      tone,
      voiceName,
      createdAt: now,
      updatedAt: now,
      status: "draft",
      stages: {
        script: "done",
        voice: "pending",
        captions: "pending",
        media: "pending",
        video: "pending",
        thumbnail: "pending",
        upload: "pending",
      },
      seo: blueprint.seo,
      beats: blueprint.beats,
      publish: {
        privacy,
        categoryId: process.env.YOUTUBE_DEFAULT_CATEGORY_ID || "28",
        publishAt: body.publishAt || null,
        madeForKids: false,
        dryRun: true,
        youtubeVideoId: null,
        youtubeUrl: null,
      },
      outputs: {},
      logs: [
        `[${now}] Job created (${format}) using ${blueprint.provider} script generator (${blueprint.beats.length} beats).`,
      ],
    };

    const saved = saveJob(job);
    return NextResponse.json({ job: saved }, { status: 201 });
  } catch (err) {
    const message = err instanceof Error ? err.message : "Failed to create job";
    return NextResponse.json({ error: message }, { status: 500 });
  }
}
