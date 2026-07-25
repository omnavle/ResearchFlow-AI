import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { BookOpen, Link2 } from "lucide-react";
import type { Source } from "../types";
import ReportDownloadButtons from "./ReportDownloadButtons";

interface Props {
  report: string;
  question: string;
  sources: Source[];
}

/**
 * Renders the Writer Agent's Markdown report using react-markdown, and
 * lists the underlying sources below it for transparency/citation-checking.
 */
export default function ReportViewer({ report, question, sources }: Props) {
  return (
    <div className="glass p-6 space-y-6 animate-fade-in">
      <div className="flex items-start justify-between gap-4 flex-wrap">
        <div className="flex items-center gap-2 text-slate-400">
          <BookOpen className="w-4 h-4" />
          <span className="text-sm font-medium">Research Report</span>
        </div>
        <ReportDownloadButtons report={report} question={question} />
      </div>

      <div className="prose-report max-w-none">
        <ReactMarkdown remarkPlugins={[remarkGfm]}>{report}</ReactMarkdown>
      </div>

      {sources.length > 0 && (
        <div className="border-t border-white/10 pt-4">
          <p className="text-sm font-medium text-slate-400 mb-3">
            Sources ({sources.length})
          </p>
          <ul className="grid sm:grid-cols-2 gap-2">
            {sources.map((s, i) => (
              <li
                key={i}
                className="flex items-start gap-2 rounded-lg bg-black/20 border border-white/10 px-3 py-2 text-xs"
              >
                <span
                  className={`mt-0.5 shrink-0 rounded px-1.5 py-0.5 font-mono text-[10px] ${
                    s.source_type === "web" ? "bg-accent-cyan/15 text-accent-cyan" : "bg-accent-violet/15 text-accent-violet"
                  }`}
                >
                  {s.source_type === "web" ? "WEB" : "PDF"}
                </span>
                <div className="min-w-0">
                  {s.url ? (
                    <a
                      href={s.url}
                      target="_blank"
                      rel="noreferrer"
                      className="flex items-center gap-1 text-slate-200 hover:text-accent-cyan truncate"
                    >
                      <Link2 className="w-3 h-3 shrink-0" />
                      <span className="truncate">{s.title}</span>
                    </a>
                  ) : (
                    <p className="text-slate-200 truncate">{s.title}</p>
                  )}
                </div>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
