import { useEffect, useRef, useState } from "react";
import {
  ArrowUp,
  Check,
  ChevronDown,
  Copy,
  FileText,
  Loader2,
  Paperclip,
  ShieldCheck,
  ShieldAlert,
} from "lucide-react";

/**
 * Props
 *  messages: [{
 *    id, role: "user" | "assistant", content,
 *    confidence?: number (0-100), criticPassed?: boolean,
 *    attempts?: number, refused?: boolean,
 *    sources?: string[]
 *  }]
 *  loading, uploading
 *  activePdfName
 *  onSend(text), onUpload(FileList)
 */
export default function ChatBox({
  messages,
  loading,
  uploading,
  activePdfName,
  onSend,
  onUpload,
}) {
  const [text, setText] = useState("");
  const endRef = useRef(null);
  const fileRef = useRef(null);
  const areaRef = useRef(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [messages, loading]);

  const submit = () => {
    const q = text.trim();
    if (!q || loading) return;
    onSend(q);
    setText("");
    if (areaRef.current) areaRef.current.style.height = "auto";
  };

  const onKeyDown = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      submit();
    }
  };

  const autoSize = (e) => {
    e.target.style.height = "auto";
    e.target.style.height = Math.min(e.target.scrollHeight, 180) + "px";
  };

  return (
    <div className="flex min-h-0 flex-1 flex-col">
      {/* Messages */}
      <div className="flex-1 overflow-y-auto">
        <div className="mx-auto w-full max-w-3xl px-4 py-8">
          {messages.length === 0 ? (
            <EmptyState hasPdf={!!activePdfName} onPick={onSend} />
          ) : (
            <div className="space-y-8">
              {messages.map((m) => (
                <Message key={m.id} m={m} />
              ))}
              {loading && <Thinking />}
            </div>
          )}
          <div ref={endRef} />
        </div>
      </div>

      {/* Composer */}
      <div className="px-4 pb-5 pt-2">
        <div className="mx-auto w-full max-w-3xl">
          {activePdfName && (
            <div className="mb-2 inline-flex max-w-full items-center gap-1.5 rounded-full border border-line bg-surface px-3 py-1 text-xs text-muted">
              <FileText size={13} className="shrink-0" />
              <span className="truncate">{activePdfName}</span>
            </div>
          )}

          <div className="flex items-end gap-2 rounded-2xl border border-line bg-surface p-2 shadow-sm transition focus-within:border-cobalt dark:focus-within:border-neon">
            <input
              ref={fileRef}
              type="file"
              accept="application/pdf"
              multiple
              hidden
              onChange={(e) => {
                if (e.target.files?.length) onUpload(e.target.files);
                e.target.value = "";
              }}
            />
            <button
              onClick={() => fileRef.current?.click()}
              disabled={uploading}
              aria-label="Attach PDF"
              className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl text-muted transition hover:bg-surface-2 hover:text-ink disabled:opacity-50"
            >
              {uploading ? (
                <Loader2 size={18} className="animate-spin" />
              ) : (
                <Paperclip size={18} />
              )}
            </button>

            <textarea
              ref={areaRef}
              rows={1}
              value={text}
              onChange={(e) => setText(e.target.value)}
              onInput={autoSize}
              onKeyDown={onKeyDown}
              placeholder="Ask a question about your documents"
              className="max-h-44 min-h-10 flex-1 resize-none bg-transparent px-1 py-2.5 text-sm outline-none placeholder:text-muted focus-visible:outline-none"
            />

            <button
              onClick={submit}
              disabled={!text.trim() || loading}
              aria-label="Send"
              className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-cobalt text-white transition hover:bg-cobalt-dark disabled:cursor-not-allowed disabled:bg-surface-2 disabled:text-muted"
            >
              <ArrowUp size={18} />
            </button>
          </div>
          <p className="mt-2 text-center text-xs text-muted">
            Answers are checked against your documents. Enter to send, Shift+Enter for a new line.
          </p>
        </div>
      </div>
    </div>
  );
}

/* ---------- Empty state ---------- */

