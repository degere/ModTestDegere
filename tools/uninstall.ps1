#Requires -Version 5.1
<#
.SYNOPSIS
    Desinstala el mod Roguelike de una instalación de Anomaly.
.EXAMPLE
    .\uninstall.ps1 -GamePath "C:\Games\Anomaly"
#>
param(
    [Parameter(Mandatory = $true)]
    [string]$GamePath
)

$ErrorActionPreference = "Stop"
$dest = Join-Path $GamePath "gamedata"
$marker = Join-Path $dest ".roguelike_installed"

if (-not (Test-Path $marker)) {
    Write-Warning "No se encontró registro de instalación ($marker). Nada que desinstalar."
    exit 0
}

$files = Get-Content $marker | Where-Object { $_ -ne "" }
foreach ($rel in $files) {
    $target = Join-Path $dest $rel
    if (Test-Path $target) {
        Remove-Item -Path $target -Force
        Write-Verbose "eliminado: $rel"
    }
}

# Limpiar directorios vacíos que dejamos
$files | ForEach-Object {
    $dir = Split-Path -Parent (Join-Path $dest $_)
    while ($dir -and $dir.StartsWith($dest) -and (Test-Path $dir) -and
           -not (Get-ChildItem $dir -Force -ErrorAction SilentlyContinue)) {
        Remove-Item $dir -Force -ErrorAction SilentlyContinue
        $dir = Split-Path -Parent $dir
    }
}

Remove-Item $marker -Force
Write-Host "OK: mod Roguelike desinstalado." -ForegroundColor Green
