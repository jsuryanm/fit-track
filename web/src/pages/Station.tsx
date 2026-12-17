import type { Station } from "../core/config";

export function StationPage({ onPick, onHistory }: { onPick: (s: Station) => void; onHistory: () => void }) {
  return (
    <div className="card">
      <h1>Pick a Station</h1>
      <p>Put the phone on the floor, side-on to you. Your Attempt runs for 60 seconds.</p>
      <button onClick={() => onPick("push_up")}>Push-ups</button>
      <button onClick={() => onPick("sit_up")}>Sit-ups</button>
      <button className="link" onClick={onHistory}>History</button>
    </div>
  );
}
