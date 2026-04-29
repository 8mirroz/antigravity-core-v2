import { NextResponse } from "next/server";

import { runSwarmctl } from "../../../../lib/agent-os";

export const runtime = "nodejs";

type RouteRequest = {
  text: string;
  taskType?: string;
  complexity?: string;
  tokenBudget?: number;
  costBudget?: number;
};

export async function POST(request: Request) {
  let body: RouteRequest;
  try {
    body = (await request.json()) as RouteRequest;
  } catch {
    return NextResponse.json({ error: "Invalid JSON payload" }, { status: 400 });
  }

  if (!body.text?.trim()) {
    return NextResponse.json({ error: "`text` is required" }, { status: 400 });
  }

  const args = ["route", body.text];
  if (body.taskType) {
    args.push("--task-type", body.taskType);
  }
  if (body.complexity) {
    args.push("--complexity", body.complexity);
  }
  if (typeof body.tokenBudget === "number") {
    args.push("--token-budget", String(body.tokenBudget));
  }
  if (typeof body.costBudget === "number") {
    args.push("--cost-budget", String(body.costBudget));
  }

  const result = await runSwarmctl(args);
  if (!result.ok) {
    return NextResponse.json(
      {
        error: "Failed to resolve route",
        details: result.stderr || result.stdout,
      },
      { status: 500 },
    );
  }

  return NextResponse.json({ route: result.payload });
}
