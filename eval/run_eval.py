#!/usr/bin/env python3
"""
Evaluate the Self-Healing RAG backend.

Runs every question in questions.json against /chat in up to three modes and
writes a results table you can paste into the README.

  python run_eval.py                       # all three modes
  python run_eval.py --modes full          # just the current backend behaviour
  python run_eval.py --base http://127.0.0.1:8000 --endpoint /chat

Modes (the backend must honour a "mode" field, see README_EVAL.md):
  plain   retrieve + generate only, no critic
  critic  one pass, critic can veto the answer, no retries
  full    critic + query-rewrite retry loop (your self-healing workflow)

Standard library only, no installs needed.
"""
import argparse
import csv
import json
import os
import re
import statistics
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

REFUSAL_TEXT = re.compile(
    r"(don'?t|do not|does not|doesn'?t) (have|contain) enough (verified )?information"
    r"|couldn'?t find a reliable answer|not (found|mentioned|covered) in the"
    r"|could not generate a sufficiently supported answer"
    r"|cannot (be )?answer|no (relevant|supporting) (information|context)",
    re.I,
)
REFUSAL_STATUS = re.compile(
    r"no_supporting|insufficient|refus|not_found|unsupported|validation_failed", re.I
)


# Backend-side API failures. These are NOT refusals and must not be graded as such.
ERROR_STATUS = re.compile(r"critic_error|generation_error", re.I)


def get_token(base, email, password):
    """Sign in and return a token (the backend requires it after the login update)."""
    req = urllib.request.Request(
        base.rstrip("/") + "/auth/login",
        data=json.dumps({"email": email, "password": password}).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())["token"]


def call_chat(url, question, mode, timeout, token=None):
    body = json.dumps({"question": question, "mode": mode}).encode()
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            data = json.loads(r.read().decode())
        return data, time.perf_counter() - start, None
    except urllib.error.HTTPError as e:
        return None, time.perf_counter() - start, f"HTTP {e.code}: {e.read().decode()[:150]}"
    except Exception as e:  # timeouts, connection refused, bad JSON
        return None, time.perf_counter() - start, str(e)[:150]


def is_refusal(data):
    answer = str(data.get("answer", ""))
    return bool(
        data.get("refused")
        or REFUSAL_STATUS.search(str(data.get("status", "")))
        or REFUSAL_STATUS.search(str(data.get("critic_reason", "")))
        or REFUSAL_TEXT.search(answer)
    )


def norm(text):
    # Lowercase, drop markdown markers, collapse any run of whitespace.
    # (An answer with "Transaction  Control" (two spaces) must still match.)
    return re.sub(r"[\s*_`]+", " ", str(text).lower()).strip()


def matches(answer, q):
    a = norm(answer)
    if "expect_all" in q and not all(norm(k) in a for k in q["expect_all"]):
        return False
    if "expect_any" in q:
        return any(norm(k) in a for k in q["expect_any"])
    return True


def grade(q, data):
    refused = is_refusal(data)
    if q["type"] == "answerable":
        if refused:
            return "false_refusal"
        return "correct" if matches(str(data.get("answer", "")), q) else "wrong"
    return "correct_refusal" if refused else "hallucinated"


