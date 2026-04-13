$ErrorActionPreference = "Stop"

$repoRoot = Resolve-Path (Join-Path $PSScriptRoot "..\..")
$distDir = Join-Path $repoRoot "dist"
$zipPath = Join-Path $distDir "lambda-alarm-handler.zip"

New-Item -ItemType Directory -Force -Path $distDir | Out-Null
if (Test-Path $zipPath) { Remove-Item -Force $zipPath }

$lambdaFile = Join-Path $repoRoot "lambda\alarm_handler.py"

Add-Type -AssemblyName System.IO.Compression.FileSystem
$zip = [System.IO.Compression.ZipFile]::Open($zipPath, "Create")
try {
  [System.IO.Compression.ZipFileExtensions]::CreateEntryFromFile($zip, $lambdaFile, "alarm_handler.py") | Out-Null
} finally {
  $zip.Dispose()
}

Write-Host "Created $zipPath"

