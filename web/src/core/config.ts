/** Rulebook and thresholds. The JSON files in ./data are generated from configs/*.yaml (`make fixtures`). */
import rulebookJson from "./data/rulebook.json";
import scoringJson from "./data/scoring.json";
import setupCheckJson from "./data/setup_check.json";

export type Station = "push_up" | "sit_up";

export interface Rule {
  code: string;
  reason: string;
  feature: string;
  at: "top" | "bottom" | "any";
  op: "lt" | "gt" | "outside";
  value: number | [number, number];
}
export type Rulebook = Record<Station, Rule[]>;

export interface DriveRef {
  feature: string;
  top: number;
  bottom: number;
}

export interface ScoringConfig {
  attempt_s: number;
  min_phase_frames: number;
  subject_lost_s: number;
  window_s: number;
  min_conf: number;
  unclear_frac: number;
  drive: Record<Station, DriveRef>;
  top_below: number;
  bottom_above: number;
  move_eps: number;
  phase_window_frames: number;
  settle_frac: number;
  iou_min: number;
  judge_threshold: number;
  half_rep_reason: Record<Station, string>;
}

/** How long after a Rep's span its end may settle back to the start position (Python: ScoringConfig.settle_ms). */
export const settleMs = (cfg: ScoringConfig): number => cfg.window_s * 1000 * cfg.settle_frac;

export interface SetupCheckConfig {
  min_conf: number;
  hold_s: number;
  other_person_max_area_ratio: number;
  max_shoulder_sep: number;
  max_start_torso_angle: number;
  max_motion: number;
}

export function ruleFails(rule: Rule, measured: number): boolean {
  if (rule.op === "lt") return measured < (rule.value as number);
  if (rule.op === "gt") return measured > (rule.value as number);
  const [low, high] = rule.value as [number, number];
  return measured < low || measured > high;
}

export const defaultRulebook = (): Rulebook => rulebookJson as Rulebook;
export const defaultScoring = (): ScoringConfig => scoringJson as ScoringConfig;
export const defaultSetupCheck = (): SetupCheckConfig => setupCheckJson as SetupCheckConfig;
