import { NextResponse } from "next/server";
import { generateVideoBlueprint } from "@/lib/gemini";
import {
  authorizeApiRequest,
  scanIpViolations,
  scanPrivacyViolations,
  validatePublishAt,
} from "@/lib/security";
import { generateJobId, listJobs, saveJob } from "@/lib/store";
import type { CreateJobInput, PrivacyStatus, VideoJob } from "@/types/job";

const ALLOWED_PRIVACY = new Set<PrivacyStatus>([
  "private",
  "unlisted",
  "public",
]);

export async function GET(request: Request) {
  const denied = authorizeApiRequest(request);
  if (denied) return denied;

  const jobs = listJobs();
  return NextResponse.json({ jobs });
}

export async function POST(request: Request) {
  const denied = authorizeApiRequest(request);
  if (denied) return denied;

  try {
    const body = (await request.json()) as CreateJobInput;
    const topic = typeof body.topic === "string" ? body.topic.trim() : "";
    if (!topic || topic.length > 200) {
      return NextResponse.json(
        { error: "Topic is required and must be under 200 characters." },
        { status: 400 }
      );
    }

    const niche =
      (typeof body.niche === "string" ? body.niche.trim() : "").slice(0, 80) ||
      "Tech & AI";
    const format = body.format === "shorts" ? "shorts" : "long";
    const tone =
      (typeof body.tone === "string" ? body.tone.trim() : "").slice(0, 120) ||
      "engaging documentary";
    const voiceName =
      (typeof body.voiceName === "string" ? body.voiceName.trim() : "").slice(
        0,
        40
      ) || "Kore";
    const privacy: PrivacyStatus =
      body.privacy && ALLOWED_PRIVACY.has(body.privacy)
        ? body.privacy
        : "private";

    const publishCheck = validatePublishAt(body.publishAt);
    if (!publishCheck.valid) {
      return NextResponse.json(
        {
          error:
            "publishAt must be a valid ISO-8601 UTC timestamp (e.g. 2027-02-01T15:00:00Z).",
        },
        { status: 400 }
      );
    }

    const privacyHits = scanPrivacyViolations([topic, niche, tone]);
    if (privacyHits.length > 0) {
      return NextResponse.json(
        {
          error: `Privacy guard blocked personal/secret data in input (${privacyHits.join(", ")}).`,
        },
        { status: 400 }
      );
    }

    const ipHits = scanIpViolations([topic, niche]);
    if (ipHits.length > 0) {
      return NextResponse.json(
        {
          error: `IP & Brand Originality Gate blocked copyrighted brand/studio reference (${ipHits.join(", ")}). Describe original craft instead.`,
        },
        { status: 400 }
      );
    }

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
        publishAt: publishCheck.normalized,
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
  } catch {
    return NextResponse.json(
      { error: "Failed to create video job." },
      { status: 400 }
    );
  }
}
