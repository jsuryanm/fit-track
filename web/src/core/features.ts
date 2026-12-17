/** Per-frame features, torso-normalised, on the body side nearer the camera. Mirrors features.py. */
import { KP } from "./keypoints";

export const FEATURE_NAMES = [
  "elbow_angle",
  "body_line_angle",
  "hip_knee_angle",
  "torso_floor_angle",
  "shoulder_above_elbow",
  "elbow_knee_dist",
  "wrist_chest_dist",
  "conf_min",
] as const;
export const F: Record<string, number> = Object.fromEntries(FEATURE_NAMES.map((n, i) => [n, i]));

type Pt = [number, number];
const JOINTS = ["SHOULDER", "ELBOW", "WRIST", "HIP", "KNEE", "ANKLE"] as const;
const sideIdx = (side: "left" | "right") => JOINTS.map((j) => KP[`${side === "left" ? "L" : "R"}_${j}` as keyof typeof KP]);

const norm = (v: Pt) => Math.hypot(v[0], v[1]);
const sub = (a: Pt, b: Pt): Pt => [a[0] - b[0], a[1] - b[1]];

export function angle(a: Pt, b: Pt, c: Pt): number {
  const v1 = sub(a, b);
  const v2 = sub(c, b);
  const denom = norm(v1) * norm(v2);
  if (denom === 0) return 0;
  const cos = (v1[0] * v2[0] + v1[1] * v2[1]) / denom;
  return (Math.acos(Math.min(1, Math.max(-1, cos))) * 180) / Math.PI;
}

export function nearSide(kp: number[][]): "left" | "right" {
  const mean = (idx: number[]) => idx.reduce((s, i) => s + kp[i][2], 0) / idx.length;
  return mean(sideIdx("left")) > mean(sideIdx("right")) ? "left" : "right";
}

export function frameFeatures(kp: number[][]): number[] {
  const idx = sideIdx(nearSide(kp));
  const p: Record<string, Pt> = {};
  JOINTS.forEach((j, k) => (p[j] = [kp[idx[k]][0], kp[idx[k]][1]]));
  const torso = norm(sub(p.SHOULDER, p.HIP)) || 1e-6;
  const [dx, dy] = sub(p.SHOULDER, p.HIP);
  const torsoFloor = (Math.atan2(Math.abs(dy), Math.abs(dx)) * 180) / Math.PI;
  const chest: Pt = [
    p.SHOULDER[0] + (p.HIP[0] - p.SHOULDER[0]) / 3,
    p.SHOULDER[1] + (p.HIP[1] - p.SHOULDER[1]) / 3,
  ];
  return [
    angle(p.SHOULDER, p.ELBOW, p.WRIST),
    angle(p.SHOULDER, p.HIP, p.KNEE),
    angle(p.HIP, p.KNEE, p.ANKLE),
    torsoFloor,
    (p.ELBOW[1] - p.SHOULDER[1]) / torso,
    norm(sub(p.ELBOW, p.KNEE)) / torso,
    norm(sub(p.WRIST, chest)) / torso,
    Math.min(...idx.map((i) => kp[i][2])),
  ];
}
