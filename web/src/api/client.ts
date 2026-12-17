import type { components } from "./schema";

type S = components["schemas"];
export type Api = ReturnType<typeof createApi>;

/** Typed calls to the FastAPI backend. Every request carries the Cognito ID token. */
export function createApi(getToken: () => Promise<string>, baseUrl = "/api", fetchImpl: typeof fetch = fetch) {
  async function call<T>(method: string, path: string, body?: unknown): Promise<T> {
    const headers = new Headers({ Authorization: `Bearer ${await getToken()}` });
    if (body !== undefined) headers.set("Content-Type", "application/json");
    const res = await fetchImpl(baseUrl + path, { method, headers, body: body === undefined ? undefined : JSON.stringify(body) });
    if (!res.ok) {
      const detail = await res.json().then((j: any) => j.detail).catch(() => res.statusText);
      throw new Error(typeof detail === "string" ? detail : JSON.stringify(detail));
    }
    return (res.status === 204 ? undefined : await res.json()) as T;
  }
  return {
    me: () => call<S["UserOut"]>("GET", "/me"),
    updateMe: (b: S["UserUpdate"]) => call<S["UserOut"]>("PUT", "/me", b),
    deleteMe: () => call<void>("DELETE", "/me"),
    createAttempt: (b: S["AttemptCreate"]) => call<S["AttemptOut"]>("POST", "/attempts", b),
    listAttempts: (q: { station?: string; limit?: number; cursor?: string } = {}) => {
      const qs = new URLSearchParams(Object.entries(q).filter(([, v]) => v !== undefined).map(([k, v]) => [k, String(v)])).toString();
      return call<S["Page_AttemptSummary_"]>("GET", "/attempts" + (qs ? `?${qs}` : ""));
    },
    getAttempt: (id: string) => call<S["AttemptDetail"]>("GET", `/attempts/${id}`),
    requestClipUpload: (id: string, b: S["ClipRequest"]) => call<S["PresignedUpload"]>("POST", `/attempts/${id}/clip`, b),
  };
}

/** Upload a recorded clip with the pre-signed POST the API returned. */
export async function uploadClip(p: S["PresignedUpload"], blob: Blob, fetchImpl: typeof fetch = fetch): Promise<void> {
  const form = new FormData();
  for (const [k, v] of Object.entries(p.fields)) form.append(k, v);
  form.append("file", blob);
  const res = await fetchImpl(p.url, { method: "POST", body: form });
  if (!res.ok) throw new Error(`clip upload failed: ${res.status}`);
}
