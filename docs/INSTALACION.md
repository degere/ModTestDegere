# Instalación en Anomaly 1.5.3

## Requisitos

- Una instalación base de **Anomaly 1.5.3** con sus assets, meshes, levels y DLLs.
- Windows PowerShell 5.1 o posterior para usar los scripts.
- Para los chips, perks de armas y buffs de enemigos: el **engine parcheado** del
  paquete EXE + overlay. Anomaly stock no tiene esas bindings Lua.

No se distribuyen los assets propietarios de Anomaly en el repo.

## Paquete EXE + overlay (recomendado para este mod)

El paquete `Anomaly-Roguelike-1.5.3.zip` contiene:

- `bin/AnomalyDX11.exe`: engine compilado con el parche Roguelike.
- `gamedata/`: scripts, configs, textos y recursos del mod.
- `tools/install.ps1` y `tools/uninstall.ps1`.
- `License.txt` del engine y un README con las limitaciones conocidas.

Extrae el paquete en la carpeta raíz de tu Anomaly 1.5.3 o usa el instalador:

```powershell
.\tools\install.ps1 -GamePath "C:\Ruta\A\Anomaly"
```

El instalador:

1. Copia `gamedata/**` y, si el paquete lo incluye, `bin/AnomalyDX11.exe`.
2. Guarda cada archivo original en `<GamePath>\.roguelike_backup\`.
3. Escribe `.roguelike_installed` con el estado `backup` o `new` de cada archivo.

Para revertir una instalación realizada con esta versión:

```powershell
.\tools\uninstall.ps1 -GamePath "C:\Ruta\A\Anomaly"
```

El desinstalador restaura los backups y elimina los archivos que eran nuevos.
Si abres una instalación antigua sin backups, el script conservará los archivos
y te avisará para no borrar la base de Anomaly.

## Paquete solo gamedata

`standalone/Roguelike-Mod.zip` contiene únicamente el overlay de `gamedata`.
Sirve para probar scripts y configs, pero **no incluye el engine parcheado**;
los chips nativos y algunos buffs no funcionarán con Anomaly stock.

## Ejecución y verificación

1. Cierra Anomaly antes de instalar.
2. Instala el paquete y abre el juego con `bin/AnomalyDX11.exe` o con el launcher
   configurado para DX11.
3. El release viene con `debug = false`. Si necesitás logs, activá
   `debug = true` temporalmente en `gamedata/configs/mods/roguelike_mod.ltx`
   y revisá `appdata/logs/xray_<usuario>.log` para `[roguelike]`.
4. Crea una run Roguelike nueva y comprueba el kit de clase.

El flujo de muerte publicable es el **Game Over vanilla**: el botón **Nueva
partida** crea una run nueva y los saves de la run anterior se eliminan. El
diálogo Experimental de Roguelike con selección de semilla está inactivo; no
debe dárselo por funcional.

## Créditos a la comunidad

Este mod se apoya en trabajo de terceros. Gracias a sus autores:

- **Modded Exes / xray-monolith** — motor open source de `themrdemonized` sobre el que corre el mod (rama `roguelike-main`).
  https://github.com/themrdemonized/xray-monolith
- **S.T.A.L.K.E.R. Anomaly 1.5.3** — plataforma de juego.
  https://www.moddb.com/mods/stalker-anomaly
- **Haruka Skill System v1.5.0** ("Anomaly Skill System") — texturas de barras de progreso, fondo de skills e íconos
  (`ui_haruka_skills.dds`, `ui_haruka_skills_bar.dds`, `ui_icons_skills.dds`).
  https://www.moddb.com/mods/stalker-anomaly/addons/anomaly-skill-system
- **Skills Expansion 2.1** — íconos de skills/traits y texturas de interfaz
  (`ui_icons_ut_skills.dds`, `ui_icons_ut_traits.dds`, `ui_buttons_ut_traits.dds`, `ui_traits_interface.dds`).
  https://www.moddb.com/mods/stalker-anomaly/addons/skills-expansion-for-anomaly-skill-system
- **Skill System UI in PDA v1.1 (Eslider)** — referencia de diseño del menú de perks del PDA
  (filas con ícono + nombre + barra + %, panel de detalle con botón grande).
  https://www.moddb.com/mods/stalker-anomaly/addons/skill-system-ui-in-pda

Las texturas de los mods de skills se incluyen en `gamedata/textures/ui/` y sus definiciones
en `gamedata/configs/ui/textures_descr/` para que la UI del juego las resuelva.

## Licencia

El engine incluido conserva `extern/xray-monolith/License.txt`: código propietario
GSC, uso no comercial y obligación de conservar el aviso. Los assets de Anomaly
no están incluidos en este paquete.
