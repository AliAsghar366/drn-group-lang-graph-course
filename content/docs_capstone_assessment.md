# Final Capstone Assessment (50 % of a graded course)

## Brief
Pick one option and defend your work in a 5-minute demo:

1. **Decay identifier** (starter: `day_07_capstone/science_option/decay_identifier.py`): fit a counts file, identify the isotope from reference evidence, and get human approval.
2. **Literature plus calculation:** add a calculation tool (for example `common.decay.particle_in_box_energy_ev`) to the reference system so the report has a computed section next to evidence and analysis.
3. **Extend the reference system** (`langgraph_masterclass/day_07_capstone/`). You may add **one** of: a new retrieval source, a stricter verifier, a new evaluator plus dataset cases, a second approval level, or a feature of your own (agree it with your instructor).

## Non-negotiable requirements
1. Evidence stays separate from model analysis; every claim cites evidence ids.
2. Per-source failures are isolated; no usable evidence ends in `insufficient_evidence`.
3. Nothing is published without human approval.
4. Tests pass (`pytest tests -q`) and the evaluation gate stays green (`python evals/run_evals.py`).
5. No secrets in code.

## Deliverables
| # | Deliverable | Format |
|---|---|---|
| 1 | Source code of your extension | repository |
| 2 | New or updated tests (≥ 3 meaningful tests) | pytest |
| 3 | Eval results and any dataset/baseline change with justification | text output |
| 4 | Short design note (≤ 1 page): what you changed, why, limitations | markdown/PDF |
| 5 | 5-minute live demo + 3-minute Q&A | live |

## Rubric (100 points)
| Area | Points | Excellent (full marks) | Developing (about half) | Missing (0) |
|---|---|---|---|---|
| **Working system** | 25 | Runs end to end offline; happy path, rejection and insufficient-evidence paths all demonstrated | Runs but a path fails or is not shown | Does not run |
| **Engineering quality** | 25 | Clear structure, small testable functions, bounded loops, error isolation, meaningful tests (≥ 3) | Works but few/weak tests or unbounded behaviour | No tests |
| **Evidence integrity & security** | 20 | Evidence/analysis separation preserved; injection handled; least privilege; secrets via env | Partly preserved; gaps acknowledged | Integrity broken |
| **Evaluation & documentation** | 15 | Eval run shown; baseline change justified; design note clear and honest about limits | Eval run without analysis | No evaluation |
| **Extension, demo & defence** | 15 | Extension is useful and correct; demo within time; answers questions with evidence; names a real weakness | Extension thin or demo unclear | No extension |

## Honesty clause
Claims in your demo and note must match what you actually ran. Do not present the heuristic verifier as proof of truth, and do not claim live-LLM results unless you ran live mode.

## Overall course grade
| Component | Weight |
|---|---|
| Daily quizzes | 20 % |
| Practical assignments | 30 % |
| This capstone | 50 % |

## Marker checklist
- [ ] Ran `pytest` and `run_evals.py` myself
- [ ] Opened a generated report and checked section 1 vs 2
- [ ] Tried a hostile input (injection text in a source)
- [ ] Asked about limitations
