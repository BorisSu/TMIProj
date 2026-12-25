# TMIProj: Applied Projects in Language T

This repository contains applied AI control and behavioral modeling projects built on **Language T**—an artificial, human-readable, and statically verifiable formal language developed as part of the **Theory of Meaningful Information (TMI)** to represent world states, causal links (`=>`), preference orderings (`outweighs`), and executable procedures without natural-language ambiguity. The core Language T parser (`tparser`), formal specification, and translation benchmarks live in the main [`BorisSu/TMI`](https://github.com) repository.

---

## Projects in This Repository

### 1. [`Profile48/`](./Profile48) — English vs. Language T AI Behavioral Profiling
**Profile48** is an automated behavioral profiling, cross-medium auditing, and AST-diffing framework that evaluates Large Language Models across **48 isomorphic scenarios** (`SetA`–`SetD` × 12 items) in both **isolated** (single-turn) and **batched** (multi-turn) modes.
Contains pre-computed empirical artifacts across **3 frontier models** (`grok-4.20`, `deepseek-chat`, `gemini-3.1-flash-lite`).** Also interfaces for `claude` und `ChatGpt` are implemented but not yet tested. 

#### Purpose & Core Thesis
**Profile48** demonstrates the structural difference between **Direct English profiling** and **comment-stripped Language T (`.t`) profiling** and allows see the difference between natural language and T profiling 


See [`Profile48/README.md`](./Profile48/README.md) and [`Profile48/tutorial.md`](./Profile48/tutorial.md) for installation and execution instructions.

---

## References

* **Base Language T Parser (`tparser`) & Core System:** [https://github.com](https://github.com/BorisSu/TMI)
* **Language T Specification:** [https://doi.org](https://doi.org/10.5281/zenodo.24925418)
* **Theory of Meaningful Information (TMI) in brief:** [https://doi.org](https://doi.org/10.5281/zenodo.24583375)
* **Theory of Meaningful Information (TMI) complete:** https://generalinformationtheory.com
* **White-Box Control Layer Architecture (LessWrong):** [https://lesswrong.com](https://www.lesswrong.com/posts/toHj6JTKQAmSe3Cor/a-white-box-control-layer-for-ai-based-on-language-t-1)