def pct(n, d):
    return f"{100 * n / d:.0f}%" if d else "n/a"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://127.0.0.1:8000")
    ap.add_argument("--endpoint", default="/chat")
    ap.add_argument("--questions", default=str(Path(__file__).with_name("questions.json")))
    ap.add_argument("--modes", default="plain,critic,full")
    ap.add_argument("--out", default="results")
    ap.add_argument("--timeout", type=float, default=120)
    ap.add_argument("--delay", type=float, default=1.0, help="seconds between calls (API rate limits)")
    ap.add_argument("--token", default=os.environ.get("EVAL_TOKEN"), help="sign-in token")
    ap.add_argument("--email", default=os.environ.get("EVAL_EMAIL"), help="account to sign in with")
    ap.add_argument("--password", default=os.environ.get("EVAL_PASSWORD"), help="its password")
    args = ap.parse_args()

    questions = json.loads(Path(args.questions).read_text(encoding="utf-8"))
    modes = [m.strip() for m in args.modes.split(",") if m.strip()]
    url = args.base.rstrip("/") + args.endpoint
    rows, summary = [], {}

    token = args.token
    if not token and args.email and args.password:
        try:
            token = get_token(args.base, args.email, args.password)
            print(f"Signed in as {args.email}")
        except Exception as e:
            sys.exit(f"Could not sign in: {e}")
    if not token:
        print("Note: no sign-in given. If every question shows 'HTTP 401', run again with "
              "--email you@example.com --password yourpassword")

    for mode in modes:
        print(f"\n== mode: {mode} ({len(questions)} questions) ==")
        counts = dict(correct=0, wrong=0, false_refusal=0, correct_refusal=0, hallucinated=0, error=0)
        latencies, attempts = [], []
        for q in questions:
            data, secs, err = call_chat(url, q["question"], mode, args.timeout, token)
            if not err and (
                ERROR_STATUS.search(str(data.get("status", "")))
                or ERROR_STATUS.search(str(data.get("critic_reason", "")))
            ):
                err = f"backend {data.get('status')}"
            if err:
                counts["error"] += 1
                result = "error"
                answer = err
            else:
                result = grade(q, data)
                counts[result] += 1
                answer = str(data.get("answer", "")).replace("\n", " ")
                latencies.append(secs)
                attempts.append(data.get("attempts") or 1)
            rows.append({
                "mode": mode, "id": q["id"], "type": q["type"], "question": q["question"],
                "result": result, "seconds": round(secs, 2),
                "attempts": "" if err else (data.get("attempts") or 1),
                "confidence": "" if err else data.get("confidence", ""),
                "answer": answer[:300],
                "manual_check": "",  # fill in by hand for answers you want to double-check
            })
            print(f"  [{q['id']:>2}] {result:<16} {secs:5.1f}s  {q['question'][:55]}")
            time.sleep(args.delay)

        n_ans = sum(1 for q in questions if q["type"] == "answerable")
        n_un = sum(1 for q in questions if q["type"] == "unanswerable")
        summary[mode] = {
            "accuracy": pct(counts["correct"], n_ans),
            "false_refusals": pct(counts["false_refusal"], n_ans),
            "hallucination": pct(counts["hallucinated"], n_un),
            "correct_refusal": pct(counts["correct_refusal"], n_un),
            "avg_latency": f"{statistics.mean(latencies):.1f}s" if latencies else "n/a",
            "avg_attempts": f"{statistics.mean(attempts):.2f}" if attempts else "n/a",
            "errors": counts["error"],
        }

    # ---- write outputs ----
    out = Path(args.out)
    out.with_suffix(".json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    with open(out.with_suffix(".csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    n_ans = sum(1 for q in questions if q["type"] == "answerable")
    n_un = len(questions) - n_ans
    md = [
        f"Evaluation on {len(questions)} questions ({n_ans} answerable, {n_un} unanswerable).",
        "",
        "| Mode | Accuracy (answerable) | False refusals | Hallucination (unanswerable) | Correct refusals | Avg latency | Avg attempts | Errors |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for mode, s in summary.items():
        md.append(
            f"| {mode} | {s['accuracy']} | {s['false_refusals']} | {s['hallucination']} | "
            f"{s['correct_refusal']} | {s['avg_latency']} | {s['avg_attempts']} | {s['errors']} |"
        )
    out.with_suffix(".md").write_text("\n".join(md) + "\n", encoding="utf-8")

    print("\n" + "\n".join(md))
    print(f"\nSaved: {out.with_suffix('.md')}, {out.with_suffix('.csv')}, {out.with_suffix('.json')}")
    if len(summary) > 1 and len({json.dumps({k: v for k, v in s.items() if k != 'avg_latency'}) for s in summary.values()}) == 1:
        print("\nNOTE: all modes gave identical results. Your backend probably ignores the "
              "'mode' field, so you are measuring the same pipeline three times.")


if __name__ == "__main__":
    sys.exit(main())
