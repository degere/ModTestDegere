#Requires -Version 5.1
<#
.SYNOPSIS
    Instala el mod Roguelike en una instalación de Anomaly 1.5.x.
.EXAMPLE
    .\install.ps1 -GamePath "C:\Games\Anomaly"
#>
param(
    [Parameter(Mandatory = $true)]
    [string]$GamePath
)

$ErrorActionPreference = "Stop"
$repo = Split-Path -Parent $PSScriptRoot

if (-not (Test-Path $GamePath)) {
    Write-Error "La ruta del juego no existe: $GamePath"
}
$exe = Get-ChildItem -Path $GamePath -Filter "Anomaly*.exe" -ErrorAction SilentlyContinue
if (-not $exe) {
    Write-Warning "No se encontró Anomaly.exe/AnomalyLauncher.exe en '$GamePath'. Continuando de todos modos."
}

$dest = Join-Path $GamePath "gamedata"
$src  = Join-Path $repo "gamedata"

# Registro de ficheros instalados para poder desinstalar limpio
$manifest = @()
Get-ChildItem -Path $src -Recurse -File | ForEach-Object {
    $rel = $_.FullName.Substring($src.Length).TrimStart('\')
    $target = Join-Path $dest $rel
    $targetDir = Split-Path -Parent $target
    if (-not (Test-Path $targetDir)) { New-Item -ItemType Directory -Path $targetDir -Force | Out-Null }
    Copy-Item -Path $_.FullName -Destination $target -Force
    $manifest += $rel
    Write-Verbose "instalado: $rel"
}

Set-Content -Path (Join-Path $dest ".roguelike_installed") -Value ($manifest -join "`n")
Write-Host "OK: $($manifest.Count) ficheros instalados en $dest" -ForegroundColor Green
Write-Host "Recuerda: activa debug=true en gamedata/configs/mods/roguelike_mod.ltx para ver logs."
