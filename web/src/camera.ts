/** Camera + pose worker. One owner of the stream, used by Setup and the Attempt. */
import type { Frame } from "./core/keypoints";

export class CameraPose {
  video = document.createElement("video");
  stream: MediaStream | null = null;
  fps = 0;
  private worker = new Worker(new URL("./worker/inference.worker.ts", import.meta.url), { type: "module" });
  private pending = new Map<number, (f: Frame) => void>();
  private nextId = 0;
  private busy = false;
  private ready!: Promise<void>;

  async start(modelUrl: string): Promise<void> {
    this.stream = await navigator.mediaDevices.getUserMedia({
      video: { facingMode: "user", width: { ideal: 1280 }, height: { ideal: 720 } },
      audio: false,
    });
    this.video.srcObject = this.stream;
    this.video.playsInline = true;
    this.video.muted = true;
    await this.video.play();
    this.ready = new Promise((resolve, reject) => {
      this.worker.onmessage = (e) => {
        const m = e.data;
        if (m.type === "ready") resolve();
        else if (m.type === "error") reject(new Error(m.message));
        else if (m.type === "frame") {
          this.fps = m.fps;
          this.busy = false;
          this.pending.get(m.id)?.({ tMs: m.tMs, detections: m.detections, width: m.width, height: m.height });
          this.pending.delete(m.id);
        }
      };
    });
    this.worker.postMessage({ type: "init", modelUrl });
    await this.ready;
  }

  /** The pose of the next camera frame, or null if the worker is still busy (frames are dropped, not queued). */
  async next(): Promise<Frame | null> {
    if (this.busy || this.video.readyState < 2) return null;
    this.busy = true;
    const bitmap = await createImageBitmap(this.video);
    const id = this.nextId++;
    return new Promise((resolve) => {
      this.pending.set(id, resolve);
      this.worker.postMessage({ type: "frame", id, tMs: Math.round(performance.now()), bitmap }, [bitmap]);
    });
  }

  stop(): void {
    this.stream?.getTracks().forEach((t) => t.stop());
    this.worker.terminate();
  }
}

/** Run `onFrame` for every pose result until the returned function is called. */
export function loopFrames(camera: CameraPose, onFrame: (f: Frame) => void): () => void {
  let alive = true;
  (async () => {
    while (alive) {
      const f = await camera.next();
      if (f) onFrame(f);
      else await new Promise((r) => requestAnimationFrame(r));
    }
  })();
  return () => {
    alive = false;
  };
}
