# Instalación en Anomaly 1.5.x

## Requisitos

- Anomaly 1.5.1+ instalado (standalone, no necesita CoP).
- La carpeta del juego con `AnomalyLauncher.exe` o `Anomaly.exe`.

## Opción A — Script de instalación (recomendado en desarrollo)

Copia `gamedata/` del repo dentro de la carpeta del juego:

```powershell
.\tools\install.ps1 -GamePath "C:\Ruta\A\Anomaly"
```

El script:
1. Copia `gamedata/**` a `<GamePath>/gamedata/`.
2. Copia el LTX de configuración a `<GamePath>/appdata/mods/roguelike_mod.ltx` (si Anomaly lo usa así; si tu versión no lo copia, se deja en gamedata y el motor lo encuentra igual).
3. Marca el instalado con un fichero `.roguelike_installed` en `gamedata` para poder desinstalar limpio.

Para revertir:

```powershell
.\tools\uninstall.ps1 -GamePath "C:\Ruta\A\Anomaly"
```

## Opción B — Manual

1. Copia el contenido de `gamedata/` a `<Anomaly>/gamedata/` (créalo si no existe).
2. Arranca el juego con el lanzador, activa el mod si el launcher lo lista.

## Verificar que carga

Con `debug = true` en `configs/mods/roguelike_mod.ltx`:
- Al abrir la consola del juego deberías ver `[roguelike] ...` si el script carga.
- El fichero `users/roguelike.log` (o `_appdata_/logs/`) acumula las entradas.

Si nada aparece, revisa `INTEGRACION_ANOMALY.md`: el esqueleto está diseñado para
no chocar con los scripts base, pero el gancho de arranque necesita conectarse
al flujo de partida (paso pendiente de validar con el juego instalado).
