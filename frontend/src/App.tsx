import { useState } from "react";
import { Sparkles, AlertTriangle } from "lucide-react";
import ResearchForm, { DEFAULT_MAX_RESULTS } from "./components/ResearchForm";
import AgentTimeline from "./components/AgentTimeline";
import ReportViewer from "./components/ReportViewer";
import HistorySidebar from "./components/HistorySidebar";
import { streamResearch, fetchResearchSession } from "./api/client";
import type { AgentName, AgentStepEvent, ResearchCompletedEvent, Source } from "./types";

export default function App() {
  const [isRunning, setIsRunning] = useState(false);
  const [activeAgent, setActiveAgent] = useState<AgentName | null>(null);
  const [completedSteps, setCompletedSteps] = useState<AgentStepEvent[]>([]);
  const [result, setResult] = useState<ResearchCompletedEvent | null>(null);
  const [sources, setSources] = useState<Source[]>([]);
  const [question, setQuestion] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [historyRefreshKey, setHistoryRefreshKey] = useState(0);
  const [activeSessionId, setActiveSessionId] = useState<string | null>(null);

  async function handleSubmit(newQuestion: string) {
    setQuestion(newQuestion);
    setIsRunning(true);
    setCompletedSteps([]);
    setResult(null);
    setSources([]);
    setError(null);
    setActiveAgent("planner");

    await streamResearch(
      {
        question: newQuestion,
        pdf_document_ids: [],
        max_web_results: DEFAULT_MAX_RESULTS,
      },
      {
        onAgentUpdate: (event) => {
          setCompletedSteps((prev) => [...prev, event]);
          setActiveAgent(event.agent);
        },
        onCompleted: (event) => {
          setResult(event);
          setIsRunning(false);
          setActiveAgent(null);
          setActiveSessionId(event.session_id);
          setHistoryRefreshKey((k) => k + 1);
          // Sources aren't in the "completed" SSE payload to keep it light -
          // fetch the full persisted session for citations.
          fetchResearchSession(event.session_id)
            .then((session) => setSources(session.sources ?? []))
            .catch(() => {});
        },
        onError: (message) => {
          setError(message);
          setIsRunning(false);
          setActiveAgent(null);
        },
      }
    );
  }

  async function handleSelectHistorySession(sessionId: string) {
    try {
      const session = await fetchResearchSession(sessionId);
      setActiveSessionId(sessionId);
      setQuestion(session.question);
      setResult({
        session_id: session.id,
        report: session.final_report ?? "",
        word_count: session.word_count,
        source_count: session.source_count,
        duration_seconds: session.duration_seconds,
        research_score: session.research_score,
      });
      setSources(session.sources ?? []);
      setCompletedSteps(
        (session.agent_steps ?? []).map((s: any) => ({
          agent: s.agent_name,
          summary: s.summary,
          sequence_index: 0,
        }))
      );
    } catch {
      setError("Failed to load that research session.");
    }
  }

  function clearView() {
    setActiveSessionId(null);
    setQuestion("");
    setResult(null);
    setSources([]);
    setCompletedSteps([]);
  }

  return (
    <div className="min-h-screen">
      <header className="border-b border-white/5">
        <div className="max-w-7xl mx-auto px-6 py-5 flex items-center gap-3">
          <div className="rounded-xl bg-gradient-to-br from-accent-cyan to-accent-violet p-2 shadow-glow">
            <Sparkles className="w-5 h-5 text-base-950" />
          </div>
          <div>
            <h1 className="font-display font-bold text-lg text-white">ResearchFlow AI</h1>
            <p className="text-xs text-slate-500">Multi-agent research assistant</p>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8 grid lg:grid-cols-[280px_1fr] gap-6">
        <HistorySidebar
          onSelect={handleSelectHistorySession}
          refreshKey={historyRefreshKey}
          activeSessionId={activeSessionId}
          onDeleteActive={clearView}
        />

        <div className="space-y-6">
          <ResearchForm onSubmit={handleSubmit} disabled={isRunning} />

          {error && (
            <div className="glass border-accent-rose/30 p-4 flex items-center gap-2 text-accent-rose text-sm">
              <AlertTriangle className="w-4 h-4 shrink-0" />
              {error}
            </div>
          )}

          {(isRunning || completedSteps.length > 0) && (
            <AgentTimeline completedSteps={completedSteps} activeAgent={activeAgent} isRunning={isRunning} />
          )}

          {result && <ReportViewer report={result.report} question={question} sources={sources} />}
        </div>
      </main>
    </div>
  );
}