function EmptyState({ hasPdf, onPick }) {
  const ideas = [
    "Summarize this document",
    "What are the key points?",
    "List the main definitions",
  ];
  return (
    <div className="flex flex-col items-center pt-[14vh] text-center">
      <div className="mb-5 flex h-12 w-12 items-center justify-center rounded-2xl bg-neon text-xl font-bold text-black">
        S
      </div>
      <h2 className="text-2xl font-semibold tracking-tight">
        Ask your documents anything
      </h2>
      <p className="mt-2 max-w-md text-sm text-muted">
        {hasPdf
          ? "Your PDF is ready. Every answer is verified against the source text before it reaches you."
          : "Attach one or more PDFs with the paperclip below to get started."}
      </p>
      {hasPdf && (
        <div className="mt-6 flex flex-wrap justify-center gap-2">
          {ideas.map((i) => (
            <button
              key={i}
              onClick={() => onPick(i)}
              className="rounded-full border border-line bg-surface px-4 py-2 text-sm transition hover:border-cobalt hover:text-cobalt dark:hover:border-neon dark:hover:text-neon"
            >
              {i}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}

/* ---------- Messages ---------- */

function Message({ m }) {
  if (m.role === "user") {
    return (
      <div className="flex justify-end">
        <div className="max-w-[85%] whitespace-pre-wrap rounded-2xl rounded-br-md bg-cobalt px-4 py-2.5 text-sm leading-relaxed text-white">
          {m.content}
        </div>
      </div>
    );
  }
  return <AssistantMessage m={m} />;
}

function AssistantMessage({ m }) {
  const [copied, setCopied] = useState(false);
  const [showSources, setShowSources] = useState(false);

  const copy = async () => {
    try {
      await navigator.clipboard.writeText(m.content);
      setCopied(true);
      setTimeout(() => setCopied(false), 1500);
    } catch {
      /* clipboard unavailable */
    }
  };

  const hasScore = typeof m.confidence === "number";
  const low = m.refused || (hasScore && m.confidence < 50);
  const verified = m.criticPassed && !m.refused;

  return (
    <div className="flex gap-3">
      <div className="mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-lg bg-neon text-xs font-bold text-black">
        S
      </div>

      <div className="min-w-0 flex-1">
        <div className="whitespace-pre-wrap text-sm leading-relaxed">
          {renderMarkdown(m.content)}
        </div>

        {/* Badges */}
        <div className="mt-3 flex flex-wrap items-center gap-2">
          {hasScore && (
            <span
              className={`inline-flex items-center rounded-full px-2.5 py-1 text-xs font-semibold ${
                low
                  ? "border border-line bg-surface-2 text-muted"
                  : "bg-neon text-black"
              }`}
            >
              {low ? "Low confidence" : `Confidence ${Math.round(m.confidence)}%`}
            </span>
          )}

          {typeof m.criticPassed === "boolean" && (
            <span
              className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-xs font-medium ${
                verified
                  ? "border-cobalt/40 bg-cobalt/10 text-cobalt dark:border-cobalt dark:bg-cobalt/20 dark:text-ink"
                  : "border-line text-muted"
              }`}
            >
              {verified ? <ShieldCheck size={13} /> : <ShieldAlert size={13} />}
              {verified
                ? m.attempts > 1
                  ? `Verified after ${m.attempts} attempts`
                  : "Verified"
                : m.attempts > 1
                  ? `Not verified after ${m.attempts} attempts`
                  : "Not verified"}
            </span>
          )}

          <button
            onClick={copy}
            className="ml-auto inline-flex items-center gap-1.5 rounded-lg px-2 py-1 text-xs text-muted transition hover:bg-surface-2 hover:text-ink"
          >
            {copied ? <Check size={13} /> : <Copy size={13} />}
            {copied ? "Copied" : "Copy"}
          </button>
        </div>

        {/* Collapsible sources */}
        {m.sources?.length > 0 && (
          <div className="mt-3">
            <button
              onClick={() => setShowSources((s) => !s)}
              aria-expanded={showSources}
              className="inline-flex items-center gap-1.5 text-xs font-medium text-muted transition hover:text-ink"
            >
              <ChevronDown
                size={14}
                className={`transition-transform ${showSources ? "rotate-180" : ""}`}
              />
              {m.sources.length} {m.sources.length === 1 ? "source" : "sources"}
            </button>

            {showSources && (
              <div className="mt-2 space-y-2">
                {m.sources.map((s, i) => (
                  <div
                    key={i}
                    className="rounded-xl border border-line bg-surface p-3"
                  >
                    <p className="mb-1 text-xs font-semibold text-cobalt dark:text-neon">
                      Source {i + 1}
                    </p>
                    <p className="line-clamp-4 text-xs leading-relaxed text-muted">
                      {s}
                    </p>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

/* Minimal markdown: **bold**, *italic*, `code`, and "* item" / "- item" bullets. */
function renderInline(text, keyBase) {
  const parts = text.split(/(\*\*[^*\n]+\*\*|`[^`\n]+`|\*[^*\s][^*\n]*\*)/g);
  return parts.map((p, i) => {
    const key = `${keyBase}-${i}`;
    if (p.startsWith("**") && p.endsWith("**") && p.length > 4)
      return <strong key={key} className="font-semibold">{p.slice(2, -2)}</strong>;
    if (p.startsWith("`") && p.endsWith("`") && p.length > 2)
      return (
        <code key={key} className="rounded bg-surface-2 px-1.5 py-0.5 text-[0.85em]">
          {p.slice(1, -1)}
        </code>
      );
    if (p.startsWith("*") && p.endsWith("*") && p.length > 2)
      return <em key={key}>{p.slice(1, -1)}</em>;
    return p;
  });
}

function renderMarkdown(content = "") {
  return content.split("\n").map((line, i) => {
    const bullet = line.match(/^\s*[*-]\s+(.*)$/);
    if (bullet)
      return (
        <div key={i} className="flex gap-2 pl-1">
          <span aria-hidden="true">&bull;</span>
          <span>{renderInline(bullet[1], i)}</span>
        </div>
      );
    return (
      <div key={i} className={line.trim() === "" ? "h-2" : undefined}>
        {renderInline(line, i)}
      </div>
    );
  });
}

function Thinking() {
  return (
    <div className="flex items-center gap-3">
      <div className="flex h-7 w-7 items-center justify-center rounded-lg bg-neon text-xs font-bold text-black">
        S
      </div>
      <div className="flex items-center gap-1.5">
        {[0, 150, 300].map((d) => (
          <span
            key={d}
            style={{ animationDelay: `${d}ms` }}
            className="h-2 w-2 animate-bounce rounded-full bg-cobalt dark:bg-neon"
          />
        ))}
        <span className="ml-2 text-xs text-muted">Retrieving and verifying</span>
      </div>
    </div>
  );
}
