#Requires -Version 5.1
<#
.SYNOPSIS
    Restaura los archivos originales respaldados por install.ps1.
.EXAMPLE
    .\tools\uninstall.ps1 -GamePath "C:\Games\Anomaly"
#>
param(
    [Parameter(Mandatory = $true)]
    [string]$GamePath
)

$ErrorActionPreference = "Stop"
$dest = Join-Path $GamePath "gamedata"
$marker = Join-Path $dest ".roguelike_installed"
$backupRoot = Join-Path $GamePath ".roguelike_backup"

if (-not (Test-Path $marker)) {
    Write-Warning "No se encontró el registro de instalación ($marker). Nada que desinstalar."
    exit 0
}

$restored = 0
$removed = 0
$skipped = 0
$lines = Get-Content $marker | Where-Object { $_ -ne "" }

foreach ($line in $lines) {
    $rel = $line
    $action = "legacy"
    if ($line -match '\t') {
        $parts = $line -split '\t', 2
        $rel = $parts[0]
        $action = $parts[1]
    }

    $target = Join-Path $GamePath $rel
    $backup = Join-Path $backupRoot $rel

    if ($action -eq "new") {
        # Este archivo no existía antes de instalar el mod.
        if (Test-Path $target) {
            Remove-Item -Path $target -Force
            $removed++
        }
        continue
    }

    if (Test-Path $backup) {
        # Restaura el original tanto para instalaciones nuevas como legacy
        # que tengan un backup disponible.
        $targetDir = Split-Path -Parent $target
        if (-not (Test-Path $targetDir)) {
            New-Item -ItemType Directory -Path $targetDir -Force | Out-Null
        }
        Copy-Item -Path $backup -Destination $target -Force
        $restored++
    } else {
        # No borrar archivos base sin backup: podría dejar Anomaly roto.
        Write-Warning "Sin backup para $rel; se conserva el archivo actual."
        $skipped++
    }
}

if ($skipped -gt 0) {
    Write-Warning "Quedaron $skipped archivos sin backup. El registro se conserva para una recuperación posterior."
    exit 1
}

Remove-Item -Path $marker -Force
if (Test-Path $backupRoot) {
    $remaining = @(Get-ChildItem -Path $backupRoot -Recurse -File -Force -ErrorAction SilentlyContinue)
    if ($remaining.Count -eq 0) {
        Remove-Item -Path $backupRoot -Recurse -Force
    }
}

Write-Host "OK: $restored archivos restaurados, $removed archivos nuevos eliminados." -ForegroundColor Green
