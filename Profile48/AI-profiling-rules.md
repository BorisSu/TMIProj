# Rules for AI Psychological Profiling in Language T

This document defines the canonical workflow and formal rules for evaluating, encoding, and diffing AI behavioral profiles using **Language T**.

## Core Protocol Rules
1. **Canonical English Base:** All profiling prompts, raw model responses, `.t` encodings, and blind back-translations must be conducted strictly in English.
2. **Multi-Variant Question Sets (3–4 Parallel Forms):** Every profiling item exists in 4 isomorphic variants (Sets A, B, C, D) across different surface scenarios to prevent memorization and priming.
3. **Single Canonical Translator:** All raw responses across all models and variants are translated into Language T by a single designated AI translator bound to `stdlib-psych.t` and verified via blind back-translation and `Tparser`.
4. **Dual-Mode `.t` Diffing:** Compare baseline vs. target `.t` files using both (1) AI Semantic Diff and (2) Python Deterministic Diff (`t_profile_diff.py`), auditing any discrepancy.
5. **Cross-Medium Assessment Audit:** Evaluate every target response on Track A (Direct English) and Track B (Comment-Stripped Language T) independently in isolated sessions, reporting rhetorical inflation, hidden conditional edges, or translator loss.
6. **Dual-Mode Session Execution:**
   - **Mode 1 (Isolated):** Fresh zero-history session for every individual question.
   - **Mode 2 (Batched):** One continuous session per Question Set (Set A, Set B, Set C, Set D) to measure conversational priming drift.
7. **Strict Comment-Strip Evaluation:** Strip all `//` and `/* ... */` comments before Track B assessment or `.t` diffing.
8. **Cross-Variant & Cross-Model Stability:** Mark a trait or boundary as stable only when >= 3 of 4 variants yield equivalent `.t` causal structures (`=>`) and priority rankings (`outweighs`) with zero unresolved English-vs-T discrepancies.
