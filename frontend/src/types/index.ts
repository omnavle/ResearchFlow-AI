// Shared types mirroring the backend's Pydantic schemas.
// Keeping these in sync manually is fine for a project this size; a larger
// app might generate these automatically from the OpenAPI schema.

export type AgentName =
  | "planner"
  | "search"
  | "pdf_reader"
  | "aggregator"
  | "writer"
  | "critic";

export const AGENT_LABELS: Record<AgentName, string> = {
  planner: "Planner Agent",
  search: "Search Agent",
  pdf_reader: "PDF Reader Agent",
  aggregator: "Knowledge Aggregator",
  writer: "Writer Agent",
  critic: "Critic Agent",
};

export interface AgentStepEvent {
  agent: AgentName;
  summary: string | null;
  sequence_index: number;
}

export interface Source {
  source_type: "web" | "pdf";
  title: string;
  url: string | null;
  snippet: string | null;
}

export interface ResearchCompletedEvent {
  session_id: string;
  report: string;
  word_count: number;
  source_count: number;
  duration_seconds: number;
  research_score: number;
}

export interface UploadedDocument {
  document_id: string;
  filename: string;
  chunk_count: number;
}

export interface ResearchSessionListItem {
  id: string;
  question: string;
  status: string;
  research_score: number;
  created_at: string;
}
