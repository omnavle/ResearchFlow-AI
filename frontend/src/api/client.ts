// api/client.ts
//
// Native `EventSource` only supports GET requests, but our research
// endpoint needs a POST body (the question + options). So we implement a
// small manual SSE parser on top of `fetch`'s streaming body instead.

import type {
  AgentStepEvent,
  ResearchCompletedEvent,
  UploadedDocument,
  ResearchSessionListItem,
} from "../types";

const API_BASE = "/api";

export interface StreamCallbacks {
  onSessionStarted?: (sessionId: string) => void;
  onAgentUpdate?: (event: AgentStepEvent) => void;
  onCompleted?: (event: ResearchCompletedEvent) => void;
  onError?: (message: string) => void;
}

interface StreamPayload {
  question: string;
  pdf_document_ids: string[];
  max_web_results: number;
}

/**
 * POSTs a research question and streams back Server-Sent Events, invoking
 * the matching callback as each event type arrives.
 */
export async function streamResearch(
  payload: StreamPayload,
  callbacks: StreamCallbacks,
  signal?: AbortSignal
): Promise<void> {
  const response = await fetch(`${API_BASE}/research/stream`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
    signal,
  });

  if (!response.ok || !response.body) {
    callbacks.onError?.(`Request failed with status ${response.status}`);
    return;
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true });

    // SSE messages are separated by a blank line ("\n\n")
    const messages = buffer.split("\n\n");
    buffer = messages.pop() ?? ""; // keep the last (possibly incomplete) chunk

    for (const raw of messages) {
      if (!raw.trim()) continue;
      const eventLine = raw.split("\n").find((l) => l.startsWith("event: "));
      const dataLine = raw.split("\n").find((l) => l.startsWith("data: "));
      if (!eventLine || !dataLine) continue;

      const eventType = eventLine.replace("event: ", "").trim();
      const data = JSON.parse(dataLine.replace("data: ", ""));

      switch (eventType) {
        case "session_started":
          callbacks.onSessionStarted?.(data.session_id);
          break;
        case "agent_update":
          callbacks.onAgentUpdate?.(data as AgentStepEvent);
          break;
        case "completed":
          callbacks.onCompleted?.(data as ResearchCompletedEvent);
          break;
        case "error":
          callbacks.onError?.(data.message);
          break;
      }
    }
  }
}

export async function uploadPdf(file: File): Promise<UploadedDocument> {
  const formData = new FormData();
  formData.append("file", file);

  const response = await fetch(`${API_BASE}/upload`, {
    method: "POST",
    body: formData,
  });

  if (!response.ok) {
    const err = await response.json().catch(() => ({ detail: "Upload failed" }));
    throw new Error(err.detail ?? "Upload failed");
  }

  return response.json();
}

export async function fetchResearchHistory(): Promise<ResearchSessionListItem[]> {
  const response = await fetch(`${API_BASE}/research`);
  if (!response.ok) throw new Error("Failed to load research history");
  return response.json();
}

export async function fetchResearchSession(sessionId: string) {
  const response = await fetch(`${API_BASE}/research/${sessionId}`);
  if (!response.ok) throw new Error("Failed to load research session");
  return response.json();
}

export async function deleteResearchSession(sessionId: string): Promise<void> {
  const response = await fetch(`${API_BASE}/research/${sessionId}`, {
    method: "DELETE",
  });
  if (!response.ok && response.status !== 204) {
    throw new Error("Failed to delete research session");
  }
}
