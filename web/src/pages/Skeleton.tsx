import { useEffect, useRef } from "react";
import type { Frame } from "../core/keypoints";

const EDGES = [[5, 6], [5, 7], [7, 9], [6, 8], [8, 10], [5, 11], [6, 12], [11, 12], [11, 13], [13, 15], [12, 14], [14, 16]];

/** The camera image with the Subject's skeleton drawn over it. */
export function Skeleton({ video, frame }: { video: HTMLVideoElement | null; frame: Frame | null }) {
  const ref = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    const canvas = ref.current;
    if (!canvas || !frame || !frame.detections.length) return;
    canvas.width = frame.width;
    canvas.height = frame.height;
    const ctx = canvas.getContext("2d")!;
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    const best = frame.detections.reduce((a, d) => ((d.box[2] - d.box[0]) * (d.box[3] - d.box[1]) > (a.box[2] - a.box[0]) * (a.box[3] - a.box[1]) ? d : a));
    ctx.lineWidth = 4;
    ctx.strokeStyle = "#22c55e";
    for (const [a, b] of EDGES) {
      const p = best.keypoints[a];
      const q = best.keypoints[b];
      if (p[2] < 0.5 || q[2] < 0.5) continue;
      ctx.beginPath();
      ctx.moveTo(p[0], p[1]);
      ctx.lineTo(q[0], q[1]);
      ctx.stroke();
    }
  }, [frame]);
  return (
    <div className="stage">
      <video ref={(el) => { if (el && video && el.srcObject !== video.srcObject) { el.srcObject = video.srcObject; el.muted = true; el.playsInline = true; void el.play(); } }} />
      <canvas ref={ref} />
    </div>
  );
}
