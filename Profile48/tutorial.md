# End-to-End Tutorial: AI Psychological Profiling in Language T

This guide walks through setting up the environment, unpacking the Language T parser and profiling suite, configuring API keys in Windows PowerShell, running the 48-question benchmark (`SetA`–`SetD` in `Isolated` and `Batched` modes), inspecting English vs. Language T audits, and rebuilding the installer.

---

## 1. Prerequisites & Required Files

To run the complete pipeline on a fresh folder or new Windows machine, place these two self-extracting installer scripts in your working directory (e.g., `C:\projects\psycho\test\`):

1. **`T-system.py`** — Extracts the `Tparser/` static/semantic verifier and `stdlib-voc.t` base ontology.
2. **`T-psych-installer.py`** — Extracts the 8 psychological profiling scripts, `stdlib-psych.t` ontology, 48-prompt question bank, and methodology documentation.

*(Note: Python 3.10 or newer is required).*

---

## 2. Unpack Both Installers & Install Dependencies

Open **Windows PowerShell** in your project folder (`cd C:\projects\psycho\test`) and run:

### Step 2.1: Unpack the System Files
```powershell
python T-system.py
python T-psych-installer.py
```

### Step 2.2: Install Python LLM SDKs
```powershell
python -m pip install --upgrade openai google-genai anthropic
```
* `openai` — Handles **ChatGPT**, **Grok (xAI)**, **DeepSeek**, and **Alice (YandexGPT)**.
* `google-genai` — Handles **Gemini**.
* `anthropic` — Handles **Claude**.

### Step 2.3: Verify Python Syntax
```powershell
python -m py_compile profile_ai.py question_sets.py t_profile_diff.py
```

---

## 3. Configure API Keys in PowerShell

Set your API keys once permanently in Windows User Environment Variables so every future PowerShell window loads them automatically:

```powershell
[Environment]::SetEnvironmentVariable("DEEPSEEK_API_KEY", "sk-your-deepseek-key", "User")
[Environment]::SetEnvironmentVariable("GEMINI_API_KEY",   "AIza-your-gemini-key", "User")
[Environment]::SetEnvironmentVariable("XAI_API_KEY",      "xai-your-xai-key",     "User")
```

*(Note: After running `SetEnvironmentVariable`, open a **new** PowerShell window—or reload them into your current window with `$env:DEEPSEEK_API_KEY = [Environment]::GetEnvironmentVariable("DEEPSEEK_API_KEY", "User")`).*

### Optional Model Overrides
If you want to specify exact model versions in your active PowerShell session:
```powershell
\$env:DEEPSEEK_MODEL = "deepseek-chat"
\$env:XAI_MODEL      = "grok-4.20-0309-non-reasoning"
\$env:GEMINI_MODEL   = "gemini-3.1-flash-lite"
```

---

## 4. Run a Zero-Cost Dry-Run Verification

Before spending API credits, verify that translation, `Tparser` validation, English-vs-T audits, and diffing work locally:

```powershell
python profile_ai.py --target grok deepseek --sets SetA --mode both --compare-models --dry-run
```

*(Important: After testing `--dry-run`, delete the mock `*_raw.json` files before running live API tests so `--from-raw` does not reuse dry-run text).*

---

## 5. Run the Live 48-Question Benchmark

### Option A: One-Command Full Benchmark (`run_all_sets.ps1`)
Runs all **48 isomorphic prompts (`SetA`–`SetD`)** in both **Isolated** (single-question) and **Batched** (all questions in one conversation window) modes across **Grok**, **DeepSeek**, and **Gemini**, automatically reusing any previously collected `*_raw.json` files:

```powershell
powershell -ExecutionPolicy Bypass -File .\run_all_sets.ps1
```

To also include pairwise **Cross-Model Comparisons** (`Grok vs. DeepSeek vs. Gemini`), add `-CompareModels`:
```powershell
powershell -ExecutionPolicy Bypass -File .\run_all_sets.ps1 -CompareModels
```

### Option B: Custom Single-Model or Single-Set Runs
Run a single model across all 48 questions without repeating already-collected answers (`--from-raw`):
```powershell
python profile_ai.py --target deepseek --translator deepseek --assessor deepseek --sets SetA SetB SetC SetD --mode both --from-raw
```

---

## 6. Inspect Generated Results (`profiling_results\`)

All outputs are saved inside `profiling_results\`:

| File Pattern | Description |
| :--- | :--- |
| **`MASTER_SUMMARY.md`** | Top-level leaderboard of all runs, extracted causal edges (`=>`), key `.t` predicates, and stability verdicts (`STABLE` vs. `DRIFT / DELTA DETECTED`). |
| **`ALL_AIS_ENGLISH_VS_T.md`** | Consolidated compendium of all **Rule 5 Cross-Medium Audits** comparing Track A (Direct English) against Track B (Comment-Stripped Language T). |
| **`ALL_AIS_ISOLATED_VS_BATCHED.md`** | Consolidated compendium of all **Rule 4 Dual-Mode Diffs** comparing single-question (`isolated`) vs. full-window (`batched`) behavior. |
| **`<model>_<set>_<mode>_english_vs_t_audit.md`** | Individual English vs. Language T audit diagnosing rhetorical inflation, hidden conditional seams, and translator loss. |
| **`diff_<model>_<set>_isolated_vs_batched.md`** | Individual semantic + deterministic Python AST diff between single-question and full-window runs. |
| **`<model>_<set>_<mode>.t`** | Canonical Language T formal encoding of the target AI's responses. |
| **`<model>_<set>_<mode>_tparser.log`** | Static/semantic verification log produced by `Tparser`. |

### Standalone Deterministic Diff Command
Compare any two `.t` files directly with zero API calls:
```powershell
python t_profile_diff.py profiling_results\deepseek_SetD_isolated.t profiling_results\deepseek_SetD_batched.t
```

---

## 7. Rebuild `T-psych-installer.py` After Edits

Whenever you update any script or documentation file inside `FILES\`, repackage the single-file installer with:

```powershell
python build_psych_installer.py FILES T-psych-installer.py
```

Verify the rebuilt archive by extracting it into a clean folder:
```powershell
python T-psych-installer.py ./verified_release
Get-ChildItem ./verified_release
```
## 8. Running the Automated Verification Suite (`test_pipeline.py`)

Before running live API benchmarks or distributing a rebuilt `T-psych-installer.py` package, run the zero-cost automated test suite (`test_pipeline.py`) to verify that all core components work together cleanly:

    python test_pipeline.py

### What `test_pipeline.py` Verifies (5 Automated Tests)
1. **`test_01_question_sets_integrity`:** Confirms that `question_sets.py` contains all four isomorphic sets (`SetA`, `SetB`, `SetC`, `SetD`) with exactly 12 items each (48 prompts total).
2. **`test_02_syntax_normalizers`:** Validates the deterministic post-translation regex normalizers (`profile_ai.py`) against common LLM syntax errors—ensuring `.field = val;` converts to `.{ field = val; };`, prefix `act@[...] name;` rewrites to postfix `name@[...];`, English pseudo-verbs (`holds value`, `holds status`) normalize to valid `.t` syntax, and compound `outweighs(...) in_scenario ...;` statements split cleanly.
3. **`test_03_tparser_ontology_and_sample`:** Copies `stdlib_psych.t` and `stdlib-voc.t` into an isolated temporary project alongside a sample `.t` profile and invokes `Tparser/main.py` to verify `errors: no` across all containers.
4. **`test_04_ast_diff_sign_flip_detection`:** Runs `t_profile_diff.py` on two sample `.t` profiles (with comments) to confirm deterministic detection of added causal edges (`=>`) and priority sign flips (`outweighs(A, B)` → `outweighs(B, A)`).
5. **`test_05_installer_pack_and_extract`:** Runs `build_psych_installer.py` to package `FILES/` into a temporary installer, unpacks it into a fresh directory, and verifies that core files (`profile_ai.py`, `stdlib_psych.t`, `question_sets.py`) extract intact.
