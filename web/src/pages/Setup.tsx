import { useEffect, useRef, useState } from "react";
import { type CameraPose, loopFrames } from "../camera";
import { defaultSetupCheck, type Station } from "../core/config";
import type { Frame } from "../core/keypoints";
import { SetupChecker, type SetupStatus } from "../core/setupCheck";
import { Skeleton } from "./Skeleton";

export function SetupPage({ camera, station, onStart }: { camera: CameraPose; station: Station; onStart: () => void }) {
  const [status, setStatus] = useState<SetupStatus>({ passed: false, message: "Get into the start position" });
  const [frame, setFrame] = useState<Frame | null>(null);
  const [count, setCount] = useState<number | null>(null);
  const checker = useRef(new SetupChecker(station, defaultSetupCheck()));

  useEffect(() => loopFrames(camera, (f) => { setFrame(f); setStatus(checker.current.update(f)); }), [camera]);

  useEffect(() => {
    if (count === null) return;
    if (count === 0) return onStart();
    const t = setTimeout(() => setCount(count - 1), 1000);
    return () => clearTimeout(t);
  }, [count, onStart]);

  return (
    <div className="card">
      <Skeleton video={camera.video} frame={frame} />
      {count !== null ? (
        <div className="big">{count || "Go"}</div>
      ) : (
        <>
          <p className={status.passed ? "ok" : "warn"}>{status.passed ? "Camera looks good" : (status.message ?? "Hold still…")}</p>
          <button disabled={!status.passed} onClick={() => setCount(3)}>Start</button>
        </>
      )}
    </div>
  );
}
