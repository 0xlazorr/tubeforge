import { NextResponse } from "next/server";
import {
  authorizeApiRequest,
  isValidJobId,
  scanPrivacyViolations,
  validatePublishAt,
} from "@/lib/security";
import { deleteJob, getJob, saveJob } from "@/lib/store";
import type { PrivacyStatus, SceneBeat, VideoJob } from "@/types/job";

const ALLOWED_PRIVACY = new Set<PrivacyStatus>([
  "private",
  "unlisted",
  "public",
]);

interface RouteContext {
  params: Promise<{ id: string }>;
}

export async function GET(request: Request, context: RouteContext) {
  const denied = authorizeApiRequest(request);
  if (denied) return denied;

  const { id } = await context.params;
  if (!isValidJobId(id)) {
    return NextResponse.json({ error: "Invalid job ID" }, { status: 400 });
  }
  const job = getJob(id);
  if (!job) {
    return NextResponse.json({ error: "Job not found" }, { status: 404 });
  }
  return NextResponse.json({ job });
}

export async function PATCH(request: Request, context: RouteContext) {
  const denied = authorizeApiRequest(request);
  if (denied) return denied;

  const { id } = await context.params;
  if (!isValidJobId(id)) {
    return NextResponse.json({ error: "Invalid job ID" }, { status: 400 });
  }
  const existing = getJob(id);
  if (!existing) {
    return NextResponse.json({ error: "Job not found" }, { status: 404 });
  }

  try {
    const patch = (await request.json()) as Partial<VideoJob>;

    const nextTopic =
      typeof patch.topic === "string"
        ? patch.topic.trim().slice(0, 200) || existing.topic
        : existing.topic;
    const nextNiche =
      typeof patch.niche === "string"
        ? patch.niche.trim().slice(0, 80) || existing.niche
        : existing.niche;
    const nextTone =
      typeof patch.tone === "string"
        ? patch.tone.trim().slice(0, 120) || existing.tone
        : existing.tone;
    const nextVoice =
      typeof patch.voiceName === "string"
        ? patch.voiceName.trim().slice(0, 40) || existing.voiceName
        : existing.voiceName;

    // Allowlist only user-editable SEO fields
    const nextSeo = patch.seo
      ? {
          ...existing.seo,
          title:
            typeof patch.seo.title === "string"
              ? patch.seo.title.slice(0, 120)
              : existing.seo.title,
          thumbnailHeadline:
            typeof patch.seo.thumbnailHeadline === "string"
              ? patch.seo.thumbnailHeadline.slice(0, 80)
              : existing.seo.thumbnailHeadline,
          description:
            typeof patch.seo.description === "string"
              ? patch.seo.description.slice(0, 5000)
              : existing.seo.description,
          tags: Array.isArray(patch.seo.tags)
            ? patch.seo.tags
                .filter((t): t is string => typeof t === "string")
                .map((t) => t.trim().slice(0, 60))
                .filter(Boolean)
                .slice(0, 30)
            : existing.seo.tags,
        }
      : existing.seo;

    // Allowlist only user-editable beat text fields; preserve internal audio/media paths
    const nextBeats: SceneBeat[] = Array.isArray(patch.beats)
      ? patch.beats.slice(0, 24).map((b, idx) => {
          const prev = existing.beats[idx];
          return {
            index: idx + 1,
            heading:
              typeof b.heading === "string"
                ? b.heading.slice(0, 120)
                : prev?.heading || `Scene ${idx + 1}`,
            narration:
              typeof b.narration === "string"
                ? b.narration.slice(0, 2000)
                : prev?.narration || "",
            visualQuery:
              typeof b.visualQuery === "string"
                ? b.visualQuery.slice(0, 200)
                : prev?.visualQuery || "",
            voiceStyle:
              typeof b.voiceStyle === "string"
                ? b.voiceStyle.slice(0, 120)
                : prev?.voiceStyle || "clear narration",
            targetSeconds:
              typeof b.targetSeconds === "number" &&
              Number.isFinite(b.targetSeconds)
                ? Math.min(60, Math.max(3, Math.round(b.targetSeconds)))
                : prev?.targetSeconds || 12,
            audioPath: prev?.audioPath ?? null,
            mediaPath: prev?.mediaPath ?? null,
            durationSec: prev?.durationSec ?? null,
          };
        })
      : existing.beats;

    // Allowlist only user-editable publish fields
    let nextPublish = existing.publish;
    if (patch.publish) {
      const publishCheck = validatePublishAt(
        patch.publish.publishAt !== undefined
          ? patch.publish.publishAt
          : existing.publish.publishAt
      );
      if (!publishCheck.valid) {
        return NextResponse.json(
          { error: "Invalid ISO-8601 publishAt timestamp." },
          { status: 400 }
        );
      }
      const nextPrivacy =
        patch.publish.privacy && ALLOWED_PRIVACY.has(patch.publish.privacy)
          ? patch.publish.privacy
          : existing.publish.privacy;
      nextPublish = {
        ...existing.publish,
        privacy: nextPrivacy,
        publishAt: publishCheck.normalized,
        madeForKids:
          typeof patch.publish.madeForKids === "boolean"
            ? patch.publish.madeForKids
            : existing.publish.madeForKids,
      };
    }

    // Privacy guard across all editable user fields
    const privacyHits = scanPrivacyViolations([
      nextTopic,
      nextNiche,
      nextSeo.title,
      nextSeo.description,
      nextSeo.thumbnailHeadline,
      ...nextSeo.tags,
      ...nextBeats.flatMap((b) => [b.heading, b.narration, b.visualQuery]),
    ]);
    if (privacyHits.length > 0) {
      return NextResponse.json(
        {
          error: `Privacy guard blocked personal/secret data (${privacyHits.join(", ")}).`,
        },
        { status: 400 }
      );
    }

    const merged: VideoJob = {
      ...existing,
      topic: nextTopic,
      niche: nextNiche,
      tone: nextTone,
      voiceName: nextVoice,
      seo: nextSeo,
      beats: nextBeats,
      publish: nextPublish,
    };
    const saved = saveJob(merged);
    return NextResponse.json({ job: saved });
  } catch {
    return NextResponse.json(
      { error: "Failed to update job." },
      { status: 400 }
    );
  }
}

export async function DELETE(request: Request, context: RouteContext) {
  const denied = authorizeApiRequest(request);
  if (denied) return denied;

  const { id } = await context.params;
  if (!isValidJobId(id)) {
    return NextResponse.json({ error: "Invalid job ID" }, { status: 400 });
  }
  const removed = deleteJob(id);
  if (!removed) {
    return NextResponse.json({ error: "Job not found" }, { status: 404 });
  }
  return NextResponse.json({ deleted: true, id });
}
