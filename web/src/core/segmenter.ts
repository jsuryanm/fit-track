/** Stage ④: phase model and Rep segmenter. Mirrors segmenter.py. */
import { F } from "./features";
import type { Station } from "./config";

export type Phase = "top" | "going_down" | "bottom" | "going_up";
export interface PhaseModel {
  predict(window: number[][]): Phase;
}
export interface RepSpan {
  startMs: number;
  endMs: number;
  startIdx: number;
  endIdx: number;
  reachedBottom: boolean;
}

const DRIVE: Record<Station, [string, number, number]> = {
  push_up: ["elbow_angle", 178.0, 70.0],
  sit_up: ["torso_floor_angle", 4.0, 82.0],
};
const TOP_BELOW = 0.35;
const BOTTOM_ABOVE = 0.75;
const MOVE_EPS = 0.03;

export class ThresholdPhaseModel implements PhaseModel {
  private col: string;
  private topRef: number;
  private bottomRef: number;
  constructor(station: Station) {
    [this.col, this.topRef, this.bottomRef] = DRIVE[station];
  }
  private depth(x: number): number {
    return Math.min(1, Math.max(0, (x - this.topRef) / (this.bottomRef - this.topRef)));
  }
  predict(window: number[][]): Phase {
    const p = window.slice(-45).map((r) => this.depth(r[F[this.col]]));
    const last = p[p.length - 1];
    if (last < TOP_BELOW) return "top";
    if (last > BOTTOM_ABOVE) return "bottom";
    let moved = -1;
    for (let i = 0; i < p.length; i++) if (Math.abs(p[i] - last) > MOVE_EPS) moved = i;
    if (moved === -1) return "going_down";
    return last > p[moved] ? "going_down" : "going_up";
  }
}

type Mark = [number, number]; // [tMs, frame index]

export class RepSegmenter {
  private idx = -1;
  private phase: Phase = "top";
  private cand: Phase | null = null;
  private candN = 0;
  private start: Mark | null = null;
  private lastUp: Mark | null = null;
  private bottom = false;
  private lastTop: Mark = [0, 0];
  constructor(_station: Station, private minPhaseFrames = 3) {}

  update(tMs: number, phase: Phase): RepSpan | null {
    this.idx += 1;
    if (phase === "top") this.lastTop = [tMs, this.idx];
    if (phase === this.phase) {
      this.cand = null;
      this.candN = 0;
      if (this.phase === "going_up" && this.start !== null) this.lastUp = [tMs, this.idx];
      return null;
    }
    this.candN = phase === this.cand ? this.candN + 1 : 1;
    this.cand = phase;
    return this.candN >= this.minPhaseFrames ? this.enter(phase, tMs) : null;
  }

  private enter(phase: Phase, tMs: number): RepSpan | null {
    let span: RepSpan | null = null;
    if (this.start !== null && this.lastUp !== null && this.phase === "going_up") {
      span = {
        startMs: this.start[0], endMs: this.lastUp[0],
        startIdx: this.start[1], endIdx: this.lastUp[1], reachedBottom: this.bottom,
      };
      this.start = this.lastUp = null;
      this.bottom = false;
    }
    this.phase = phase;
    this.cand = null;
    this.candN = 0;
    if (phase === "going_down" && this.start === null) this.start = this.lastTop;
    if (phase === "bottom") {
      this.bottom = true;
      if (this.start === null) this.start = this.lastTop;
    }
    if (phase === "going_up") this.lastUp = [tMs, this.idx];
    if (phase === "top" && this.start !== null && span === null) {
      this.start = this.lastUp = null;
      this.bottom = false;
    }
    return span;
  }
}

/** Frame index where the Rep really ends: closest to the start position within windowMs after the span. */
export function settleEnd(station: Station, feats: number[][], times: number[], span: RepSpan, windowMs: number): number {
  const [col, topRef] = DRIVE[station];
  let hi = span.endIdx;
  while (hi < feats.length - 1 && times[hi + 1] - times[span.endIdx] <= windowMs) hi += 1;
  let best = span.endIdx;
  let bestDist = Math.abs(feats[best][F[col]] - topRef);
  for (let i = span.endIdx + 1; i <= hi; i++) {
    const d = Math.abs(feats[i][F[col]] - topRef);
    if (d < bestDist) [best, bestDist] = [i, d];
  }
  return best;
}
