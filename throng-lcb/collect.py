"""Collects the throng eval run lcb-1214b (four arms, 30 LiveCodeBench v6 AtCoder tasks) into a publishable dataset.
Keeps each answer's text (enough for `throng eval rescore`), drops transcripts and local paths."""
import json, sys, math
from pathlib import Path
RUNS = Path(sys.argv[1]); OUT = Path(__file__).parent
ARMS = {"lcb-1214b-haiku": "Claude Code + Haiku, single agent", "lcb-1214b-sonnet": "Claude Code + Sonnet, single agent",
        "lcb-1214b-ladder": "throng ladder (Haiku first, Sonnet on a failed public test)", "lcb-1214b-ladderstress": "throng ladder-stress (ladder + brute-force cross-check)"}
rows, runs = [], {}
for d, label in ARMS.items():
    runs[d] = {**json.load(open(RUNS / d / "run.json")), "label": label}
    for line in open(RUNS / d / "results.jsonl", encoding="utf-8"):
        r = json.loads(line); m = r["metrics"]
        out = json.load(open(r["output_file"], encoding="utf-8"))
        rows.append({"run": d, "arm_label": label, "arm": r["arm"], "models": r["models"], "task": r["task"], "pass": m["pass"], "answered": m.get("answered"),
                     "false_done": int(m.get("answered", 0) == 1 and m["pass"] == 0), "calls": m["calls"], "tokens_in": m["tokens_in"], "tokens_out": m["tokens_out"],
                     "cost_usd": m["cost_usd"], "latency_s": m["latency_s"], "output_blake3": r["output_blake3"], "answer_text": out["answer_text"].replace("Users\\Matthew", "Users\\user")})
with open(OUT / "results.jsonl", "w", encoding="utf-8") as f:
    for r in rows: f.write(json.dumps(r, ensure_ascii=False) + "\n")
def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (c - h) / d, (c + h) / d
def sign_p(w, l):
    n = w + l
    if n == 0: return 1.0
    k = min(w, l); return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)
summ = []
for d, label in ARMS.items():
    rs = [r for r in rows if r["run"] == d]; n = len(rs); k = sum(r["pass"] for r in rs)
    lo, hi = wilson(k, n); cost = sum(r["cost_usd"] for r in rs)
    summ.append({"run": d, "arm": label, "models": runs[d]["models"], "n": n, "solved": k, "pass_rate": round(k / n, 4), "wilson95": [round(lo, 3), round(hi, 3)],
                 "answered": sum(r["answered"] or 0 for r in rs), "false_done": sum(r["false_done"] for r in rs), "cost_usd_total": round(cost, 4),
                 "cost_usd_per_task": round(cost / n, 5), "cost_usd_per_solved": round(cost / max(k, 1), 5),
                 "latency_p50_s": round(sorted(r["latency_s"] for r in rs)[n // 2], 1), "tokens_per_task": round(sum(r["tokens_in"] + r["tokens_out"] for r in rs) / n)})
by = {(r["run"], r["task"]): r["pass"] for r in rows}
tasks = sorted({r["task"] for r in rows}); pairs = []
names = list(ARMS)
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        a, b = names[i], names[j]
        w = sum(1 for t in tasks if by[(a, t)] > by[(b, t)]); l = sum(1 for t in tasks if by[(a, t)] < by[(b, t)])
        pairs.append({"a": ARMS[a], "b": ARMS[b], "a_only": w, "b_only": l, "sign_test_p": round(sign_p(w, l), 3)})
meta = {"suite": runs[names[0]]["suite"], "suite_hash": runs[names[0]]["suite_hash"], "throng_version": runs[names[0]]["throng_version"], "budget_usd_per_task": runs[names[0]]["budget_usd"],
        "session_timeout_s": runs[names[0]]["session_timeout_s"], "parallel": runs[names[0]]["parallel"], "run_ids": {d: runs[d]["run_id"] for d in ARMS}, "tasks": tasks}
json.dump({"meta": meta, "summary": summ, "paired": pairs}, open(OUT / "summary.json", "w"), indent=1)
for s in summ: print(s["arm"], s["solved"], s["false_done"], s["cost_usd_per_task"])
for p in pairs: print(p)
