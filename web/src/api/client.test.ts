import { expect, it, vi } from "vitest";
import { createApi } from "./client";
import { attemptToCreate } from "./mapping";
import { Scorer } from "../core/scorer";
import { ThresholdPhaseModel } from "../core/segmenter";
import { defaultRulebook, defaultScoring } from "../core/config";
import { frameFromJson } from "../core/keypoints";
import { readFileSync } from "node:fs";
import { join } from "node:path";

const ok = (body: unknown, status = 200) => new Response(status === 204 ? null : JSON.stringify(body), { status });

it("attaches the JWT and calls the right URL", async () => {
  const fetchMock = vi.fn().mockResolvedValue(ok({ items: [], next_cursor: null }));
  const api = createApi(async () => "tok123", "/api", fetchMock as unknown as typeof fetch);
  await api.listAttempts({ station: "push_up", limit: 5 });
  const [url, init] = fetchMock.mock.calls[0];
  expect(url).toBe("/api/attempts?station=push_up&limit=5");
  expect(new Headers(init.headers).get("Authorization")).toBe("Bearer tok123");
});

it("sends JSON bodies and throws on errors with the server's detail", async () => {
  const fetchMock = vi.fn().mockResolvedValueOnce(ok({ id: "1" }, 201)).mockResolvedValueOnce(ok({ detail: "nope" }, 403));
  const api = createApi(async () => "t", "/api", fetchMock as unknown as typeof fetch);
  await api.updateMe({ consent_rescore: true });
  expect(fetchMock.mock.calls[0][1].method).toBe("PUT");
  expect(JSON.parse(fetchMock.mock.calls[0][1].body)).toEqual({ consent_rescore: true });
  await expect(api.requestClipUpload("abc", { content_type: "video/webm" })).rejects.toThrow("nope");
});

it("maps an AttemptResult to the API's AttemptCreate", () => {
  const fx = JSON.parse(readFileSync(join(__dirname, "../core/__fixtures__/pushup_mixed.json"), "utf8"));
  const scorer = new Scorer("push_up", new ThresholdPhaseModel("push_up", defaultScoring()), defaultRulebook(), defaultScoring());
  for (const f of fx.frames) scorer.process(frameFromJson(f));
  const body = attemptToCreate(scorer.finish(22), { cameraAngle: "side", modelVersions: { pose: "v1" } });
  expect(body.station).toBe("push_up");
  expect(body.reps).toHaveLength(10);
  expect(body.reps[4]).toMatchObject({ rep_no: 4, result: "no_count", reasons: ["P1"], judge: "rules" });
  expect(body.camera_angle).toBe("side");
});
