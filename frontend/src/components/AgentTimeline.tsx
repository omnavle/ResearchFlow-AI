import { CheckCircle2, Circle, Loader2 } from "lucide-react";
import { AGENT_LABELS, type AgentName, type AgentStepEvent } from "../types";

const AGENT_ORDER: AgentName[] = ["planner", "search", "pdf_reader", "aggregator", "writer", "critic"];

interface Props {
  completedSteps: AgentStepEvent[];
  activeAgent: AgentName | null;
  isRunning: boolean;
}

/**
 * Horizontal stepper showing each of the 6 agents left-to-right, with a
 * connecting line that fills in as agents complete, plus the one-line
 * summary each agent produced underneath its icon. This is what makes the
 * multi-agent pipeline feel transparent instead of a black-box spinner.
 */
export default function AgentTimeline({ completedSteps, activeAgent, isRunning }: Props) {
  const summaryByAgent = new Map(completedSteps.map((s) => [s.agent, s.summary]));

  return (
    <div className="glass p-6 overflow-x-auto">
      <p className="text-sm font-medium text-slate-400 mb-6">Agent Pipeline</p>
      <ol className="flex items-start min-w-[720px]">
        {AGENT_ORDER.map((agent, idx) => {
          const isDone = summaryByAgent.has(agent);
          const isActive = isRunning && activeAgent === agent && !isDone;
          const isLast = idx === AGENT_ORDER.length - 1;

          return (
            <li key={agent} className="flex-1 flex items-start">
              <div className="flex flex-col items-center text-center w-full px-1">
                <div className="flex items-center w-full">
                  {/* Left connector (hidden for first item) */}
                  <div
                    className={`h-px flex-1 ${idx === 0 ? "invisible" : isDone ? "bg-accent-emerald/40" : "bg-white/10"}`}
                  />
                  {isDone ? (
                    <CheckCircle2 className="w-5 h-5 text-accent-emerald shrink-0 mx-1" />
                  ) : isActive ? (
                    <Loader2 className="w-5 h-5 text-accent-cyan animate-spin shrink-0 mx-1" />
                  ) : (
                    <Circle className="w-5 h-5 text-slate-600 shrink-0 mx-1" />
                  )}
                  {/* Right connector (hidden for last item) */}
                  <div
                    className={`h-px flex-1 ${isLast ? "invisible" : isDone ? "bg-accent-emerald/40" : "bg-white/10"}`}
                  />
                </div>

                <p
                  className={`text-xs font-medium mt-2 ${
                    isDone ? "text-white" : isActive ? "text-accent-cyan" : "text-slate-500"
                  }`}
                >
                  {AGENT_LABELS[agent]}
                </p>
                {summaryByAgent.get(agent) && (
                  <p className="text-[11px] text-slate-500 mt-1 leading-snug">{summaryByAgent.get(agent)}</p>
                )}
              </div>
            </li>
          );
        })}
      </ol>
    </div>
  );
}
