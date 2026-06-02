"use client";

import { use, useEffect, useState } from "react";
import Link from "next/link";
import { Chat } from "@/components/Chat";
import { DocumentUploader } from "@/components/DocumentUploader";
import { CitationPanel, Source } from "@/components/CitationPanel";
import { DocumentSummary, listDocuments } from "@/lib/api";

export default function WorkspacePage({
  params,
}: {
  params: Promise<{ workspaceId: string }>;
}) {
  const { workspaceId } = use(params);
  const [docs, setDocs] = useState<DocumentSummary[]>([]);
  const [sources, setSources] = useState<Source[]>([]);

  useEffect(() => {
    listDocuments(workspaceId).then(setDocs);
  }, [workspaceId]);

  return (
    <div className="flex h-screen">
      <div className="flex w-72 shrink-0 flex-col border-r p-4">
        <Link href="/" className="mb-4 text-sm text-gray-400 hover:underline">
          ← Workspaces
        </Link>
        <DocumentUploader
          workspaceId={workspaceId}
          onUploaded={(d) => setDocs((prev) => [...prev, d])}
        />
        <h2 className="mt-6 mb-2 text-sm font-semibold text-gray-700">
          Documents
        </h2>
        <ul className="space-y-1 overflow-y-auto text-sm">
          {docs.length === 0 && (
            <li className="text-gray-400">No documents yet.</li>
          )}
          {docs.map((d) => (
            <li key={d.id} className="flex justify-between">
              <span className="truncate">{d.name}</span>
              <span className="text-gray-400">{d.chunks}</span>
            </li>
          ))}
        </ul>
      </div>

      <div className="flex-1">
        <Chat workspaceId={workspaceId} onLatestSources={setSources} />
      </div>

      <CitationPanel sources={sources} />
    </div>
  );
}
