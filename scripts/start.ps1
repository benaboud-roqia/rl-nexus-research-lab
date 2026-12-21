$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
Start-Process -FilePath "$root\.venv\Scripts\python.exe" -ArgumentList "backend\run.py" -WorkingDirectory $root
Set-Location "$root\frontend"
npm run dev
