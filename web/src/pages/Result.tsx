import type { Rulebook } from "../core/config";
import type { AttemptResult } from "../core/scorer";

export interface Consent { rescore: boolean; training: boolean }
export type UploadState = "idle" | "uploading" | "done" | "error";

export function reasonCounts(result: AttemptResult): Record<string, number> {
  const out: Record<string, number> = {};
  for (const r of result.reps) if (r.verdict.result === "no_count") for (const c of r.verdict.reasons) out[c] = (out[c] ?? 0) + 1;
  return out;
}

export function ResultView(props: {
  result: AttemptResult; rulebook: Rulebook; consent: Consent;
  onConsent: (c: Consent) => void; onUpload: () => void; uploadState: UploadState; onAgain?: () => void;
}) {
  const { result, rulebook, consent } = props;
  const names = Object.fromEntries(rulebook[result.station].map((r) => [r.code, r.reason]));
  const byReason = Object.entries(reasonCounts(result));
  return (
    <div className="card">
      <h1>Result</h1>
      <p className="big"><span>Valid Reps</span> <b>{result.validReps}</b></p>
      <p>No-counts: {result.noCounts}{result.unclearReps ? ` · unclear: ${result.unclearReps}` : ""}</p>
      {byReason.length > 0 && (
        <ul>{byReason.map(([code, n]) => <li key={code}>{names[code] ?? code}: {n}</li>)}</ul>
      )}
      {result.stationPoints !== null && (
        <p>Station Points: <b>{result.stationPoints}</b>{result.repsToNext !== null ? ` · ${result.repsToNext} more for the next point` : " · maximum"}</p>
      )}
      <fieldset>
        <legend>Help improve scoring (optional)</legend>
        <label><input type="checkbox" checked={consent.rescore} onChange={(e) => props.onConsent({ ...consent, rescore: e.target.checked })} /> Re-score my clip on the server (kept 30 days)</label>
        <label><input type="checkbox" checked={consent.training} onChange={(e) => props.onConsent({ ...consent, training: e.target.checked })} /> Allow my clip to be used for training</label>
        <button disabled={!consent.rescore || props.uploadState === "uploading" || props.uploadState === "done"} onClick={props.onUpload}>
          {props.uploadState === "done" ? "Clip uploaded" : "Upload clip"}
        </button>
        {props.uploadState === "error" && <p className="error">Upload failed. Try again.</p>}
      </fieldset>
      {props.onAgain && <button onClick={props.onAgain}>Done</button>}
    </div>
  );
}
