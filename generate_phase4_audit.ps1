
$root = Get-Location
$out = Join-Path $root "_PHASE4_PROJECT_AUDIT.txt"

"BEYOND ENTROPY PROJECT AUDIT" | Set-Content $out

"`n===== FILE STRUCTURE =====" | Add-Content $out

Get-ChildItem -Recurse -File |
Where-Object {
    $_.FullName -notmatch '\\(\.venv|__pycache__|\.git|node_modules)\\' -and
    $_.Name -notmatch '^\.env'
} |
ForEach-Object {
    $_.FullName.Replace("$root\", "")
} | Add-Content $out

"`n===== GIT STATUS =====" | Add-Content $out
git status --short --branch 2>&1 | Add-Content $out
git log -5 --oneline 2>&1 | Add-Content $out

"`n===== REQUIREMENTS =====" | Add-Content $out
if (Test-Path "requirements.txt") {
    Get-Content "requirements.txt" | Add-Content $out
}

"`n===== README =====" | Add-Content $out
if (Test-Path "README.md") {
    Get-Content "README.md" | Add-Content $out
}

"`n===== PYTHON FILES =====" | Add-Content $out
Get-ChildItem -Recurse -Filter "*.py" |
Where-Object {
    $_.FullName -notmatch '\\(\.venv|__pycache__|\.git)\\'
} |
ForEach-Object {
    "`n--- FILE: $($_.Name) ---" | Add-Content $out
    Get-Content $_.FullName | Add-Content $out
}

"`n===== CSV SCHEMAS =====" | Add-Content $out
Get-ChildItem -Recurse -Filter "*.csv" |
Where-Object {
    $_.FullName -notmatch '\\(\.venv|__pycache__|\.git)\\'
} |
ForEach-Object {
    $data = Import-Csv $_.FullName
    "`nFILE: $($_.Name)" | Add-Content $out
    "ROWS: $($data.Count)" | Add-Content $out
    if ($data.Count -gt 0) {
        "COLUMNS: $(($data[0].PSObject.Properties.Name) -join ', ')" |
        Add-Content $out
    }
}

Write-Host "AUDIT CREATED: $out" -ForegroundColor Green
