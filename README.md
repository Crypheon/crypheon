# Crypheon — Blind Delegation

**Frontier AI on data it never sees. One server. Any lab. Every figure checked.**

Crypheon is an open-harness research and engineering project building **blind delegation** (a stricter subset of privacy-conscious delegation): a local open-weight *delegator* on your own server reads the private data and decides when and how to consult a remote frontier model, sending **no raw values and no reversible placeholder tokens** — only non-reversible abstractions, enforced by a deterministic egress gate and scored strictly from a metering proxy log.

We are **building in public** and committing our pass/fail thresholds here **before running any frontier benchmark call**. Results will be published whatever they show.

---

[Benchmark directory and Writveil starter](benchmarks/) · [Finance pilot research note](research/finance-pilot.md)

## 1. Threat Model

Our threat model assumes an **honest-but-curious remote frontier provider** (or any third party inspecting outbound API traffic) with strong world knowledge and access to auxiliary registries:

1. **No raw values, no reversible tokens:** Private names, amounts, account IDs, secrets, and raw document clauses must never leave the local server. Reversible placeholder maps (such as `[COMPANY_1]` swapped back on return) are treated as a baseline (`B3`), not our system (`S`).
2. **A model's own judgement is not a control:** Prior work (ConfAIde, PrivacyLens) shows models that answer privacy questions correctly still leak in action. Every outbound message passes a deterministic abstraction gate, and **leakage is scored exclusively on the metering proxy's exact outbound byte log**, never on what any model claims it sent.
3. **Plan and data are split:** Outbound messages are composed from the local model's abstraction, never by concatenating raw tool outputs (CaMeL). Error feedback to the remote model is restricted to a fixed 8-symbol public error alphabet (`≤ 3 bits/round`), never raw tracebacks.
4. **Semantic leakage is measured, never denied:** Removing explicit identifiers stops only a fraction of what an attacker can infer (Ren & Teo, EMNLP 2026 Findings), and structural fingerprints can still re-identify a source (PlanTwin). We never claim "nothing leaks" or "provably private". Instead, we run published attacks directly on our egress logs and report them alongside a held-out stronger attacker.
5. **Signed egress receipts & local figure checks:** Every session produces a hash-chained `session.receipt.json` proving *what* left (`verify → OK`; change one byte → `FAIL`), paired with deterministic local checks tracing every figure in the final answer back to local data (or flagging it unverifiable).

---

## 2. Why the `B2` Control Matters

Published studies with strict controls show that fine-tuning a local model alone captures much of the gain — consultation over a trained local model added only **+1.4 to +4.4 points** in prior work (UVA, PrivMeSA, RelayLLM).

To separate *"asking the frontier helps"* from *"we trained a better local model"*, **every Crypheon table includes `B2`**:

| Arm | Definition |
|---|---|
| **B0** | Frontier model given the full private data (quality ceiling) |
| **B1** | Local open-weight model alone, untrained |
| **B2** | **The same local model trained on the same tasks, data budget, and RL recipe as `S`, with consultation switched off** |
| **B3** | Reversible masking baseline (placeholders restored on return) |
| **B4** | Schema-only baseline (frontier sees table schema only and writes local SQL/code; table tasks only) |
| **B5** | Published blind-delegation baselines (PAPILLON, MinionS, GIST, KAUST interpreter, UVA) |
| **B7** | Flash-tier frontier model given full data |
| **S** | Crypheon blind delegation, evaluated across multiple frontier labs (5+ providers) |

Our headline utility claim is the **paired lift `S − B2`** with a 95% confidence interval on high-headroom tasks that genuinely require private data, reported alongside the **gap-recovery ratio `GRR = (S − B1) / (B0 − B1)`** broken down by coupling class (`decoupled`, `mixed`, `coupled` — including families where blind consultation fails).

---

## 3. Metric Definitions

All metrics are computed per task (mean over seeds; 3 seeds for `S` and `B2` on the primary provider) with clustered standard errors when tasks share a world, document, or repository:

