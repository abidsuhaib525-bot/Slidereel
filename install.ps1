# SlideReel installer for Windows (Claude Code, personal skills folder).
#   irm https://raw.githubusercontent.com/abidsuhaib525-bot/Slidereel/main/install.ps1 | iex
# Project install:  $env:SLIDEREEL_PROJECT=1; irm .../install.ps1 | iex
# Env: SLIDEREEL_REF=v1.0.0  SLIDEREEL_NO_PIP=1
$ErrorActionPreference = "Stop"
$Repo = if ($env:SLIDEREEL_REPO) { $env:SLIDEREEL_REPO } else { "abidsuhaib525-bot/Slidereel" }
$Ref  = if ($env:SLIDEREEL_REF)  { $env:SLIDEREEL_REF }  else { "main" }
$Dest = if ($env:SLIDEREEL_PROJECT) { Join-Path (Get-Location) ".claude\skills" } else { Join-Path $HOME ".claude\skills" }

Write-Host "SlideReel: downloading $Repo@$Ref"
$tmp = Join-Path ([IO.Path]::GetTempPath()) ("slidereel-" + [guid]::NewGuid())
New-Item -ItemType Directory -Path $tmp | Out-Null
try {
  $zip = Join-Path $tmp "src.zip"
  Invoke-WebRequest -UseBasicParsing "https://codeload.github.com/$Repo/zip/$Ref" -OutFile $zip
  Expand-Archive $zip -DestinationPath $tmp
  $src = Get-ChildItem $tmp -Directory -Recurse -Depth 2 | Where-Object { $_.FullName -match '[\\/]skills[\\/]slidereel$' } | Select-Object -First 1
  if (-not $src) { throw "skills/slidereel not found in the download" }
  New-Item -ItemType Directory -Force -Path $Dest | Out-Null
  $target = Join-Path $Dest "slidereel"
  if (Test-Path $target) { Remove-Item $target -Recurse -Force }
  Copy-Item $src.FullName $target -Recurse
  Write-Host "SlideReel: installed to $target"
  if (-not $env:SLIDEREEL_NO_PIP) {
    $py = if (Get-Command py -ErrorAction SilentlyContinue) { "py" } elseif (Get-Command python -ErrorAction SilentlyContinue) { "python" } else { $null }
    if ($py) {
      Write-Host "SlideReel: installing Python packages"
      & $py -m pip install --user -q -r (Join-Path $target "requirements.txt")
    } else { Write-Host "SlideReel: Python not found - install Python 3.10+ and run: pip install -r $target\requirements.txt" }
  }
  Write-Host "SlideReel: done. Restart Claude Code and ask for a cinematic morph presentation."
} finally { Remove-Item $tmp -Recurse -Force -ErrorAction SilentlyContinue }
