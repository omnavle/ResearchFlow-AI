import { useEffect, useState } from "react";
import { History, RefreshCw, Trash2, Loader2 } from "lucide-react";
import { fetchResearchHistory, deleteResearchSession } from "../api/client";
import type { ResearchSessionListItem } from "../types";

interface Props {
  onSelect: (sessionId: string) => void;
  refreshKey: number; // bump this from the parent after a run completes
  activeSessionId?: string | null; // currently viewed session, if any
  onDeleteActive?: () => void; // called if the currently-viewed session gets deleted
}

/**
 * Lists past research sessions from Postgres so users can revisit them,
 * and lets them delete any session they no longer want to keep.
 * Refetches whenever `refreshKey` changes (i.e. right after a new run finishes).
 */
export default function HistorySidebar({ onSelect, refreshKey, activeSessionId, onDeleteActive }: Props) {
  const [sessions, setSessions] = useState<ResearchSessionListItem[]>([]);
  const [loading, setLoading] = useState(false);
  const [deletingId, setDeletingId] = useState<string | null>(null);

  async function load() {
    setLoading(true);
    try {
      const data = await fetchResearchHistory();
      setSessions(data);
    } catch {
      // Silently ignore - history is a nice-to-have, not critical path.
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [refreshKey]);

  async function handleDelete(e: React.MouseEvent, sessionId: string) {
    e.stopPropagation(); // don't trigger onSelect on the parent button
    if (!confirm("Delete this research session? This can't be undone.")) return;

    setDeletingId(sessionId);
    try {
      await deleteResearchSession(sessionId);
      setSessions((prev) => prev.filter((s) => s.id !== sessionId));
      if (activeSessionId === sessionId) {
        onDeleteActive?.();
      }
    } catch {
      alert("Failed to delete this session. Please try again.");
    } finally {
      setDeletingId(null);
    }
  }

  return (
    <aside className="glass p-5 h-fit lg:sticky lg:top-6">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-2 text-slate-400">
          <History className="w-4 h-4" />
          <span className="text-sm font-medium">History</span>
        </div>
        <button onClick={load} className="text-slate-500 hover:text-accent-cyan transition">
          <RefreshCw className={`w-3.5 h-3.5 ${loading ? "animate-spin" : ""}`} />
        </button>
      </div>

      {sessions.length === 0 ? (
        <p className="text-xs text-slate-600">No research sessions yet.</p>
      ) : (
        <ul className="space-y-2 max-h-[60vh] overflow-y-auto pr-1">
          {sessions.map((s) => (
            <li key={s.id} className="group relative">
              <button
                onClick={() => onSelect(s.id)}
                className="w-full text-left rounded-lg bg-black/20 border border-white/10 px-3 py-2 pr-8 hover:border-accent-cyan/40 transition"
              >
                <p className="text-xs text-slate-300 line-clamp-2">{s.question}</p>
                <div className="flex items-center justify-between mt-1.5">
                  <span
                    className={`text-[10px] uppercase tracking-wide ${
                      s.status === "completed" ? "text-accent-emerald" : s.status === "failed" ? "text-accent-rose" : "text-accent-amber"
                    }`}
                  >
                    {s.status}
                  </span>
                  {s.status === "completed" && (
                    <span className="text-[10px] font-mono text-slate-500">{Math.round(s.research_score)}/100</span>
                  )}
                </div>
              </button>

              <button
                onClick={(e) => handleDelete(e, s.id)}
                disabled={deletingId === s.id}
                aria-label="Delete this research session"
                title="Delete"
                className="absolute top-2 right-2 text-slate-600 hover:text-accent-rose opacity-0 group-hover:opacity-100 transition disabled:opacity-100"
              >
                {deletingId === s.id ? (
                  <Loader2 className="w-3.5 h-3.5 animate-spin" />
                ) : (
                  <Trash2 className="w-3.5 h-3.5" />
                )}
              </button>
            </li>
          ))}
        </ul>
      )}
    </aside>
  );
}
