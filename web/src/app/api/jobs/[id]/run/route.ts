import { NextResponse } from "next/server";
import { runPipelineStage } from "@/lib/runner";
import { authorizeApiRequest, isValidJobId } from "@/lib/security";
import { getJob } from "@/lib/store";

const ALLOWED_STAGES = new Set([
  "all",
  "script",
  "voice",
  "captions",
  "media",
  "video",
  "thumbnail",
  "upload",
]);

interface RouteContext {
  params: Promise<{ id: string }>;
}

export async function POST(request: Request, context: RouteContext) {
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

  let stage = "all";
  let liveUpload = false;
  try {
    const body = (await request.json()) as {
      stage?: string;
      liveUpload?: boolean;
    };
    if (body.stage && ALLOWED_STAGES.has(body.stage)) {
      stage = body.stage;
    }
    liveUpload = Boolean(body.liveUpload);
  } catch {
    // Default to running all stages in dry-run upload mode
  }

  const result = await runPipelineStage(id, stage, liveUpload);
  const refreshed = getJob(id);

  if (result.exitCode !== 0) {
    return NextResponse.json(
      {
        error: "Pipeline stage failed. Check job logs for details.",
        job: refreshed,
      },
      { status: 500 }
    );
  }

  return NextResponse.json({
    ok: true,
    stage,
    job: refreshed,
  });
}
