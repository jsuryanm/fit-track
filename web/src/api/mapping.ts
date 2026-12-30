import type { AttemptResult } from "../core/scorer";
import type { components } from "./schema";

export type AttemptCreate = components["schemas"]["AttemptCreate"];

export function attemptToCreate(
  result: AttemptResult,
  opts: { cameraAngle?: "side" | "diagonal" | null; modelVersions?: Record<string, string> } = {},
): AttemptCreate {
  return {
    station: result.station,
    camera_angle: opts.cameraAngle ?? null,
    model_versions: opts.modelVersions ?? {},
    reps: result.reps.map((r) => ({
      rep_no: r.index,
      result: r.verdict.result,
      reasons: r.verdict.reasons,
      measurements: r.verdict.measurements,
      judge: r.verdict.judge,
      shadow_result: r.shadow ? { ...r.shadow } : null,
      start_ms: r.startMs,
      end_ms: r.endMs,
    })),
  };
}
