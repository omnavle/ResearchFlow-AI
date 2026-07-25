import { useState, type FormEvent } from "react";
import { Search, Loader2 } from "lucide-react";

interface Props {
  onSubmit: (question: string) => void;
  disabled: boolean;
}

// Fixed number of web results the Search Agent pulls per sub-question.
// Previously user-adjustable via a slider; now a constant default.
const DEFAULT_MAX_RESULTS = 5;

/**
 * The primary research input. A single textarea plus a submit button.
 */
export default function ResearchForm({ onSubmit, disabled }: Props) {
  const [question, setQuestion] = useState("");

  function handleSubmit(e: FormEvent) {
    e.preventDefault();
    if (!question.trim() || disabled) return;
    onSubmit(question.trim());
  }

  return (
    <form onSubmit={handleSubmit} className="glass p-6 space-y-4">
      <label htmlFor="question" className="block text-sm font-medium text-slate-400">
        What do you want to research?
      </label>
      <textarea
        id="question"
        value={question}
        onChange={(e) => setQuestion(e.target.value)}
        disabled={disabled}
        rows={3}
        placeholder="e.g. What are the latest advances in solid-state batteries?"
        className="w-full resize-none rounded-xl bg-black/30 border border-white/10 px-4 py-3 text-slate-100 placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-accent-cyan/50 focus:border-accent-cyan/50 transition"
      />

      <div className="flex items-center justify-end">
        <button
          type="submit"
          disabled={disabled || !question.trim()}
          className="flex items-center gap-2 rounded-xl bg-gradient-to-r from-accent-cyan to-accent-violet px-5 py-2.5 font-medium text-base-950 shadow-glow hover:opacity-90 disabled:opacity-40 disabled:cursor-not-allowed transition"
        >
          {disabled ? <Loader2 className="w-4 h-4 animate-spin" /> : <Search className="w-4 h-4" />}
          {disabled ? "Researching…" : "Start Research"}
        </button>
      </div>
    </form>
  );
}

export { DEFAULT_MAX_RESULTS };
