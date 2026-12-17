import { useEffect, useMemo, useRef, useState } from "react";
import { createApi, uploadClip } from "./api/client";
import { attemptToCreate } from "./api/mapping";
import { auth } from "./auth";
import { CameraPose } from "./camera";
import { defaultRulebook, type Station } from "./core/config";
import type { AttemptResult } from "./core/scorer";
import { AttemptPage } from "./pages/Attempt";
import { HistoryPage } from "./pages/History";
import { ResultView, type Consent, type UploadState } from "./pages/Result";
import { SetupPage } from "./pages/Setup";
import { SignIn } from "./pages/SignIn";
import { StationPage } from "./pages/Station";

type Screen = "loading" | "signin" | "station" | "setup" | "attempt" | "result" | "history";

export default function App() {
  const [screen, setScreen] = useState<Screen>("loading");
  const [station, setStation] = useState<Station>("push_up");
  const [result, setResult] = useState<AttemptResult | null>(null);
  const [consent, setConsent] = useState<Consent>({ rescore: false, training: false });
  const [uploadState, setUploadState] = useState<UploadState>("idle");
  const [birthYear, setBirthYear] = useState<number | null>(null);
  const [error, setError] = useState("");
  const camera = useRef<CameraPose | null>(null);
  const clip = useRef<Blob | null>(null);
  const attemptId = useRef<string | null>(null);
  const api = useMemo(() => createApi(auth.idToken), []);

  useEffect(() => { auth.current().then((ok) => setScreen(ok ? "station" : "signin")); }, []);
  useEffect(() => {
    if (screen === "station") api.me().then((u) => { setBirthYear(u.birth_year ?? null); setConsent({ rescore: u.consent_rescore, training: u.consent_training }); }).catch(() => {});
  }, [screen, api]);

  const age = birthYear ? new Date().getFullYear() - birthYear : null;

  async function pick(s: Station) {
    setStation(s);
    setError("");
    try {
      const manifest = await (await fetch("/models/manifest.json")).json();
      camera.current = new CameraPose();
      await camera.current.start(manifest.pose.url);
      setScreen("setup");
    } catch (e) {
      setError(`Could not start the camera or model: ${(e as Error).message}`);
    }
  }

  async function finished(r: AttemptResult, recorded: Blob | null) {
    camera.current?.stop();
    clip.current = recorded;
    setResult(r);
    setScreen("result");
    try {
      const saved = await api.createAttempt(attemptToCreate(r, { cameraAngle: "side" }));
      attemptId.current = saved.id;
    } catch (e) {
      setError(`Could not save this Attempt: ${(e as Error).message}`);
    }
  }

  async function changeConsent(c: Consent) {
    setConsent(c);
    try { await api.updateMe({ consent_rescore: c.rescore, consent_training: c.training }); } catch (e) { setError((e as Error).message); }
  }

  async function upload() {
    if (!attemptId.current || !clip.current) return setUploadState("error");
    setUploadState("uploading");
    try {
      const p = await api.requestClipUpload(attemptId.current, { content_type: "video/webm" });
      await uploadClip(p, clip.current);
      setUploadState("done");
    } catch {
      setUploadState("error");
    }
  }

  return (
    <main>
      {error && <p className="error">{error}</p>}
      {screen === "loading" && <p>Loading…</p>}
      {screen === "signin" && <SignIn onDone={() => setScreen("station")} />}
      {screen === "station" && <StationPage onPick={pick} onHistory={() => setScreen("history")} />}
      {screen === "setup" && camera.current && <SetupPage camera={camera.current} station={station} onStart={() => setScreen("attempt")} />}
      {screen === "attempt" && camera.current && <AttemptPage camera={camera.current} station={station} age={age !== null && age >= 18 ? age : null} onDone={finished} />}
      {screen === "result" && result && (
        <ResultView result={result} rulebook={defaultRulebook()} consent={consent} onConsent={changeConsent}
          onUpload={upload} uploadState={uploadState} onAgain={() => { setUploadState("idle"); setScreen("station"); }} />
      )}
      {screen === "history" && <HistoryPage api={api} onBack={() => setScreen("station")} />}
    </main>
  );
}
