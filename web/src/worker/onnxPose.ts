/** YOLO26-pose in the browser (onnxruntime-web: WebGPU, falling back to WASM). Mirrors ippt/inference/pose.py. */
import type { Detection } from "../core/keypoints";

/** Decode the NMS-free output [N, 6 + 17*3]: x1 y1 x2 y2 score class + 17 × (x, y, conf). */
export function decodeYoloPose(
  data: ArrayLike<number>,
  shape: number[],
  scale: number,
  pad: [number, number],
  confThres = 0.25,
): Detection[] {
  const cols = shape[shape.length - 1];
  const rows = data.length / cols;
  const out: Detection[] = [];
  for (let r = 0; r < rows; r++) {
    const o = r * cols;
    if (data[o + 4] < confThres) continue;
    const box = [(data[o] - pad[0]) / scale, (data[o + 1] - pad[1]) / scale, (data[o + 2] - pad[0]) / scale, (data[o + 3] - pad[1]) / scale];
    const keypoints = Array.from({ length: 17 }, (_, k) => [
      (data[o + 6 + 3 * k] - pad[0]) / scale,
      (data[o + 7 + 3 * k] - pad[1]) / scale,
      data[o + 8 + 3 * k],
    ]);
    out.push({ box, keypoints, score: data[o + 4], trackId: null });
  }
  return out;
}

export class OnnxPose {
  imgsz = 640;
  private canvas: OffscreenCanvas;
  private ctx: OffscreenCanvasRenderingContext2D;
  private constructor(private session: any, private ort: any) {
    this.canvas = new OffscreenCanvas(640, 640);
    this.ctx = this.canvas.getContext("2d", { willReadFrequently: true })!;
  }

  static async create(modelUrl: string): Promise<OnnxPose> {
    const ort = await import("onnxruntime-web");
    const session = await ort.InferenceSession.create(modelUrl, { executionProviders: ["webgpu", "wasm"] });
    return new OnnxPose(session, ort);
  }

  async detect(bitmap: ImageBitmap): Promise<Detection[]> {
    const size = this.imgsz;
    const scale = Math.min(size / bitmap.height, size / bitmap.width);
    const nw = Math.round(bitmap.width * scale);
    const nh = Math.round(bitmap.height * scale);
    const pad: [number, number] = [Math.floor((size - nw) / 2), Math.floor((size - nh) / 2)];
    this.canvas.width = this.canvas.height = size;
    this.ctx.fillStyle = "rgb(114,114,114)";
    this.ctx.fillRect(0, 0, size, size);
    this.ctx.drawImage(bitmap, pad[0], pad[1], nw, nh);
    const rgba = this.ctx.getImageData(0, 0, size, size).data;
    const plane = size * size;
    const input = new Float32Array(3 * plane);
    for (let i = 0; i < plane; i++) {
      input[i] = rgba[4 * i] / 255;
      input[plane + i] = rgba[4 * i + 1] / 255;
      input[2 * plane + i] = rgba[4 * i + 2] / 255;
    }
    const feeds = { [this.session.inputNames[0]]: new this.ort.Tensor("float32", input, [1, 3, size, size]) };
    const out = (await this.session.run(feeds))[this.session.outputNames[0]];
    return decodeYoloPose(out.data as Float32Array, out.dims as number[], scale, pad);
  }
}
