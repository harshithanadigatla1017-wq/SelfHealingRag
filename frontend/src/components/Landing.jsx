import { useMemo } from "react";
import {
  ArrowRight,
  Database,
  FileSearch,
  RefreshCcw,
  ShieldCheck,
  Sparkles,
} from "lucide-react";

const STACK = ["Gemini", "FastAPI", "ChromaDB", "React"];

const STEPS = [
  {
    icon: FileSearch,
    title: "Retrieve",
    text: "Your PDFs are split into chunks and embedded. The closest passages to your question are pulled from ChromaDB.",
  },
  {
    icon: Sparkles,
    title: "Generate",
    text: "Gemini writes an answer using only the retrieved passages, never from memory.",
  },
  {
    icon: ShieldCheck,
    title: "Critique",
    text: "A critic checks every claim against the source text and scores the answer.",
  },
  {
    icon: RefreshCcw,
    title: "Heal",
    text: "If the answer is unsupported, the query is rewritten and the loop retries. If nothing holds up, it says so.",
  },
];

/* Original halftone motif: a document made of dots. */
function HalftoneDocument() {
  const dots = useMemo(() => {
    const out = [];
    const cols = 30;
    const rows = 38;
    const gap = 11;
    const fold = 9; // size of the folded corner, in cells
    for (let r = 0; r < rows; r++) {
      for (let c = 0; c < cols; c++) {
        // page outline with a cut corner at the top right
        const inPage = c >= 2 && c < cols - 2 && r >= 2 && r < rows - 2;
        const cut = c - (cols - 3) + (fold - r + 2) > 0 && r < fold + 2 && c > cols - 3 - fold;
        if (!inPage || cut) continue;

        // dot size fades from heavy (top) to light (bottom)
        let radius = 4.2 * (1 - r / rows) + 0.7;

        // "text lines": thin bands where dots shrink, for a readable look
        const band = r > 12 && (r - 12) % 5 < 2 && c > 5 && c < cols - 6;
        if (band) radius = 0.5;

        out.push({ x: c * gap + gap / 2, y: r * gap + gap / 2, r: radius });
      }
    }
    return { dots: out, w: cols * gap, h: rows * gap };
  }, []);

  return (
    <svg
      viewBox={`0 0 ${dots.w} ${dots.h}`}
      className="h-full w-full text-cobalt"
      role="img"
      aria-label="Halftone illustration of a document"
    >
      {dots.dots.map((d, i) => (
        <circle key={i} cx={d.x} cy={d.y} r={d.r} fill="currentColor" />
      ))}
    </svg>
  );
}

export default function Landing({ onStart }) {
  return (
    <div className="h-full overflow-y-auto bg-neon text-black">
      {/* Nav */}
      <header className="mx-auto flex max-w-6xl items-center justify-between px-6 py-5">
        <div className="flex items-center gap-2.5">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-cobalt text-sm font-bold text-neon">
            S
          </div>
          <span className="text-sm font-semibold tracking-tight">
            Self-Healing RAG
          </span>
        </div>

        <nav className="flex items-center gap-2">
          <a
            href="#how"
            className="hidden rounded-full px-4 py-2 text-sm font-medium text-cobalt transition hover:bg-cobalt/10 sm:block"
          >
            How it works
          </a>
          <button
            onClick={onStart}
            className="inline-flex items-center gap-2 rounded-full border border-cobalt px-4 py-2 text-sm font-semibold text-cobalt transition hover:bg-cobalt hover:text-neon"
          >
            Launch app <ArrowRight size={15} />
          </button>
        </nav>
      </header>

      {/* Hero */}
      <section className="mx-auto grid max-w-6xl items-center gap-8 px-6 pb-16 pt-8 md:grid-cols-[1.2fr_0.8fr] md:pt-14">
        <div>
          <div className="flex items-center gap-3">
            <span className="text-xs font-bold uppercase tracking-[0.25em] text-cobalt">
              A modern guide to your PDFs
            </span>
            <span className="h-px w-16 bg-cobalt" />
          </div>

          <h1 className="mt-6 text-5xl font-extrabold leading-[0.95] tracking-tight text-cobalt sm:text-7xl">
            Ask your
            <br />
            documents.
            <br />
            Trust the
            <br />
            answer.
          </h1>

          <p className="mt-6 max-w-md text-base leading-relaxed text-black/80">
            Upload PDFs and ask in plain language. Every answer is checked
            against the source text, and retried when it does not hold up.
          </p>

          <div className="mt-8 flex flex-wrap items-center gap-3">
            <button
              onClick={onStart}
              className="inline-flex items-center gap-2 rounded-full bg-cobalt px-7 py-3.5 text-sm font-semibold text-white shadow-[0_8px_0_0_rgba(0,0,0,0.9)] transition hover:translate-y-0.5 hover:shadow-[0_6px_0_0_rgba(0,0,0,0.9)]"
            >
              Start chatting <ArrowRight size={16} />
            </button>
            <a
              href="#how"
              className="rounded-full border border-black/30 px-6 py-3.5 text-sm font-semibold transition hover:border-cobalt hover:text-cobalt"
            >
              See how it works
            </a>
          </div>

          <ul className="mt-10 flex flex-wrap gap-2">
            {STACK.map((s) => (
              <li
                key={s}
                className="rounded-full border border-cobalt/40 px-3.5 py-1.5 text-xs font-semibold text-cobalt"
              >
                {s}
              </li>
            ))}
          </ul>
        </div>

        <div className="mx-auto aspect-[30/38] w-full max-w-sm md:max-w-none">
          <HalftoneDocument />
        </div>
      </section>

      {/* How it works */}
      <section id="how" className="bg-cobalt text-white">
        <div className="mx-auto max-w-6xl px-6 py-16">
          <div className="flex items-center gap-3">
            <span className="text-xs font-bold uppercase tracking-[0.25em] text-neon">
              The self-healing loop
            </span>
            <span className="h-px w-16 bg-neon" />
          </div>
          <h2 className="mt-4 max-w-xl text-3xl font-extrabold tracking-tight sm:text-4xl">
            Four steps between your question and a verified answer.
          </h2>

          <div className="mt-10 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {STEPS.map((s, i) => (
              <div
                key={s.title}
                className="rounded-2xl border border-white/20 bg-white/5 p-5"
              >
                <div className="flex items-center justify-between">
                  <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-neon text-black">
                    <s.icon size={20} />
                  </span>
                  <span className="text-sm font-semibold text-white/60">
                    0{i + 1}
                  </span>
                </div>
                <h3 className="mt-5 text-lg font-bold">{s.title}</h3>
                <p className="mt-2 text-sm leading-relaxed text-white/80">
                  {s.text}
                </p>
              </div>
            ))}
          </div>

          <div className="mt-12 flex flex-wrap items-center justify-between gap-4 border-t border-white/20 pt-6">
            <p className="flex items-center gap-2 text-sm text-white/80">
              <Database size={16} className="text-neon" />
              Your documents stay in your own ChromaDB store.
            </p>
            <button
              onClick={onStart}
              className="inline-flex items-center gap-2 rounded-full bg-neon px-6 py-3 text-sm font-semibold text-black transition hover:brightness-95"
            >
              Start chatting <ArrowRight size={16} />
            </button>
          </div>
        </div>
      </section>

      <footer className="bg-neon px-6 py-6 text-center text-xs text-black/70">
        Developed by Harshitha Nadigatla. 2026 Self-Healing RAG.
      </footer>
    </div>
  );
}
