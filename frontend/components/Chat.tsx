"use client";

import { useState, useRef } from "react";

type Source = {
  n: number;
  document_id: string;
  document_name: string;
  snippet: string;
  score: number;
};

type Message = {
  role: "user" | "assistant";
  content: string;
  sources?: Source[];
};

export function Chat({
  workspaceId,
  onLatestSources,
}: {
  workspaceId: string;
  onLatestSources?: (sources: Source[]) => void;
}) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [streaming, setStreaming] = useState(false);
  const abortRef = useRef<AbortController | null>(null);

  async function send() {
    if (!input.trim() || streaming) return;
    const userMsg: Message = { role: "user", content: input };
    const assistantMsg: Message = { role: "assistant", content: "", sources: [] };
    setMessages((m) => [...m, userMsg, assistantMsg]);
    setInput("");
    setStreaming(true);

    abortRef.current = new AbortController();
    const res = await fetch("/api/chat", {
      method: "POST",
      signal: abortRef.current.signal,
      body: JSON.stringify({
        workspace_id: workspaceId,
        message: userMsg.content,
        history: messages.map((m) => ({ role: m.role, content: m.content })),
      }),
    });

    const reader = res.body!.getReader();
    const decoder = new TextDecoder();
    let buf = "";

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      buf += decoder.decode(value, { stream: true });
      const events = buf.split("\n\n");
      buf = events.pop() ?? "";
      for (const evt of events) {
        const [evLine, dataLine] = evt.split("\n");
        const name = evLine.replace("event: ", "");
        const data = JSON.parse(dataLine.replace("data: ", "") || "{}");
        setMessages((prev) => {
          const next = [...prev];
          const last = next[next.length - 1];
          if (name === "sources") {
            last.sources = data;
            onLatestSources?.(data);
          }
          if (name === "token") last.content += data.t;
          return next;
        });
      }
    }
    setStreaming(false);
  }

  return (
    <div className="flex flex-col h-full">
      <div className="flex-1 overflow-y-auto px-6 py-4 space-y-4">
        {messages.map((m, i) => (
          <MessageBubble key={i} message={m} />
        ))}
      </div>
      <form
        onSubmit={(e) => {
          e.preventDefault();
          send();
        }}
        className="border-t p-4 flex gap-2"
      >
        <input
          className="flex-1 border rounded-lg px-3 py-2"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask anything about your documents…"
        />
        <button
          type="submit"
          disabled={streaming}
          className="px-4 py-2 rounded-lg bg-black text-white disabled:opacity-50"
        >
          Send
        </button>
      </form>
    </div>
  );
}

function MessageBubble({ message }: { message: Message }) {
  return (
    <div
      className={
        message.role === "user"
          ? "ml-auto max-w-[70%] bg-blue-600 text-white rounded-2xl px-4 py-2"
          : "mr-auto max-w-[70%] bg-gray-100 rounded-2xl px-4 py-2"
      }
    >
      <div className="whitespace-pre-wrap">{message.content}</div>
      {message.sources && message.sources.length > 0 && (
        <div className="mt-2 text-xs flex flex-wrap gap-1">
          {message.sources.map((s) => (
            <span
              key={s.n}
              title={s.snippet}
              className="bg-white/80 text-gray-700 px-2 py-0.5 rounded-full"
            >
              [{s.n}] {s.document_name}
            </span>
          ))}
        </div>
      )}
    </div>
  );
}
