import { FileDown, FileText, FileType } from "lucide-react";
import jsPDF from "jspdf";

interface Props {
  report: string;
  question: string;
}

/** Strips Markdown syntax down to plain text for the .txt export. */
function toPlainText(markdown: string): string {
  return markdown
    .replace(/^#{1,6}\s+/gm, "")
    .replace(/\*\*(.*?)\*\*/g, "$1")
    .replace(/\*(.*?)\*/g, "$1")
    .replace(/\[(.*?)\]\((.*?)\)/g, "$1 ($2)")
    .replace(/`([^`]+)`/g, "$1");
}

function download(filename: string, content: string, mime: string) {
  const blob = new Blob([content], { type: mime });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}

export default function ReportDownloadButtons({ report, question }: Props) {
  const baseName = question.slice(0, 40).replace(/[^a-z0-9]+/gi, "_").toLowerCase() || "research_report";

  function downloadMarkdown() {
    download(`${baseName}.md`, report, "text/markdown");
  }

  function downloadTxt() {
    download(`${baseName}.txt`, toPlainText(report), "text/plain");
  }

  function downloadPdf() {
    const doc = new jsPDF({ unit: "pt", format: "a4" });
    const marginX = 48;
    const maxWidth = 500;
    let cursorY = 56;

    const plain = toPlainText(report);
    const lines = doc.splitTextToSize(plain, maxWidth);

    doc.setFont("helvetica", "normal");
    doc.setFontSize(11);

    lines.forEach((line: string) => {
      if (cursorY > 780) {
        doc.addPage();
        cursorY = 56;
      }
      doc.text(line, marginX, cursorY);
      cursorY += 16;
    });

    doc.save(`${baseName}.pdf`);
  }

  const buttonClass =
    "flex items-center gap-1.5 rounded-lg bg-white/5 border border-white/10 px-3 py-1.5 text-xs font-medium text-slate-300 hover:bg-white/10 hover:text-white transition";

  return (
    <div className="flex gap-2">
      <button onClick={downloadPdf} className={buttonClass}>
        <FileDown className="w-3.5 h-3.5" /> PDF
      </button>
      <button onClick={downloadMarkdown} className={buttonClass}>
        <FileText className="w-3.5 h-3.5" /> Markdown
      </button>
      <button onClick={downloadTxt} className={buttonClass}>
        <FileType className="w-3.5 h-3.5" /> TXT
      </button>
    </div>
  );
}
