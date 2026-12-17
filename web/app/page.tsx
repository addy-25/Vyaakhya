"use client";

import { useState } from "react";

// Where the backend runs. The UI (port 3000) calls it (port 8000).
const API = "http://localhost:8000";

const EXAMPLES = [
  "fastapi/fastapi",
  "https://github.com/fastapi/full-stack-fastapi-template",
  "github.com/pallets/flask/tree/main",
];

type Parsed = { owner: string; name: string; ref: string | null };

export default function Home() {
  const [url, setUrl] = useState("");
  const [result, setResult] = useState<Parsed | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  // Send the pasted link to the backend and show what it understood.
  async function submit(value: string) {
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const res = await fetch(`${API}/api/parse-link`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url: value }),
      });
      const data = await res.json();
      if (!res.ok) setError(data.detail ?? "Something went wrong.");
      else setResult(data);
    } catch {
      setError("Can't reach the backend. Is it running on port 8000?");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="mx-auto flex min-h-screen max-w-2xl flex-col justify-center gap-6 p-8">
      <div>
        <h1 className="text-3xl font-semibold">Vyaakhya</h1>
        <p className="text-neutral-500">Paste a GitHub link to explore how the code works.</p>
      </div>

      <form
        className="flex gap-2"
        onSubmit={(e) => {
          e.preventDefault();
          submit(url);
        }}
      >
        <input
          value={url}
          onChange={(e) => setUrl(e.target.value)}
          placeholder="https://github.com/owner/repo"
          className="flex-1 rounded-lg border border-neutral-300 px-4 py-3 outline-none focus:border-blue-500"
        />
        <button
          disabled={loading}
          className="rounded-lg bg-blue-600 px-5 py-3 font-medium text-white disabled:opacity-50"
        >
          {loading ? "Checking…" : "Explore"}
        </button>
      </form>

      <div className="flex flex-wrap gap-2 text-sm">
        <span className="text-neutral-500">Try:</span>
        {EXAMPLES.map((ex) => (
          <button
            key={ex}
            onClick={() => {
              setUrl(ex);
              submit(ex);
            }}
            className="rounded-full border border-neutral-300 px-3 py-1 hover:bg-neutral-100"
          >
            {ex}
          </button>
        ))}
      </div>

      {error && (
        <p className="rounded-lg border border-red-300 bg-red-50 p-4 text-red-700">{error}</p>
      )}

      {result && (
        <div className="rounded-lg border border-green-300 bg-green-50 p-4 text-neutral-900">
          <p className="mb-2 font-medium text-green-800">The backend understood this link as:</p>
          <dl className="grid grid-cols-[6rem_1fr] gap-1 text-sm">
            <dt className="text-neutral-500">Owner</dt>
            <dd>{result.owner}</dd>
            <dt className="text-neutral-500">Repository</dt>
            <dd>{result.name}</dd>
            <dt className="text-neutral-500">Branch</dt>
            <dd>{result.ref ?? "default branch"}</dd>
          </dl>
        </div>
      )}
    </main>
  );
}
