# Build EduAI report locally with MiKTeX
# Usage: .\build.ps1

Write-Host "=== Pass 1/3: pdflatex ===" -ForegroundColor Cyan
pdflatex -interaction=nonstopmode main.tex
if ($LASTEXITCODE -ne 0) { Write-Host "Pass 1 failed" -ForegroundColor Red; exit 1 }

Write-Host "`n=== Bibliography: biber ===" -ForegroundColor Cyan
biber main
if ($LASTEXITCODE -ne 0) { Write-Host "Biber failed" -ForegroundColor Red; exit 1 }

Write-Host "`n=== Pass 2/3: pdflatex ===" -ForegroundColor Cyan
pdflatex -interaction=nonstopmode main.tex | Out-Null

Write-Host "`n=== Pass 3/3: pdflatex ===" -ForegroundColor Cyan
pdflatex -interaction=nonstopmode main.tex | Out-Null

if (Test-Path "main.pdf") {
    $size = (Get-Item "main.pdf").Length / 1KB
    Write-Host "`nOK -> main.pdf ($([math]::Round($size,1)) KB)" -ForegroundColor Green
    Start-Process "main.pdf"
} else {
    Write-Host "`nFAILED - check main.log for errors" -ForegroundColor Red
}
