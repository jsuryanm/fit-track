/** Stage ⑤: decide whether one Rep is valid, a No-count (with reasons), or unclear. Mirrors judge.py. */
import { F } from "./features";
import { ruleFails, type Rule, type Rulebook, type Station } from "./config";

export type Result = "valid" | "no_count" | "unclear";
export interface RepVerdict {
  result: Result;
  reasons: string[];
  measurements: Record<string, number>;
  judge: "rules" | "learned";
}
export interface LearnedJudge {
  judge(station: Station, feats: number[][]): RepVerdict;
}

const DRIVE: Record<Station, [string, "max" | "min"]> = {
  push_up: ["elbow_angle", "max"],
  sit_up: ["torso_floor_angle", "min"],
};

const round3 = (x: number) => Math.round(x * 1000) / 1000;
const argmax = (a: number[]) => a.reduce((best, v, i) => (v > a[best] ? i : best), 0);
const argmin = (a: number[]) => a.reduce((best, v, i) => (v < a[best] ? i : best), 0);

function measure(rule: Rule, feats: number[][], top: number, bottom: number): number {
  const col = feats.map((r) => r[F[rule.feature]]);
  if (rule.at === "top") return col[top];
  if (rule.at === "bottom") return col[bottom];
  const lo = Math.min(...col);
  const hi = Math.max(...col);
  if (rule.op === "lt") return lo;
  if (rule.op === "gt") return hi;
  const [low, high] = rule.value as [number, number];
  return low - lo > hi - high ? lo : hi;
}

export function judgeRep(
  station: Station,
  feats: number[][],
  rulebook: Rulebook,
  minConf: number,
  unclearFrac: number,
): RepVerdict {
  const confident = feats.filter((r) => r[F.conf_min] >= minConf);
  if (feats.length === 0 || 1 - confident.length / feats.length > unclearFrac)
    return { result: "unclear", reasons: [], measurements: {}, judge: "rules" };
  const [driveName, topIs] = DRIVE[station];
  const drive = confident.map((r) => r[F[driveName]]);
  let top = argmax(drive);
  let bottom = argmin(drive);
  if (topIs === "min") [top, bottom] = [bottom, top];

  const reasons: string[] = [];
  const measurements: Record<string, number> = {};
  for (const rule of rulebook[station]) {
    const value = measure(rule, confident, top, bottom);
    if (ruleFails(rule, value)) {
      if (!reasons.includes(rule.code)) {
        reasons.push(rule.code);
        measurements[rule.code] = round3(value);
      }
    } else if (!(rule.code in measurements)) {
      measurements[rule.code] = round3(value);
    }
  }
  return { result: reasons.length ? "no_count" : "valid", reasons, measurements, judge: "rules" };
}
