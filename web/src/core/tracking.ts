/** Stage ③: Subject Lock. By track id when detections carry one, otherwise box prediction + IoU. */
import type { ScoringConfig } from "./config";
import { area, type Detection, type Frame } from "./keypoints";

function iou(a: number[], b: number[]): number {
  const x1 = Math.max(a[0], b[0]);
  const y1 = Math.max(a[1], b[1]);
  const x2 = Math.min(a[2], b[2]);
  const y2 = Math.min(a[3], b[3]);
  const inter = Math.max(0, x2 - x1) * Math.max(0, y2 - y1);
  const union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter;
  return union > 0 ? inter / union : 0;
}

export class SubjectLock {
  lostMsTotal = 0;
  private lostMs: number;
  private iouMin: number;
  private box: number[] | null = null;
  private vel = [0, 0, 0, 0];
  private id: number | null = null;
  private tSeen = 0;
  private tPrev = 0;
  constructor(cfg: ScoringConfig) {
    this.lostMs = cfg.subject_lost_s * 1000;
    this.iouMin = cfg.iou_min;
  }

  lock(frame: Frame): boolean {
    if (frame.detections.length === 0) return false;
    const score = (d: Detection) => area(d) * (1 - Math.abs((d.box[0] + d.box[2]) / 2 / frame.width - 0.5));
    let best = frame.detections[0];
    for (const d of frame.detections) if (score(d) > score(best)) best = d;
    this.box = [...best.box];
    this.id = best.trackId;
    this.vel = [0, 0, 0, 0];
    this.tSeen = this.tPrev = frame.tMs;
    return true;
  }

  update(frame: Frame): Detection | null {
    if (this.box === null) throw new Error("call lock() first");
    const found = this.match(frame);
    if (found === null) {
      this.lostMsTotal += frame.tMs - this.tPrev;
    } else {
      const dt = Math.max(1, frame.tMs - this.tSeen);
      const within = frame.tMs - this.tSeen <= this.lostMs;
      this.vel = within ? found.box.map((v, i) => (v - this.box![i]) / dt) : [0, 0, 0, 0];
      this.box = [...found.box];
      this.id = found.trackId;
      this.tSeen = frame.tMs;
    }
    this.tPrev = frame.tMs;
    return found;
  }

  private predicted(tMs: number): number[] {
    const gap = tMs - this.tSeen;
    return gap <= this.lostMs ? this.box!.map((v, i) => v + this.vel[i] * gap) : this.box!;
  }

  private match(frame: Frame): Detection | null {
    if (this.id !== null) for (const d of frame.detections) if (d.trackId === this.id) return d;
    const pred = this.predicted(frame.tMs);
    let best: Detection | null = null;
    let bestIou = this.iouMin;
    for (const d of frame.detections) {
      const v = iou(pred, d.box);
      if (v >= bestIou) [best, bestIou] = [d, v];
    }
    return best;
  }
}
