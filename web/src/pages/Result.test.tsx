import { readFileSync } from "node:fs";
import { join } from "node:path";
import { renderToString } from "react-dom/server";
import { expect, it } from "vitest";
import { defaultRulebook, defaultScoring } from "../core/config";
import { frameFromJson } from "../core/keypoints";
import { Scorer } from "../core/scorer";
import { ThresholdPhaseModel } from "../core/segmenter";
import { ResultView } from "./Result";

it("shows Valid Reps, No-counts by reason and Station Points for a fixture Attempt", () => {
  const fx = JSON.parse(readFileSync(join(__dirname, "../core/__fixtures__/pushup_mixed.json"), "utf8"));
  const scorer = new Scorer("push_up", new ThresholdPhaseModel("push_up", defaultScoring()), defaultRulebook(), defaultScoring());
  for (const f of fx.frames) scorer.process(frameFromJson(f));
  const html = renderToString(
    <ResultView result={scorer.finish(22)} rulebook={defaultRulebook()} consent={{ rescore: false, training: false }}
      onConsent={() => {}} onUpload={() => {}} uploadState="idle" />,
  );
  expect(html).toContain("Valid Reps");
  expect(html).toContain(">8<");
  expect(html).toContain("No lockout"); // P1
  expect(html).toContain("Body not straight"); // P3
  expect(html).toContain("Station Points");
  expect(html).toContain("Upload clip"); // opt-in controls
});
