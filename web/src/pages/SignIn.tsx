import { useState } from "react";
import { auth } from "../auth";

export function SignIn({ onDone }: { onDone: () => void }) {
  const [mode, setMode] = useState<"in" | "up" | "confirm">("in");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [code, setCode] = useState("");
  const [error, setError] = useState("");

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    try {
      if (mode === "in") {
        await auth.signIn(email, password);
        onDone();
      } else if (mode === "up") {
        await auth.signUp(email, password);
        setMode("confirm");
      } else {
        await auth.confirm(email, code);
        await auth.signIn(email, password);
        onDone();
      }
    } catch (err) {
      setError(String((err as Error).message ?? err));
    }
  }

  return (
    <form onSubmit={submit} className="card">
      <h1>IPPT Rep Scoring</h1>
      <input type="email" placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} required />
      <input type="password" placeholder="Password" value={password} onChange={(e) => setPassword(e.target.value)} required />
      {mode === "confirm" && <input placeholder="Code from your email" value={code} onChange={(e) => setCode(e.target.value)} required />}
      {error && <p className="error">{error}</p>}
      <button type="submit">{mode === "in" ? "Sign in" : mode === "up" ? "Create account" : "Confirm"}</button>
      {mode !== "confirm" && (
        <button type="button" className="link" onClick={() => setMode(mode === "in" ? "up" : "in")}>
          {mode === "in" ? "New here? Create an account" : "Have an account? Sign in"}
        </button>
      )}
    </form>
  );
}
