import { spawn } from "node:child_process";
import path from "node:path";
import { isValidJobId } from "@/lib/security";
import { getJobsDir, getRepoRoot } from "@/lib/store";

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

const MAX_STAGE_TIMEOUT_MS = 5 * 60 * 1000;

export interface RunResult {
  exitCode: number;
  stdout: string;
  stderr: string;
}

export function getPipelineDir(): string {
  return process.env.TUBEFORGE_PIPELINE_DIR
    ? path.resolve(process.env.TUBEFORGE_PIPELINE_DIR)
    : path.join(getRepoRoot(), "pipeline");
}

export function runPipelineStage(
  jobId: string,
  stage: string,
  liveUpload = false
): Promise<RunResult> {
  if (!isValidJobId(jobId)) {
    return Promise.resolve({
      exitCode: 1,
      stdout: "",
      stderr: "Invalid job ID.",
    });
  }
  if (!ALLOWED_STAGES.has(stage)) {
    return Promise.resolve({
      exitCode: 1,
      stdout: "",
      stderr: "Unsupported pipeline stage.",
    });
  }

  return new Promise((resolve) => {
    const pythonBin = process.env.TUBEFORGE_PYTHON || "python3";
    const pipelineDir = getPipelineDir();
    const jobsDir = getJobsDir();

    const args = [
      "-m",
      "tubeforge.cli",
      "run",
      jobId,
      "--stage",
      stage,
      "--jobs-dir",
      jobsDir,
    ];
    if (liveUpload) {
      args.push("--live");
    }

    const child = spawn(pythonBin, args, {
      cwd: getRepoRoot(),
      shell: false,
      env: {
        ...process.env,
        PYTHONPATH: pipelineDir,
      },
    });

    let stdout = "";
    let stderr = "";
    let settled = false;

    const timer = setTimeout(() => {
      if (!settled) {
        settled = true;
        child.kill("SIGTERM");
        resolve({
          exitCode: 124,
          stdout,
          stderr: "Pipeline stage timed out.",
        });
      }
    }, MAX_STAGE_TIMEOUT_MS);

    child.stdout.on("data", (chunk: Buffer) => {
      stdout += chunk.toString("utf-8");
    });
    child.stderr.on("data", (chunk: Buffer) => {
      stderr += chunk.toString("utf-8");
    });
    child.on("error", () => {
      if (!settled) {
        settled = true;
        clearTimeout(timer);
        resolve({ exitCode: 1, stdout, stderr: "Failed to launch pipeline runner." });
      }
    });
    child.on("close", (code) => {
      if (!settled) {
        settled = true;
        clearTimeout(timer);
        resolve({ exitCode: code ?? 1, stdout, stderr });
      }
    });
  });
}
