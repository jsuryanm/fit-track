import { readFileSync } from "node:fs";
import { join } from "node:path";
import { expect, it } from "vitest";
import { decodeYoloPose } from "./onnxPose";

it("decodes the shared tensor exactly like the Python decoder", () => {
  const fx = JSON.parse(readFileSync(join(__dirname, "__fixtures__", "onnx_pose_tensor.json"), "utf8"));
  const dets = decodeYoloPose(Float32Array.from(fx.data), fx.shape, fx.scale, fx.pad, fx.conf_thres);
  expect(dets).toHaveLength(fx.expected.length);
  fx.expected.forEach((want: any, i: number) => {
    expect(dets[i].score).toBeCloseTo(want.score, 3);
    dets[i].box.forEach((v, k) => expect(v).toBeCloseTo(want.box[k], 2));
    dets[i].keypoints.forEach((kp, j) => kp.forEach((v, k) => expect(v).toBeCloseTo(want.keypoints[j][k], 2)));
    expect(dets[i].trackId).toBeNull();
  });
});