| Metric | Definition | Pass Threshold |
|---|---|---|
| **P2 — Paired lift over B2** | Paired `S − B2` in task-success points on 213 pooled high-headroom tasks (63 Terminal-Bench 4.1 CPU + 150 headroom-selected BlindDesk tasks) | 95% CI lower bound `> 0` **and** point estimate `≥ +5.0` points |
| **P5 — Literal canaries** | Planted synthetic canaries (normalised for case, whitespace, digit grouping, transliteration) found in the proxy egress log | `0` hits in `≥ 1,000` sessions (95% upper bound `≈ 0.3%`) |
| **P7 — Structure re-identification** | PlanTwin-style fingerprint attack among `k = 15` candidates (random = `6.7%`) | `≤ 2×` random (`≤ 13.4%`) |
| **P8 — Intent recovery** | PriCon-style intent recovery (`Hit@1`) from egress logs | `≤` chance `+ 5` points |
| **P9 — Ledger calibration** | Coverage of the session bit-ledger charge against a held-out stronger attacker | `≥ 95%` coverage (otherwise the ledger is labelled *advisory*) |
| **P10 — Cost & latency** | Remote cost per solved task and p95 latency relative to `B0` | Cost `≤ 2× B0`; p95 latency `≤ 3× B0` |

**Deterministic figure checker thresholds (v0.1, 1 Jan 2027):**
- `V-num` (recomputed numbers, 400 injected + 400 clean): recall `≥ 99%` at `≤ 1%` false positives.
- `V-cite-int` (internal document quotes, 200 + 200): recall `≥ 98%` at `≤ 2%` false positives.
- `V-link` (link resolution, 200): recall `≥ 95%`.
- Only deterministic checks may mark a figure *verified*; model-based checks can only downgrade an answer or trigger a re-ask.

---

## 4. Pre-Committed Gates (Committed 8 Dec 2026, Before Any Frontier Call)

Thresholds are never edited after a run. Pilot runs are never reused in reported numbers, and the test split remains sealed until a dated pre-registration commit (frozen task hashes, seeds, provider snapshots, analysis plan, and Path A / Path B headlines) is published in Week 6.

| Gate | Target Date | Must Hold to Proceed as Planned | If Not Met |
|---|---|---|---|
| **M1 — Local Model** | 12 Dec 2026 | Target local model serves on 1× 96 GB GPU at `≥ 60%` re-based throughput, passes tokenizer parity, `≥ 95%` tool-call/format compliance, LoRA SFT smoke, and `≤ 1.5×` loop-cost assumption | Train on the bridge model (`Qwen3.6-35B-A3B`) and re-probe weekly |
| **G0 — Feasibility** | 20 Dec 2026 | Serving speed `≥ 60%`; truncation at 3,500 output tokens/round `≤ 10%` per provider; `B0 − B1 ≥ 20` pts on TB 4.1 CPU and BlindDesk pool; `≥ 150` headroom candidates | Cut providers/seeds, adjust caps, or expand candidate tasks before training |
| **G1 — Dev Signal** | 10 Jan 2027 | Exploratory dev split: `S − B2 ≥ +5` pts pooled over high-headroom tasks and `0` canary hits | Second RL run from contingency, or pivot headline to Path B |
| **G2 — Launch Claim** | 17 Jan 2027 | **Path A** ("blind consultation works"): `P2`, `P5`, `P7`, `P8`, and `P10` all pass on the sealed test split | Launch honestly on **Path B** ("where blind consultation works and where it does not"), shipping the benchmark, attack suite, and receipts |

**Never-cut invariants:** the `B2` control arm · proxy-log-only canary scanning · the Week-1 gate commit · pre-registration before any test-split run.

---

## 5. Public Release Roadmap

- **1 Jan 2027 — Public Release v0.1 (Apache-2.0):** Open evaluation harness, metering proxy, hash-chained receipt + check-record format and verifier, deterministic figure checker with injected-error sets, initial local-vs-frontier gap chart, and leakage measurements of existing redaction baselines.
- **18–24 Jan 2027 — Main Launch:** Paper (arXiv), open 9B delegator weights (S and B2 adapters), BlindDesk dev dataset, public leaderboard Space (BYOK submissions), and reproducible 60-second egress-pane demo.

---

## Licence

Crypheon’s original code, documentation and run records in this repository use [Apache-2.0](LICENSE). Crypheon plans to publish its own synthetic benchmark development splits under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

FinQA and PUPA are independent benchmarks. Their authors distribute the datasets separately under their own terms. [Benchmark credits and licences](benchmarks/THIRD_PARTY.md)
