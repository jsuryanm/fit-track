import { readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { defaultSetupCheck } from "./config";
import { frameFromJson, KP, type Frame } from "./keypoints";
import { stationPoints, ageGroup } from "./points";
import { MESSAGES, SetupChecker } from "./setupCheck";

const fx = JSON.parse(readFileSync(join(__dirname, "__fixtures__", "pushup_clean.json"), "utf8"));
const still = (secs: number, edit?: (f: Frame) => void): Frame[] =>
  Array.from({ length: Math.round(secs * 30) }, (_, i) => {
    const f = frameFromJson(JSON.parse(JSON.stringify(fx.frames[0])));
    f.tMs = Math.round((i * 1000) / 30);
    edit?.(f);
    return f;
  });
const run = (frames: Frame[]) => {
  const c = new SetupChecker("push_up", defaultSetupCheck());
  let s = { passed: false, message: null as string | null };
  for (const f of frames) s = c.update(f);
  return s;
};

describe("SetupChecker", () => {
  it("passes after the hold", () => expect(run(still(2.1))).toEqual({ passed: true, message: null }));
  it("waits for the hold", () => expect(run(still(1.0))).toEqual({ passed: false, message: null }));
  it("whole-body message when feet are cropped", () =>
    expect(run(still(2.1, (f) => { f.detections[0].keypoints[KP.L_ANKLE][2] = 0; f.detections[0].keypoints[KP.R_ANKLE][2] = 0; })).message)
      .toBe(MESSAGES.whole_body));
  it("one-person message when two large people are in frame", () =>
    expect(run(still(2.1, (f) => f.detections.push(JSON.parse(JSON.stringify(f.detections[0]))))).message).toBe(MESSAGES.one_person));
});

describe("points", () => {
  it("matches the Python tables", () => {
    expect(stationPoints("push_up", 20, 0)).toMatchObject({ points: 0 });
    expect(stationPoints("push_up", 20, 15).points).toBe(1);
    expect(stationPoints("push_up", 20, 26)).toEqual({ points: 15, repsToNext: 2 });
    expect(stationPoints("push_up", 22, 75)).toEqual({ points: 25, repsToNext: null });
    expect(ageGroup(61)).toBe(ageGroup(60));
    expect(() => ageGroup(17)).toThrow();
  });
});
