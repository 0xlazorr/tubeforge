import { spawnSync } from "node:child_process";
import { NextResponse } from "next/server";
import { authorizeApiRequest } from "@/lib/security";

function hasBinary(cmd: string): boolean {
  if (!/^[a-zA-Z0-9._/-]+$/.test(cmd)) {
    return false;
  }
  const result = spawnSync("which", [cmd], {
    stdio: "ignore",
    shell: false,
  });
  return result.status === 0;
}

export async function GET(request: Request) {
  const denied = authorizeApiRequest(request);
  if (denied) return denied;

  return NextResponse.json({
    ok: true,
    integrations: {
      gemini: Boolean(process.env.GEMINI_API_KEY || process.env.GOOGLE_API_KEY),
      pexels: Boolean(process.env.PEXELS_API_KEY),
      youtube: Boolean(
        process.env.YOUTUBE_CLIENT_ID &&
          process.env.YOUTUBE_CLIENT_SECRET &&
          process.env.YOUTUBE_REFRESH_TOKEN
      ),
      ffmpeg: hasBinary("ffmpeg"),
      python: hasBinary(process.env.TUBEFORGE_PYTHON || "python3"),
    },
  });
}
