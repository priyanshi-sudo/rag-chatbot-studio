"use client";

import { useRef, useState } from "react";
import { DocumentSummary, uploadDocument } from "@/lib/api";

export function DocumentUploader({
  workspaceId,
  onUploaded,
}: {
  workspaceId: string;
  onUploaded?: (doc: DocumentSummary) => void;
}) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleFiles(files: FileList | null) {
    if (!files?.length) return;
    setBusy(true);
    setError(null);
    try {
      for (const file of Array.from(files)) {
        const doc = await uploadDocument(workspaceId, file);
        onUploaded?.(doc);
      }
    } catch (e) {
      setError(e instanceof Error ? e.message : "upload failed");
    } finally {
      setBusy(false);
      if (inputRef.current) inputRef.current.value = "";
    }
  }

  return (
    <div
      onDragOver={(e) => e.preventDefault()}
      onDrop={(e) => {
        e.preventDefault();
        handleFiles(e.dataTransfer.files);
      }}
      className="rounded-xl border-2 border-dashed border-gray-300 p-4 text-center text-sm text-gray-500"
    >
      <p>{busy ? "Uploading…" : "Drag & drop PDF / DOCX / MD / TXT"}</p>
      <button
        onClick={() => inputRef.current?.click()}
        disabled={busy}
        className="mt-2 rounded-lg bg-black px-3 py-1.5 text-white disabled:opacity-50"
      >
        Choose files
      </button>
      <input
        ref={inputRef}
        type="file"
        multiple
        accept=".pdf,.docx,.md,.txt"
        className="hidden"
        onChange={(e) => handleFiles(e.target.files)}
      />
      {error && <p className="mt-2 text-red-500">{error}</p>}
    </div>
  );
}
