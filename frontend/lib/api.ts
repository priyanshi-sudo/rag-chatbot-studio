export const API_URL =
  process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export type Workspace = { id: string; name: string };
export type DocumentSummary = { id: string; name: string; chunks: number };

export async function listWorkspaces(): Promise<Workspace[]> {
  const res = await fetch(`${API_URL}/api/workspaces`, { cache: "no-store" });
  if (!res.ok) return [];
  return res.json();
}

export async function createWorkspace(name: string): Promise<Workspace> {
  const res = await fetch(`${API_URL}/api/workspaces`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name }),
  });
  return res.json();
}

export async function listDocuments(
  workspaceId: string,
): Promise<DocumentSummary[]> {
  const res = await fetch(`${API_URL}/api/documents/${workspaceId}`, {
    cache: "no-store",
  });
  if (!res.ok) return [];
  return res.json();
}

export async function uploadDocument(
  workspaceId: string,
  file: File,
): Promise<DocumentSummary> {
  const form = new FormData();
  form.append("file", file);
  const res = await fetch(`${API_URL}/api/documents/${workspaceId}`, {
    method: "POST",
    body: form,
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}
