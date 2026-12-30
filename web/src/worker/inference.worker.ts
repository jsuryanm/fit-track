/** Runs pose off the main thread and lowers the input size when it can't keep 15 fps. */
import { OnnxPose } from "./onnxPose";

const SIZES = [640, 512, 384, 320];
let pose: OnnxPose | null = null;
let ema = 0; // smoothed ms per frame

self.onmessage = async (e: MessageEvent) => {
  const msg = e.data;
  try {
    if (msg.type === "init") {
      pose = await OnnxPose.create(msg.modelUrl);
      (self as any).postMessage({ type: "ready" });
    } else if (msg.type === "frame" && pose) {
      const t = performance.now();
      const detections = await pose.detect(msg.bitmap);
      const width = msg.bitmap.width;
      const height = msg.bitmap.height;
      msg.bitmap.close();
      ema = ema ? 0.9 * ema + 0.1 * (performance.now() - t) : performance.now() - t;
      if (ema > 1000 / 15 && pose.imgsz > SIZES[SIZES.length - 1]) {
        pose.imgsz = SIZES[SIZES.indexOf(pose.imgsz) + 1];
        ema = 0;
      }
      (self as any).postMessage({ type: "frame", id: msg.id, tMs: msg.tMs, detections, width, height, fps: ema ? 1000 / ema : 0, imgsz: pose.imgsz });
    }
  } catch (err) {
    (self as any).postMessage({ type: "error", message: String(err) });
  }
};
