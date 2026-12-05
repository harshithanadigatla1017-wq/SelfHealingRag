import { useState } from "react";
import {
  ArrowLeft,
  ArrowRight,
  Eye,
  EyeOff,
  Loader2,
  Lock,
  Mail,
} from "lucide-react";

import { errorMessage, login, signup } from "../services/api";

const EMAIL_RE = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;

const POINTS = [
  "Answers checked against your own documents",
  "Unsupported answers are retried automatically",
  "Clear refusals instead of confident guesses",
];

/**
 * Props
 *  onAuthed(user)  called after a successful sign in or sign up
 *  onBack()        returns to the landing page
 */
export default function AuthPage({ onAuthed, onBack }) {
  const [mode, setMode] = useState("signin"); // "signin" | "signup"
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [show, setShow] = useState(false);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const isSignup = mode === "signup";

  const switchMode = (next) => {
    setMode(next);
    setError("");
    setConfirm("");
  };

  const validate = () => {
    if (!EMAIL_RE.test(email.trim())) return "Enter a valid email address.";
    if (isSignup && password.length < 8)
      return "Password must be at least 8 characters.";
    if (!isSignup && !password) return "Enter your password.";
    if (isSignup && password !== confirm) return "Passwords do not match.";
    return "";
  };

  const submit = async (e) => {
    e.preventDefault();
    if (busy) return;

    const problem = validate();
    if (problem) {
      setError(problem);
      return;
    }

    setError("");
    setBusy(true);
    try {
      const user = isSignup
        ? await signup(email.trim(), password)
        : await login(email.trim(), password);
      onAuthed(user);
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="h-full overflow-y-auto bg-neon text-black">
      {/* Top bar */}
      <header className="mx-auto flex max-w-6xl items-center justify-between px-6 py-5">
        <div className="flex items-center gap-2.5">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-cobalt text-sm font-bold text-neon">
            S
          </div>
          <span className="text-sm font-semibold tracking-tight">
            Self-Healing RAG
          </span>
        </div>
        <button
          onClick={onBack}
          className="inline-flex items-center gap-2 rounded-full px-4 py-2 text-sm font-medium text-cobalt transition hover:bg-cobalt/10"
        >
          <ArrowLeft size={15} /> Back to home
        </button>
      </header>

      <main className="mx-auto grid max-w-6xl items-center gap-12 px-6 pb-16 pt-4 lg:grid-cols-[1.1fr_0.9fr] lg:pt-10">
        {/* Left: message (large screens) */}
        <section className="hidden lg:block">
          <div className="flex items-center gap-3">
            <span className="text-xs font-bold uppercase tracking-[0.25em] text-cobalt">
              {isSignup ? "Create your account" : "Sign in"}
            </span>
            <span className="h-px w-16 bg-cobalt" />
          </div>

          <h1 className="mt-6 text-6xl font-extrabold leading-[0.95] tracking-tight text-cobalt">
            {isSignup ? (
              <>
                Start asking
                <br />
                better questions.
              </>
            ) : (
              <>
                Welcome
                <br />
                back.
              </>
            )}
          </h1>

          <ul className="mt-8 space-y-3">
            {POINTS.map((p) => (
              <li key={p} className="flex items-center gap-3 text-base">
                <span className="h-2.5 w-2.5 shrink-0 rounded-sm bg-cobalt" />
                {p}
              </li>
            ))}
          </ul>

          {/* Halftone texture */}
          <div
            aria-hidden="true"
            className="mt-10 h-28 max-w-md rounded-2xl opacity-90"
            style={{
              backgroundImage:
                "radial-gradient(circle, #0864E8 2.2px, transparent 2.4px)",
              backgroundSize: "14px 14px",
              WebkitMaskImage:
                "linear-gradient(to right, black, transparent)",
              maskImage: "linear-gradient(to right, black, transparent)",
            }}
          />
        </section>

        {/* Right: form card */}
        <section className="mx-auto w-full max-w-md">
          <div className="rounded-3xl border border-black/10 bg-white p-7 shadow-[0_10px_0_0_rgba(0,0,0,0.9)] sm:p-9">
            <h2 className="text-2xl font-extrabold tracking-tight">
              {isSignup ? "Create your account" : "Sign in to continue"}
            </h2>
            <p className="mt-1 text-sm text-black/60">
              {isSignup
                ? "Use your email and a password of at least 8 characters."
                : "Enter your email and password."}
            </p>

            {/* Mode switch */}
            <div
              role="tablist"
              aria-label="Sign in or create account"
              className="mt-6 grid grid-cols-2 rounded-full bg-black/5 p-1"
            >
              {[
                ["signin", "Sign in"],
                ["signup", "Create account"],
              ].map(([key, label]) => (
                <button
                  key={key}
                  role="tab"
                  type="button"
                  aria-selected={mode === key}
                  onClick={() => switchMode(key)}
                  className={`rounded-full px-3 py-2 text-sm font-semibold transition ${
                    mode === key
                      ? "bg-cobalt text-white"
                      : "text-black/60 hover:text-black"
                  }`}
                >
                  {label}
                </button>
              ))}
            </div>

            <form onSubmit={submit} noValidate className="mt-6 space-y-4">
              <Field label="Email" icon={<Mail size={16} />}>
                <input
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  autoComplete="email"
                  placeholder="you@example.com"
                  className="w-full bg-transparent py-3 text-sm outline-none placeholder:text-black/35 focus-visible:outline-none"
                />
              </Field>

              <Field label="Password" icon={<Lock size={16} />}>
                <input
                  type={show ? "text" : "password"}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  autoComplete={isSignup ? "new-password" : "current-password"}
                  placeholder={isSignup ? "At least 8 characters" : "Your password"}
                  className="w-full bg-transparent py-3 text-sm outline-none placeholder:text-black/35 focus-visible:outline-none"
                />
                <button
                  type="button"
                  onClick={() => setShow((s) => !s)}
                  aria-label={show ? "Hide password" : "Show password"}
                  className="rounded-md p-1.5 text-black/50 transition hover:text-black"
                >
                  {show ? <EyeOff size={16} /> : <Eye size={16} />}
                </button>
              </Field>

              {isSignup && (
                <Field label="Confirm password" icon={<Lock size={16} />}>
                  <input
                    type={show ? "text" : "password"}
                    value={confirm}
                    onChange={(e) => setConfirm(e.target.value)}
                    autoComplete="new-password"
                    placeholder="Repeat your password"
                    className="w-full bg-transparent py-3 text-sm outline-none placeholder:text-black/35 focus-visible:outline-none"
                  />
                </Field>
              )}

              <div aria-live="polite">
                {error && (
                  <p
                    role="alert"
                    className="rounded-xl border border-red-700/30 bg-red-50 px-4 py-3 text-sm font-medium text-red-800"
                  >
                    {error}
                  </p>
                )}
              </div>

              <button
                type="submit"
                disabled={busy}
                className="inline-flex w-full items-center justify-center gap-2 rounded-full bg-cobalt px-6 py-3.5 text-sm font-semibold text-white shadow-[0_6px_0_0_rgba(0,0,0,0.9)] transition hover:translate-y-0.5 hover:shadow-[0_4px_0_0_rgba(0,0,0,0.9)] disabled:cursor-not-allowed disabled:opacity-70"
              >
                {busy ? (
                  <Loader2 size={16} className="animate-spin" />
                ) : (
                  <>
                    {isSignup ? "Create account" : "Sign in"}
                    <ArrowRight size={16} />
                  </>
                )}
              </button>
            </form>

            <p className="mt-6 text-center text-sm text-black/60">
              {isSignup ? "Already have an account? " : "New here? "}
              <button
                type="button"
                onClick={() => switchMode(isSignup ? "signin" : "signup")}
                className="font-semibold text-cobalt underline-offset-4 hover:underline"
              >
                {isSignup ? "Sign in" : "Create an account"}
              </button>
            </p>
          </div>
        </section>
      </main>
    </div>
  );
}

function Field({ label, icon, children }) {
  return (
    <label className="block">
      <span className="mb-1.5 block text-xs font-bold uppercase tracking-wider text-black/70">
        {label}
      </span>
      <span className="flex items-center gap-2.5 rounded-xl border border-black/20 bg-white px-3.5 transition focus-within:border-cobalt focus-within:ring-2 focus-within:ring-cobalt/30">
        <span className="shrink-0 text-black/45">{icon}</span>
        {children}
      </span>
    </label>
  );
}
