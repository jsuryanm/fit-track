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

export interface ScoringConfig {
  attempt_s: number;
  min_phase_frames: number;
  subject_lost_s: number;
  window_s: number;
  min_conf: number;
  unclear_frac: number;
}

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
