# set_api_keys.ps1 — Configures and verifies API keys in the Windows User Registry
$keys = @("DEEPSEEK_API_KEY", "XAI_API_KEY", "GEMINI_API_KEY", "OPENAI_API_KEY", "ANTHROPIC_API_KEY")

Write-Host "=== Language T Profiling Suite: API Key Setup ===" -ForegroundColor Cyan

foreach ($k in $keys) {
    # Check Process first, then User Registry, then Machine Registry
    $val = [Environment]::GetEnvironmentVariable($k, "Process")
    if (-not $val) { $val = [Environment]::GetEnvironmentVariable($k, "User") }
    if (-not $val) { $val = [Environment]::GetEnvironmentVariable($k, "Machine") }

    if ($val) {
        Set-Item -Path "Env:$k" -Value $val
        $masked = $val.Substring(0, [Math]::Min(6, $val.Length)) + "..."
        Write-Host "  [OK] $k is set ($masked)" -ForegroundColor Green
    } else {
        Write-Host "  [MISSING] $k is not set in Registry." -ForegroundColor Yellow
        $inputKey = Read-Host "  Enter $k (or press Enter to skip)"
        if ($inputKey -and $inputKey.Trim() -ne "") {
            $cleanKey = $inputKey.Trim()
            [Environment]::SetEnvironmentVariable($k, $cleanKey, "User")
            Set-Item -Path "Env:$k" -Value $cleanKey
            Write-Host "  [SAVED] $k saved permanently to Windows User Registry." -ForegroundColor Green
        } else {
            Write-Host "  [SKIPPED] $k left unset." -ForegroundColor DarkGray
        }
    }
}

Write-Host "`nDone. All configured keys are active in this PowerShell session and saved for future windows." -ForegroundColor Cyan
