import { useEffect, useRef, useState } from "react";
import { type CameraPose, loopFrames } from "../camera";
import { defaultRulebook, defaultScoring, type Station } from "../core/config";
import type { Frame } from "../core/keypoints";
import { type AttemptResult, type RepResult, Scorer } from "../core/scorer";
import { ThresholdPhaseModel } from "../core/segmenter";
import { Skeleton } from "./Skeleton";

export function AttemptPage({
  camera, station, age, onDone,
}: { camera: CameraPose; station: Station; age: number | null; onDone: (r: AttemptResult, clip: Blob | null) => void }) {
  const rulebook = defaultRulebook();
  const cfg = defaultScoring();
  const scorer = useRef(new Scorer(station, new ThresholdPhaseModel(station, cfg), rulebook, cfg));
  const [frame, setFrame] = useState<Frame | null>(null);
  const [count, setCount] = useState(0);
  const [last, setLast] = useState<RepResult | null>(null);
  const [left, setLeft] = useState(cfg.attempt_s);

  useEffect(() => {
    const chunks: Blob[] = [];
    const rec = camera.stream ? new MediaRecorder(camera.stream, { mimeType: "video/webm" }) : null;
    rec?.addEventListener("dataavailable", (e) => chunks.push(e.data));
    rec?.start(1000);
    const started = performance.now();
    const stopLoop = loopFrames(camera, (f) => {
      setFrame(f);
      const u = scorer.current.process(f);
      setCount(u.count);
      if (u.lastRep) setLast(u.lastRep);
    });
    const tick = setInterval(() => {
      const remaining = Math.max(0, cfg.attempt_s - (performance.now() - started) / 1000);
      setLeft(Math.ceil(remaining));
      if (remaining <= 0) {
        clearInterval(tick);
        stopLoop();
        const finish = () => onDone(scorer.current.finish(age), chunks.length ? new Blob(chunks, { type: "video/webm" }) : null);
        if (rec && rec.state !== "inactive") { rec.addEventListener("stop", finish); rec.stop(); } else finish();
      }
    }, 250);
    return () => { clearInterval(tick); stopLoop(); };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const reason = last && last.verdict.result !== "valid"
    ? last.verdict.result === "unclear" ? "Unclear" : last.verdict.reasons.map((c) => rulebook[station].find((r) => r.code === c)?.reason ?? c).join(", ")
    : null;
  return (
    <div className="card">
      <Skeleton video={camera.video} frame={frame} />
      <div className="hud"><span className="count">{count}</span><span>{left}s</span></div>
      {reason && <span className="chip">No-count: {reason}</span>}
    </div>
  );
}
