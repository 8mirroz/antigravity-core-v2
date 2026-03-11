import { spawn } from "node:child_process";
import path from "node:path";

export type SwarmctlResult = {
  ok: boolean;
  status: number;
  stdout: string;
  stderr: string;
  payload: unknown;
};

export async function runSwarmctl(args: string[]): Promise<SwarmctlResult> {
  const repoRoot = process.env.AGENT_OS_REPO_ROOT ?? path.resolve(process.cwd(), "../..");
  const scriptPath = path.join(repoRoot, "repos/packages/agent-os/scripts/swarmctl.py");
  const timeoutMs = 120_000;

  const { status, stdout, stderr } = await new Promise<{
    status: number;
    stdout: string;
    stderr: string;
  }>((resolve) => {
    const child = spawn("python3", [scriptPath, ...args], {
      cwd: repoRoot,
      stdio: ["ignore", "pipe", "pipe"],
    });

    let out = "";
    let err = "";
    let timedOut = false;

    const timer = setTimeout(() => {
      timedOut = true;
      child.kill("SIGKILL");
    }, timeoutMs);

    child.stdout.on("data", (chunk) => {
      out += chunk.toString("utf-8");
    });
    child.stderr.on("data", (chunk) => {
      err += chunk.toString("utf-8");
    });

    child.on("close", (code) => {
      clearTimeout(timer);
      if (timedOut) {
        resolve({ status: 124, stdout: out, stderr: err || "swarmctl timed out" });
        return;
      }
      resolve({ status: code ?? 1, stdout: out, stderr: err });
    });
  });

  let payload: unknown = null;
  if (stdout && stdout.trim()) {
    try {
      payload = JSON.parse(stdout);
    } catch {
      payload = { raw: stdout };
    }
  }

  return {
    ok: status === 0,
    status: status ?? 1,
    stdout: stdout ?? "",
    stderr: stderr ?? "",
    payload,
  };
}
