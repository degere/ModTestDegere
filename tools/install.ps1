#Requires -Version 5.1
<#
.SYNOPSIS
    Instala el mod Roguelike y, si existe, el engine parcheado de Anomaly.
.EXAMPLE
    .\tools\install.ps1 -GamePath "C:\Games\Anomaly"
#>
param(
    [Parameter(Mandatory = $true)]
    [string]$GamePath
)

$ErrorActionPreference = "Stop"
$repo = Split-Path -Parent $PSScriptRoot
$src = Join-Path $repo "gamedata"
$dest = Join-Path $GamePath "gamedata"
$backupRoot = Join-Path $GamePath ".roguelike_backup"
$manifestPath = Join-Path $dest ".roguelike_installed"

if (-not (Test-Path $GamePath)) {
    Write-Error "La ruta del juego no existe: $GamePath"
    exit 1
}
if (-not (Test-Path $src)) {
    Write-Error "No existe el gamedata del mod: $src"
    exit 1
}

New-Item -ItemType Directory -Path $dest, $backupRoot -Force | Out-Null
$manifest = @()

function Install-File {
    param(
        [Parameter(Mandatory = $true)][string]$Source,
        [Parameter(Mandatory = $true)][string]$Relative
    )

    $target = Join-Path $GamePath $Relative
    $targetDir = Split-Path -Parent $target
    if (-not (Test-Path $targetDir)) {
        New-Item -ItemType Directory -Path $targetDir -Force | Out-Null
    }

    $backup = Join-Path $backupRoot $Relative
    $action = "new"
    if (Test-Path $target) {
        $action = "backup"
        if (-not (Test-Path $backup)) {
            $backupDir = Split-Path -Parent $backup
            if (-not (Test-Path $backupDir)) {
                New-Item -ItemType Directory -Path $backupDir -Force | Out-Null
            }
            # No sobrescribir un backup anterior: debe ser el original vanilla.
            Copy-Item -Path $target -Destination $backup -Force
        }
    }

    Copy-Item -Path $Source -Destination $target -Force
    $script:manifest += "$Relative`t$action"
    Write-Verbose "instalado: $Relative ($action)"
}

Get-ChildItem -Path $src -Recurse -File | ForEach-Object {
    $rel = $_.FullName.Substring($src.Length).TrimStart('\')
    Install-File -Source $_.FullName -Relative (Join-Path "gamedata" $rel)
}

# El paquete EXE + overlay trae bin/ con el EXE y las DLLs de runtime
# (sl.*.dll, nvngx_dlss.dll), necesarias también en una Anomaly vacia.
$binSourceDir = Join-Path $repo "bin"
if (Test-Path $binSourceDir) {
    Get-ChildItem -Path $binSourceDir -File | ForEach-Object {
        Install-File -Source $_.FullName -Relative (Join-Path "bin" $_.Name)
    }
}

$manifest | Out-File -FilePath $manifestPath -Encoding utf8
Write-Host "OK: $($manifest.Count) archivos instalados en $GamePath" -ForegroundColor Green
Write-Host "Backups de archivos originales en: $backupRoot"
Write-Host "Para revertir: .\tools\uninstall.ps1 -GamePath `"$GamePath`""
