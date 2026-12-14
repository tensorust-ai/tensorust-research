---
license: cc-by-4.0
pretty_name: throng LiveCodeBench v6 AtCoder cost-ladder head-to-head
tags: [code-generation, benchmark, agents, livecodebench, claude-code]
configs:
- config_name: results
  data_files: results.jsonl
---

# throng LiveCodeBench v6 AtCoder cost-ladder head-to-head

30 LiveCodeBench v6 AtCoder tasks (code_generation_lite test6, January to April 2025), four arms, one run each on December 14 2026, throng 0.5.0.

| arm | solved | false done | $ per task |
|---|---|---|---|
| Claude Code + Haiku, single agent | 29/30 | 1 | $0.0087 |
| Claude Code + Sonnet, single agent | 24/30 | 6 | $0.0320 |
| throng ladder (Haiku first, Sonnet on a failed public test) | 26/30 | 4 | $0.0086 |
| throng ladder-stress (ladder + brute-force cross-check) | 26/30 | 4 | $0.0104 |

Results page with method, paired sign tests and caveats: https://research.tensorust.com/throng-lcb/

`results.jsonl`: one row per task and arm with pass, answered, false_done, calls, tokens, cost, latency, the answer text and the blake3 hash of the original output file (`throng eval rescore` re-checks any row). `summary.json`: per-arm totals and paired sign tests. `collect.py` builds both from a `throng eval run` output folder.

throng: https://throng.tensorust.com/?channel=throng-benchmark (source: https://github.com/Mattbusel/throng)
