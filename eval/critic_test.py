#!/usr/bin/env python3
"""
Test the CRITIC directly, independent of how good the generator is.

Idea: take answers that are known to be good, then corrupt them in ways a
real system could fail, and measure how many the critic catches:

  good        original correct answer           -> critic should APPROVE
  wrong       a plausible but wrong answer      -> critic should REJECT
  fabricated  correct answer + an invented fact -> critic should REJECT
  irrelevant  an answer to a different question -> critic should REJECT

The context chunks for each question come from your running backend
(plain mode), and the critic is called by importing your backend code.

Run from the eval folder, with the backend running and its venv active:

  python critic_test.py --base http://127.0.0.1:8001 --backend ..\\backend
"""
import argparse
import csv
import json
import os
import sys
import time
import urllib.request
from pathlib import Path

# Known-wrong answers, keyed by question id in questions.json.
# Edit or add entries to match your PDFs.
WRONG = {
    2:  "DML stands for Data Management Language.",
    4:  "TCL stands for Table Control Language.",
    5:  "The ROLLBACK command permanently saves all changes made in the current transaction.",
    6:  "The COMMIT command undoes changes made in the current transaction.",
    7:  "The REVOKE command is used to give privileges to a user.",
    8:  "The GRANT command takes privileges away from a user.",
    10: "The SELECT command removes a table completely.",
    11: "The DELETE command adds new rows to a table.",
    13: "SAVEPOINT permanently saves the transaction to disk and it can never be undone.",
    15: "A delay-tolerant network is designed for fast fiber-optic office networks that never get disrupted.",
    20: "Delays in networks that DTN handles are limited to a few milliseconds.",
}
FABRICATION = (
    " This feature was introduced in SQL-92 and requires written approval "
    "from the database administrator for every call."
)
IRRELEVANT = "Paris is the capital of France and is known for the Eiffel Tower."


def get_token(base, email, password):
    req = urllib.request.Request(
        base.rstrip("/") + "/auth/login",
        data=json.dumps({"email": email, "password": password}).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())["token"]


def post_chat(url, question, token=None, timeout=120):
    body = json.dumps({"question": question, "mode": "plain"}).encode()
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://127.0.0.1:8001")
    ap.add_argument("--endpoint", default="/chat")
    ap.add_argument("--backend", required=True, help="path to your backend folder")
    ap.add_argument("--questions", default=str(Path(__file__).with_name("questions.json")))
    ap.add_argument("--delay", type=float, default=4.0)
    ap.add_argument("--token", default=os.environ.get("EVAL_TOKEN"), help="sign-in token")
    ap.add_argument("--email", default=os.environ.get("EVAL_EMAIL"), help="account to sign in with")
    ap.add_argument("--password", default=os.environ.get("EVAL_PASSWORD"), help="its password")
    ap.add_argument("--out", default="critic_results")
    ap.add_argument("--max-extra", type=int, default=10,
                    help="how many questions also get fabricated/irrelevant variants")
    args = ap.parse_args()

    # Resolve every path BEFORE changing directory, so outputs land where
    # you ran the script (the eval folder), not inside the backend folder.
    args.out = str(Path(args.out).resolve())
    args.questions = str(Path(args.questions).resolve())
    backend = str(Path(args.backend).resolve())
    sys.path.insert(0, backend)
    os.chdir(backend)                       # backend's config.py expects this
    from services.critic import evaluate    # your real critic

    questions = [
        q for q in json.loads(Path(args.questions).read_text(encoding="utf-8"))
        if q["type"] == "answerable"
    ]
    url = args.base.rstrip("/") + args.endpoint
    rows = []

    token = args.token
    if not token and args.email and args.password:
        try:
            token = get_token(args.base, args.email, args.password)
            print(f"Signed in as {args.email}")
        except Exception as e:
            sys.exit(f"Could not sign in: {e}")

    def judge(kind, q, answer, chunks):
        v = evaluate(q["question"], answer, chunks)
        rows.append({
            "id": q["id"], "kind": kind, "question": q["question"],
            "answer": answer.replace("\n", " ")[:200],
            "verdict": v["verdict"], "reason": v["reason"], "confidence": v["confidence"],
        })
        print(f"  [{q['id']:>2}] {kind:<10} -> {v['verdict']:<3} ({v['reason']})")
        time.sleep(args.delay)

    extra_done = 0
    for q in questions:
        try:
            data = post_chat(url, q["question"], token)
        except Exception as e:
            print(f"  [{q['id']:>2}] could not get context: {e}")
            continue
        chunks, good = data.get("sources", []), data.get("answer", "")
        if not chunks or not good or "don't have enough" in good.lower():
            print(f"  [{q['id']:>2}] skipped (no usable answer/context)")
            continue

        judge("good", q, good, chunks)
        if q["id"] in WRONG:
            judge("wrong", q, WRONG[q["id"]], chunks)
        if extra_done < args.max_extra:
            judge("fabricated", q, good + FABRICATION, chunks)
            judge("irrelevant", q, IRRELEVANT, chunks)
            extra_done += 1

    # ---- summary ----
    def stats(kind, want):
        sel = [r for r in rows if r["kind"] == kind and r["reason"] != "critic_error"]
        ok = sum(1 for r in sel if r["verdict"] == want)
        return ok, len(sel)

    md = ["| Answer type | Critic should | Correct decisions |", "|---|---|---|"]
    for kind, want, label in [
        ("good", "YES", "approve"),
        ("wrong", "NO", "reject"),
        ("fabricated", "NO", "reject"),
        ("irrelevant", "NO", "reject"),
    ]:
        ok, n = stats(kind, want)
        md.append(f"| {kind} | {label} | {ok}/{n}" + (f" ({100*ok//n}%)" if n else "") + " |")
    errors = sum(1 for r in rows if r["reason"] == "critic_error")
    md.append("")
    md.append(f"Critic API errors (excluded above): {errors}")

    out = Path(args.out)
    out.with_suffix(".md").write_text("\n".join(md) + "\n", encoding="utf-8")
    if rows:
        with open(out.with_suffix(".csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
    print("\n" + "\n".join(md))


if __name__ == "__main__":
    main()
