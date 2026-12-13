# Benchmarks and replays

Crypheon created Writveil and the finance pilot. For FinQA and PUPA, we publish our own replay scripts and aggregate measurements. Download the source data from the authors using the links in each guide. [Credits and licences](THIRD_PARTY.md)

| Benchmark | What you can do |
|---|---|
| [Writveil](writveil/) | Generate print orders from a seed, give them to a local model and grade its answers. |
| [Finance pilot](#finance-pilot) | Compare four ways of solving the same 40 finance tasks. |
| [PUPA](pupa/) | Compare how often Crypheon blocked original requests and rewrites. |
| [FinQA](finqa/) | Check a local model’s arithmetic on public financial reports. |

## Finance pilot

The pilot design and results below are Crypheon’s work, covered by [Apache-2.0](../LICENSE).

We gave Gemma 4 12B the same 40 synthetic finance tasks in each setting. All four used the same local model, quantization and 8,000-token allowance per step. In the two helper settings, the local model could consult Gemma 4 26B through a filter. Each task ran once per setting.

| Setting | Hard tasks (32) | Controls (8) | Total correct |
|---|---:|---:|---:|
| Working alone | 9 | 8 | 17/40 |
| Asking a question | 12 | 8 | 20/40 |
| Asking for a checklist | 8 | 8 | 16/40 |
| Given our written checklist | 16 | 8 | 24/40 |

These are regraded totals from a development pilot that predates Writveil v1. The three-task gain with open-ended questions is inconclusive (paired test on the hard tasks, p ≈ 0.45). Asking for a checklist did worse. Supplying the written method in advance was a privileged reference. With the larger 26B model as the local worker, the corresponding solo and supplied-checklist totals were 18/40 and 23/40. The runs used off-the-shelf Gemma models in four-bit precision.

The open-ended setting sent questions on 29 tasks. A later scan found one lightly edited contract sentence in those questions. Task accuracy alone says little about what a helper learns.
