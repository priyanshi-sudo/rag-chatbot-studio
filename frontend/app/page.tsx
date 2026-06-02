"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import {
  createWorkspace,
  listWorkspaces,
  Workspace,
} from "@/lib/api";

export default function Home() {
  const [workspaces, setWorkspaces] = useState<Workspace[]>([]);
  const [name, setName] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    listWorkspaces()
      .then(setWorkspaces)
      .finally(() => setLoading(false));
  }, []);

  async function create() {
    if (!name.trim()) return;
    const ws = await createWorkspace(name.trim());
    setWorkspaces((w) => [...w, ws]);
    setName("");
  }

  return (
    <main className="mx-auto max-w-2xl px-6 py-16">
      <h1 className="text-3xl font-semibold">RAG Chatbot Studio</h1>
      <p className="mt-2 text-gray-500">
        Pick a workspace, drop in documents, and chat with citations.
      </p>

      <div className="mt-8 flex gap-2">
        <input
          value={name}
          onChange={(e) => setName(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && create()}
          placeholder="New workspace name…"
          className="flex-1 rounded-lg border px-3 py-2"
        />
        <button
          onClick={create}
          className="rounded-lg bg-black px-4 py-2 text-white"
        >
          Create
        </button>
      </div>

      <ul className="mt-8 divide-y rounded-xl border">
        {loading && <li className="p-4 text-gray-400">Loading…</li>}
        {!loading && workspaces.length === 0 && (
          <li className="p-4 text-gray-400">No workspaces yet.</li>
        )}
        {workspaces.map((w) => (
          <li key={w.id}>
            <Link
              href={`/${w.id}`}
              className="block p-4 hover:bg-gray-50"
            >
              {w.name}
            </Link>
          </li>
        ))}
      </ul>
    </main>
  );
}
