import { useEffect, useState } from "react";
import type { Api } from "../api/client";

export function HistoryPage({ api, onBack }: { api: Api; onBack: () => void }) {
  const [rows, setRows] = useState<Awaited<ReturnType<Api["listAttempts"]>>["items"]>([]);
  const [error, setError] = useState("");
  useEffect(() => { api.listAttempts({ limit: 50 }).then((p) => setRows(p.items)).catch((e) => setError(String(e.message))); }, [api]);
  return (
    <div className="card">
      <h1>History</h1>
      {error && <p className="error">{error}</p>}
      {rows.length === 0 && !error && <p>No Attempts yet.</p>}
      <ul>
        {rows.map((a) => (
          <li key={a.id}>
            {new Date(a.started_at).toLocaleString()} · {a.station === "push_up" ? "Push-ups" : "Sit-ups"} · {a.valid_reps} valid, {a.no_counts} no-count
            {a.station_points !== null && a.station_points !== undefined ? ` · ${a.station_points} pts` : ""}
            {a.source === "rescore" ? " (server re-score)" : ""}
          </li>
        ))}
      </ul>
      <button onClick={onBack}>Back</button>
    </div>
  );
}
