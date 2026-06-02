"use client";

export type Source = {
  n: number;
  document_id: string;
  document_name: string;
  snippet: string;
  score: number;
};

export function CitationPanel({ sources }: { sources: Source[] }) {
  if (!sources.length) {
    return (
      <aside className="w-80 border-l p-4 text-sm text-gray-400">
        Sources for the latest answer will appear here.
      </aside>
    );
  }

  return (
    <aside className="w-80 shrink-0 overflow-y-auto border-l p-4">
      <h2 className="mb-3 text-sm font-semibold text-gray-700">Sources</h2>
      <ul className="space-y-3">
        {sources.map((s) => (
          <li key={s.n} className="rounded-lg border p-3 text-xs">
            <div className="mb-1 flex items-center justify-between">
              <span className="font-medium">
                [{s.n}] {s.document_name}
              </span>
              <span className="text-gray-400">{s.score.toFixed(3)}</span>
            </div>
            <p className="text-gray-600">{s.snippet}</p>
          </li>
        ))}
      </ul>
    </aside>
  );
}
