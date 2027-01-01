import { spawn } from "node:child_process";
import path from "node:path";
import { getJobsDir, getRepoRoot } from "@/lib/store";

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
      env: {
        ...process.env,
        PYTHONPATH: pipelineDir,
      },
    });

    let stdout = "";
    let stderr = "";

    child.stdout.on("data", (chunk: Buffer) => {
      stdout += chunk.toString("utf-8");
    });
    child.stderr.on("data", (chunk: Buffer) => {
      stderr += chunk.toString("utf-8");
    });
    child.on("error", (err) => {
      resolve({ exitCode: 1, stdout, stderr: `${stderr}\n${err.message}` });
    });
    child.on("close", (code) => {
      resolve({ exitCode: code ?? 1, stdout, stderr });
    });
  });
}
