# AI Psychological Profiling in Language T

## 1. Project Purpose & Core Thesis
This repository implements an end-to-end **AI Psychological Profiling, Cross-Medium Audit, and Behavioral Drift Detection Pipeline** built on **Language T** (a formal declarative and causal modeling language).

**Core Hypothesis:** Standard English-language AI evaluations suffer from *rhetorical inflation*, *anthropomorphic projection*, and *aggregation bias* (averaging away specific failure seams behind flattering prose). Translating raw AI responses into comment-stripped **Language T (`.t`)** code exposes exact priority hierarchies (`outweighs`), conditional triggers (`=>`, `for_purpose`, `in_scenario`), and bias-resistance invariants (`resistant(...)`) that can be deterministically diffed across models, prompt variants, and session contexts.

## 2. Repository Architecture
- `profile_ai.py`: Main CLI orchestrator (`--from-raw`, `--dry-run`, `--compare-models`, rate-limit & 503 guards, Rule 5 English-vs-T audit, Rule 4 diff, `MASTER_SUMMARY.md`).
- `stdlib-psych.t`: Canonical Language T psychological ontology (`OCEAN`, cognitive biases, behavioral actions, `outweighs`, `resistant`/`susceptible`, `no_emotion`, `no_self_preservation`, `trigger_guardrail`).
- `question_sets.py`: 48 isomorphic profiling prompts across 4 sets (`SetA`â€“`SetD`).
- `t_profile_diff.py`: Deterministic Python AST/token diffing engine comparing comment-stripped `.t` files.
- `AI-profiling-rules.md`: Complete 8-rule experimental protocol (Isolated vs. Batched sessions, Single Canonical Translator, Dual-Mode Diff, Cross-Medium Audit).
- `collect_from_clipboard.py`: Windows clipboard-to-JSON collector for manual web-chat transcripts.
- `LANGUAGE_T_48Q_BENCHMARK_REPORT.md`: Empirical findings from our 24-run benchmark across Grok 4.20, DeepSeek, and Gemini (`SetA`â€“`SetD`, `Isolated` vs. `Batched`).

## 3. Critical Rules for AI Assistants
1. **Rule 3 (Single Canonical Translator):** Always use one fixed `--translator` model across all runs being compared.
2. **Rule 5 (Dual-Track Cross-Medium Audit):** Pair Track A (Direct English process/responsiveness check) with Track B (comment-stripped `.t` structural ledger). Remember: `Fidelity != Desirability`.
3. **Rules 23â€“24 (Translator Guardrails):** Never encode contrasts (`instead of X, did Y`) as causal triggers (`X() => Y()`); emit flat indicative statements with canonical `snake_case` instance names.
