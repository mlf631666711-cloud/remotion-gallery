$ErrorActionPreference = "Stop"
Set-Location -LiteralPath $PSScriptRoot
foreach ($dir in @('work','proof')) {
    if (-not (Test-Path -LiteralPath $dir)) { New-Item -ItemType Directory -Path $dir | Out-Null }
}
function Invoke-PrismBuildStage {
    & python @args
    if ($LASTEXITCODE -ne 0) { throw "PRISM-01 build stopped at $args" }
}
Invoke-PrismBuildStage src/model.py
Invoke-PrismBuildStage src/mark.py
Invoke-PrismBuildStage src/score.py
Invoke-PrismBuildStage src/render.py -w 3840 -s 6 --out work/picture.mp4
Invoke-PrismBuildStage src/finish.py
Invoke-PrismBuildStage src/verify.py
