/** Stage ①: can we score from this camera? Mirrors setup_check.py. */
import { area, KP, type Detection, type Frame } from "./keypoints";
import type { SetupCheckConfig, Station } from "./config";

export const MESSAGES = {
  one_person: "Make sure only you are in front of the camera",
  whole_body: "Move the phone back — your feet/head are cut off",
  angle: "Turn the phone so it sees you from the side",
  low_camera: "Place the phone on the floor",
  steady: "Rest the phone against something",
} as const;
type Check = keyof typeof MESSAGES;

const BODY_PAIRS: [number, number][] = [
  [KP.L_SHOULDER, KP.R_SHOULDER], [KP.L_ELBOW, KP.R_ELBOW], [KP.L_WRIST, KP.R_WRIST],
  [KP.L_HIP, KP.R_HIP], [KP.L_KNEE, KP.R_KNEE], [KP.L_ANKLE, KP.R_ANKLE],
];

export interface SetupStatus {
  passed: boolean;
  message: string | null;
}

export class SetupChecker {
  private streakStart: number | null = null;
  private centres: [number, [number, number]][] = [];
  constructor(public station: Station, private cfg: SetupCheckConfig) {}

  update(frame: Frame): SetupStatus {
    let subject: Detection | null = null;
    for (const d of frame.detections) if (subject === null || area(d) > area(subject)) subject = d;
    const failed = this.firstFailure(frame, subject);
    if (failed !== null) {
      this.streakStart = null; // the motion window keeps filling; only the hold restarts
      return { passed: false, message: MESSAGES[failed] };
    }
    if (this.streakStart === null) this.streakStart = frame.tMs;
    return { passed: frame.tMs - this.streakStart >= this.cfg.hold_s * 1000, message: null };
  }

  private firstFailure(frame: Frame, subject: Detection | null): Check | null {
    if (subject === null) return "one_person";
    if (frame.detections.some((d) => d !== subject && area(d) > this.cfg.other_person_max_area_ratio * area(subject)))
      return "one_person";
    const kp = subject.keypoints;
    if (BODY_PAIRS.some(([a, b]) => Math.max(kp[a][2], kp[b][2]) < this.cfg.min_conf)) return "whole_body";
    const tx = ((kp[KP.L_HIP][0] + kp[KP.R_HIP][0]) / 2 - (kp[KP.L_SHOULDER][0] + kp[KP.R_SHOULDER][0]) / 2) * frame.width;
    const ty = ((kp[KP.L_HIP][1] + kp[KP.R_HIP][1]) / 2 - (kp[KP.L_SHOULDER][1] + kp[KP.R_SHOULDER][1]) / 2) * frame.height;
    const len = Math.hypot(tx, ty);
    if (len === 0) return "whole_body";
    if ((Math.abs(kp[KP.L_SHOULDER][0] - kp[KP.R_SHOULDER][0]) * frame.width) / len > this.cfg.max_shoulder_sep) return "angle";
    if ((Math.atan2(Math.abs(ty), Math.abs(tx)) * 180) / Math.PI > this.cfg.max_start_torso_angle) return "low_camera";
    return this.steady(frame, subject) ? null : "steady";
  }

  private steady(frame: Frame, s: Detection): boolean {
    this.centres.push([frame.tMs, [(s.box[0] + s.box[2]) / 2 / frame.width, (s.box[1] + s.box[3]) / 2 / frame.height]]);
    while (frame.tMs - this.centres[0][0] > this.cfg.hold_s * 1000) this.centres.shift();
    const xs = this.centres.map((c) => c[1][0]);
    const ys = this.centres.map((c) => c[1][1]);
    const range = Math.max(Math.max(...xs) - Math.min(...xs), Math.max(...ys) - Math.min(...ys));
    return range <= this.cfg.max_motion;
  }
}
