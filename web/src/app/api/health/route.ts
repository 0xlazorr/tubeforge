import { execSync } from "node:child_process";
import { NextResponse } from "next/server";

function hasBinary(cmd: string): boolean {
  try {
    execSync(`command -v ${cmd}`, { stdio: "ignore" });
    return true;
  } catch {
    return false;
  }
}

export async function GET() {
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
