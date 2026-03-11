"use client";

import {
  Alert,
  Box,
  Button,
  CircularProgress,
  MenuItem,
  Paper,
  Stack,
  TextField,
  Typography,
} from "@mui/material";
import { useMemo, useState } from "react";

type JsonObject = Record<string, unknown>;

const TASK_TYPES = ["T1", "T2", "T3", "T4", "T5", "T6", "T7"];
const COMPLEXITIES = ["C1", "C2", "C3", "C4", "C5"];

export default function Page() {
  const [objective, setObjective] = useState("Fix failing integration tests for model routing");
  const [taskType, setTaskType] = useState("T2");
  const [complexity, setComplexity] = useState("C3");
  const [routeResult, setRouteResult] = useState<JsonObject | null>(null);
  const [runResult, setRunResult] = useState<JsonObject | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loadingRoute, setLoadingRoute] = useState(false);
  const [loadingRun, setLoadingRun] = useState(false);

  const canSubmit = useMemo(() => objective.trim().length > 0, [objective]);

  async function previewRoute() {
    setLoadingRoute(true);
    setError(null);
    try {
      const response = await fetch("/api/agent/route", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          text: objective,
          taskType,
          complexity,
        }),
      });
      const payload = (await response.json()) as { route?: JsonObject; error?: string; details?: string };
      if (!response.ok) {
        throw new Error(payload.details || payload.error || "Route request failed");
      }
      setRouteResult(payload.route ?? null);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Unknown route error");
    } finally {
      setLoadingRoute(false);
    }
  }

  async function runAgent() {
    setLoadingRun(true);
    setError(null);
    try {
      const response = await fetch("/api/agent/run", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          objective,
          taskType,
          complexity,
        }),
      });
      const payload = (await response.json()) as { run?: JsonObject; error?: string; details?: string };
      if (!response.ok) {
        throw new Error(payload.details || payload.error || "Run request failed");
      }
      setRunResult(payload.run ?? null);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Unknown run error");
    } finally {
      setLoadingRun(false);
    }
  }

  return (
    <Box sx={{ maxWidth: 1080, mx: "auto", py: 4, px: 2 }}>
      <Stack spacing={3}>
        <Paper sx={{ p: 3 }}>
          <Stack spacing={2}>
            <Typography variant="h4">Agent Console MVP</Typography>
            <Typography variant="body2" color="text.secondary">
              Minimal UI for Core Orchestrator: route preview and contract run.
            </Typography>

            <TextField
              label="Objective"
              value={objective}
              onChange={(event) => setObjective(event.target.value)}
              multiline
              minRows={3}
              fullWidth
            />

            <Stack direction={{ xs: "column", sm: "row" }} spacing={2}>
              <TextField
                label="Task Type"
                value={taskType}
                onChange={(event) => setTaskType(event.target.value)}
                select
                fullWidth
              >
                {TASK_TYPES.map((item) => (
                  <MenuItem key={item} value={item}>
                    {item}
                  </MenuItem>
                ))}
              </TextField>

              <TextField
                label="Complexity"
                value={complexity}
                onChange={(event) => setComplexity(event.target.value)}
                select
                fullWidth
              >
                {COMPLEXITIES.map((item) => (
                  <MenuItem key={item} value={item}>
                    {item}
                  </MenuItem>
                ))}
              </TextField>
            </Stack>

            <Stack direction={{ xs: "column", sm: "row" }} spacing={2}>
              <Button variant="outlined" onClick={previewRoute} disabled={!canSubmit || loadingRoute}>
                {loadingRoute ? <CircularProgress size={18} /> : "Preview Route"}
              </Button>
              <Button variant="contained" onClick={runAgent} disabled={!canSubmit || loadingRun}>
                {loadingRun ? <CircularProgress size={18} /> : "Run Agent"}
              </Button>
            </Stack>

            {error ? <Alert severity="error">{error}</Alert> : null}
          </Stack>
        </Paper>

        <Paper sx={{ p: 3 }}>
          <Typography variant="h6" sx={{ mb: 1 }}>
            Route Result
          </Typography>
          <Box component="pre" sx={{ m: 0, fontSize: 13, overflowX: "auto" }}>
            {JSON.stringify(routeResult, null, 2)}
          </Box>
        </Paper>

        <Paper sx={{ p: 3 }}>
          <Typography variant="h6" sx={{ mb: 1 }}>
            Run Result
          </Typography>
          <Box component="pre" sx={{ m: 0, fontSize: 13, overflowX: "auto" }}>
            {JSON.stringify(runResult, null, 2)}
          </Box>
        </Paper>
      </Stack>
    </Box>
  );
}
