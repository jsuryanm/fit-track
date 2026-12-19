import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import scoringJson from "./data/scoring.json";
import { Scorer, type AttemptResult } from "./scorer";
import { ThresholdPhaseModel } from "./segmenter";
import { frameFromJson } from "./keypoints";
import { defaultRulebook } from "./config";

const dir = join(__dirname, "__fixtures__");
const names = readdirSync(dir).filter((f: string) => f.endsWith(".json")).sort();

// Python's AttemptResult.to_dict() uses snake_case; compare through the same shape.
const snake = (k: string) => k.replace(/[A-Z]/g, (c) => "_" + c.toLowerCase());
function toSnake(v: unknown): unknown {
  if (Array.isArray(v)) return v.map(toSnake);
  if (v && typeof v === "object")
    return Object.fromEntries(Object.entries(v).map(([k, x]) => [/^[A-Z]\d$/.test(k) ? k : snake(k), toSnake(x)]));
  return v;
}
// Equal strings/ints/lists exactly; floats to 2e-3 (Python rounds measurements to 3 decimals).
function expectClose(got: unknown, want: unknown, path = "result"): void {
  if (typeof want === "number" && typeof got === "number") {
    expect(Math.abs(got - want), `${path}: ${got} vs ${want}`).toBeLessThanOrEqual(2e-3);
  } else if (Array.isArray(want)) {
    expect(Array.isArray(got) && got.length, `${path} length`).toBe(want.length);
    want.forEach((w, i) => expectClose((got as unknown[])[i], w, `${path}[${i}]`));
  } else if (want && typeof want === "object") {
    expect(Object.keys(got as object).sort(), `${path} keys`).toEqual(Object.keys(want).sort());
    for (const [k, w] of Object.entries(want)) expectClose((got as Record<string, unknown>)[k], w, `${path}.${k}`);
  } else {
    expect(got, path).toEqual(want);
  }
}

describe("TypeScript Scorer reproduces the Python Scorer", () => {
  it("has fixtures", () => expect(names.length).toBeGreaterThanOrEqual(7));
  for (const name of names) {
    it(name, () => {
      const fx = JSON.parse(readFileSync(join(dir, name), "utf8"));
      const cfg = { ...scoringJson, ...fx.scoring_overrides };
      const scorer = new Scorer(fx.station, new ThresholdPhaseModel(fx.station, cfg), defaultRulebook(), cfg);
      for (const f of fx.frames) scorer.process(frameFromJson(f));
      const result: AttemptResult = scorer.finish(fx.age);
      expectClose(toSnake(result), fx.expected);
    });
  }
});
