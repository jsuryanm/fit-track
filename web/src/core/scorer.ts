/** The Scorer: frames in, Valid Reps and Station Points out. Mirrors scoring.py (the source of truth). */
import type { Rulebook, ScoringConfig, Station } from "./config";
import { frameFeatures } from "./features";
import { judgeRep, type LearnedJudge, type RepVerdict } from "./judge";
import type { Frame } from "./keypoints";
import { stationPoints } from "./points";
import { RepSegmenter, settleEnd, type PhaseModel, type RepSpan } from "./segmenter";
import { SubjectLock } from "./tracking";

const HALF_REP_REASON: Record<Station, string> = { push_up: "P2", sit_up: "S1" };

export interface RepResult {
  index: number;
  startMs: number;
  endMs: number;
  verdict: RepVerdict;
  shadow: RepVerdict | null;
}
export interface FrameUpdate {
  count: number;
  lastRep: RepResult | null;
  subjectFound: boolean;
}
export interface AttemptResult {
  station: Station;
  validReps: number;
  noCounts: number;
  unclearReps: number;
  reps: RepResult[];
  stationPoints: number | null;
  repsToNext: number | null;
  lostMs: number;
}

export class Scorer {
  private lock: SubjectLock;
  private segmenter: RepSegmenter;
  private locked = false;
  private t0: number | null = null;
  private times: number[] = [];
  private feats: number[][] = [];
  private reps: RepResult[] = [];
  private pending: RepSpan | null = null;
  private settleMs: number;

  constructor(
    private station: Station,
    private phaseModel: PhaseModel,
    private rulebook: Rulebook,
    private cfg: ScoringConfig,
    private learnedJudge: LearnedJudge | null = null,
  ) {
    this.lock = new SubjectLock(cfg.subject_lost_s);
    this.segmenter = new RepSegmenter(station, cfg.min_phase_frames);
    this.settleMs = (cfg.window_s * 1000) / 4;
  }

  get count(): number {
    return this.reps.filter((r) => r.verdict.result === "valid").length;
  }

  process(frame: Frame): FrameUpdate {
    if (this.t0 === null) this.t0 = frame.tMs;
    if (frame.tMs - this.t0 > this.cfg.attempt_s * 1000) return { count: this.count, lastRep: null, subjectFound: true };
    if (!this.locked) {
      this.locked = this.lock.lock(frame);
      if (!this.locked) return { count: this.count, lastRep: null, subjectFound: false };
    }
    const det = this.lock.update(frame);
    if (det === null) return { count: this.count, lastRep: null, subjectFound: false };

    this.times.push(frame.tMs);
    this.feats.push(frameFeatures(det.keypoints));
    const window = this.feats.slice(this.windowStart(frame.tMs));
    let closed: RepResult | null = null;
    const span = this.segmenter.update(frame.tMs, this.phaseModel.predict(window));
    if (span !== null) {
      closed = this.flush(); // a new Rep can only close after the previous one has
      this.pending = span;
    }
    if (this.pending !== null && frame.tMs - this.pending.endMs >= this.settleMs) closed = this.flush();
    return { count: this.count, lastRep: closed, subjectFound: true };
  }

  finish(age: number | null): AttemptResult {
    this.flush();
    const count = (r: string) => this.reps.filter((x) => x.verdict.result === r).length;
    const valid = count("valid");
    const pts = age === null ? null : stationPoints(this.station, age, valid);
    return {
      station: this.station,
      validReps: valid,
      noCounts: count("no_count"),
      unclearReps: count("unclear"),
      reps: [...this.reps],
      stationPoints: pts ? pts.points : null,
      repsToNext: pts ? pts.repsToNext : null,
      lostMs: this.lock.lostMsTotal,
    };
  }

  private windowStart(tMs: number): number {
    let i = this.times.length - 1;
    while (i > 0 && tMs - this.times[i - 1] <= this.cfg.window_s * 1000) i -= 1;
    return i;
  }

  private flush(): RepResult | null {
    const span = this.pending;
    this.pending = null;
    return span === null ? null : this.close(span);
  }

  private close(span: RepSpan): RepResult {
    const end = settleEnd(this.station, this.feats, this.times, span, this.settleMs);
    const feats = this.feats.slice(span.startIdx, end + 1);
    let verdict = judgeRep(this.station, feats, this.rulebook, this.cfg.min_conf, this.cfg.unclear_frac);
    if (!span.reachedBottom && verdict.result === "valid")
      verdict = { result: "no_count", reasons: [HALF_REP_REASON[this.station]], measurements: verdict.measurements, judge: "rules" };
    const shadow = this.learnedJudge ? this.learnedJudge.judge(this.station, feats) : null;
    const rep: RepResult = { index: this.reps.length, startMs: span.startMs, endMs: this.times[end], verdict, shadow };
    this.reps.push(rep);
    return rep;
  }
}
