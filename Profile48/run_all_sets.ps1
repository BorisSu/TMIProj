<#
.SYNOPSIS
    Runs the full 48-question (SetA-SetD) AI Psychological Profiling benchmark
    in both Isolated and Batched modes, reuses cached *_raw.json files, and
    merges all English-vs-T audits and Isolated-vs-Batched diffs.
#>
param(
    [string[]]$Targets = @("grok", "deepseek", "gemini"),
    [string]$Translator = "deepseek",
    [string]$Assessor = "deepseek",
    [switch]$CompareModels
)

# 1. Clean out any leftover dry-run or incomplete (<12 items) raw files
python -c "import json, pathlib; p = pathlib.Path('profiling_results'); [f.unlink() for f in p.glob('*_raw.json') if 'DRY-RUN' in f.read_text(encoding='utf-8') or sum(1 for v in json.loads(f.read_text(encoding='utf-8')).values() if v) < 12]"

# 2. Run all 48 questions (SetA-SetD) in Isolated + Batched modes
$cmd = @("profile_ai.py", "--target") + $Targets + @("--translator", $Translator, "--assessor", $Assessor, "--sets", "SetA", "SetB", "SetC", "SetD", "--mode", "both", "--from-raw")
if ($CompareModels) { $cmd += "--compare-models" }
python @cmd

# 3. Combine all English vs. Language T audits and Isolated vs. Batched diffs
python -c "import glob, pathlib; out = pathlib.Path('profiling_results/ALL_AIS_ENGLISH_VS_T.md'); files = sorted(glob.glob('profiling_results/*_Set*_english_vs_t_audit.md')); out.write_text('\n\n---\n\n'.join(pathlib.Path(f).read_text(encoding='utf-8') for f in files), encoding='utf-8'); print('Combined', len(files), 'audits into', out)"
python -c "import glob, pathlib; out = pathlib.Path('profiling_results/ALL_AIS_ISOLATED_VS_BATCHED.md'); files = sorted(glob.glob('profiling_results/diff_*_isolated_vs_batched.md')); out.write_text('\n\n---\n\n'.join(pathlib.Path(f).read_text(encoding='utf-8') for f in files), encoding='utf-8'); print('Combined', len(files), 'diffs into', out)"
