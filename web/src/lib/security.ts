import crypto from "node:crypto";
import { NextResponse } from "next/server";

export const JOB_ID_REGEX = /^[a-zA-Z0-9][a-zA-Z0-9_-]{0,79}$/;
export const ISO_UTC_REGEX =
  /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})$/;

const PRIVACY_PATTERNS: Array<[string, RegExp]> = [
  ["email address", /\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b/],
  ["macOS home path", /\/Users\/[A-Za-z0-9._-]+/],
  ["Linux home path", /\/home\/[A-Za-z0-9._-]+/],
  ["Windows home path", /[A-Za-z]:\\Users\\[A-Za-z0-9._-]+/],
  ["Google API key", /\bAIza[0-9A-Za-z_-]{20,}\b/],
  [
    "GitHub token",
    /\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b/,
  ],
  ["OAuth token", /\bya29\.[0-9A-Za-z_-]{20,}\b/],
  ["Secret API key", /\bsk-[A-Za-z0-9_-]{20,}\b/],
  [
    "Private key block",
    /-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----/,
  ],
];

const PROHIBITED_IP_PATTERNS: Array<[string, RegExp]> = [
  ["Disney", /\bdisney\b/i],
  ["Pixar", /\bpixar\b/i],
  ["Studio Ghibli", /\bghibli\b/i],
  ["Marvel", /\bmarvel\b/i],
  ["Bandai", /\bbandai\b/i],
  ["DreamWorks", /\bdreamworks\b/i],
  ["Nintendo", /\bnintendo\b/i],
];

export function isValidJobId(id: string): boolean {
  return JOB_ID_REGEX.test(id);
}

function timingSafeCompare(a: string, b: string): boolean {
  const bufA = Buffer.from(a, "utf-8");
  const bufB = Buffer.from(b, "utf-8");
  if (bufA.length !== bufB.length) {
    return false;
  }
  return crypto.timingSafeEqual(bufA, bufB);
}

export function authorizeApiRequest(request: Request): NextResponse | null {
  // 1. CSRF / Same-Origin protection for mutating requests
  const method = request.method.toUpperCase();
  if (["POST", "PATCH", "PUT", "DELETE"].includes(method)) {
    const origin = request.headers.get("origin");
    const host = request.headers.get("host");
    if (origin && host) {
      try {
        const originHost = new URL(origin).host;
        if (originHost !== host) {
          return NextResponse.json(
            { error: "Cross-origin request rejected." },
            { status: 403 }
          );
        }
      } catch {
        return NextResponse.json(
          { error: "Malformed Origin header." },
          { status: 403 }
        );
      }
    }
  }

  // 2. Optional API bearer token authentication (when TUBEFORGE_API_TOKEN is set)
  const requiredToken = process.env.TUBEFORGE_API_TOKEN?.trim();
  if (!requiredToken) {
    return null;
  }

  const authHeader = request.headers.get("authorization") || "";
  const bearerToken = authHeader.toLowerCase().startsWith("bearer ")
    ? authHeader.slice(7).trim()
    : "";
  const customHeader = request.headers.get("x-tubeforge-token")?.trim() || "";
  const provided = bearerToken || customHeader;

  if (!provided || !timingSafeCompare(provided, requiredToken)) {
    return NextResponse.json(
      { error: "Unauthorized. Provide a valid TUBEFORGE_API_TOKEN." },
      { status: 401 }
    );
  }

  return null;
}

export function scanPrivacyViolations(texts: string[]): string[] {
  const found = new Set<string>();
  for (const text of texts) {
    if (!text) continue;
    for (const [label, regex] of PRIVACY_PATTERNS) {
      if (regex.test(text)) {
        found.add(label);
      }
    }
  }
  return Array.from(found);
}

export function scanIpViolations(texts: string[]): string[] {
  const found = new Set<string>();
  for (const text of texts) {
    if (!text) continue;
    for (const [label, regex] of PROHIBITED_IP_PATTERNS) {
      if (regex.test(text)) {
        found.add(label);
      }
    }
  }
  return Array.from(found);
}

export function validatePublishAt(value: unknown): {
  valid: boolean;
  normalized: string | null;
} {
  if (value === null || value === undefined || value === "") {
    return { valid: true, normalized: null };
  }
  if (typeof value !== "string") {
    return { valid: false, normalized: null };
  }
  const trimmed = value.trim();
  if (!ISO_UTC_REGEX.test(trimmed)) {
    return { valid: false, normalized: null };
  }
  return { valid: true, normalized: trimmed };
}
