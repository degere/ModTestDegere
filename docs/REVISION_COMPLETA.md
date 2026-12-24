# Revisión completa para el release Roguelike

> **Nota (24-dic-2026):** documento histórico del release Anomaly 1.5.3. Los
> nombres de carpetas y tools han cambiado (`extern/xray-monolith`,
> `build_monolith.cmd`, `apply_monolith_patch.py`); ver `PLAN_ACTUALIZADO.md`.

Los documentos `FASE*` son historial de diseño. El estado actual del release es
el descrito en este archivo.

## Verificado

- Los 28 scripts del mod pasan `luaparser`.
- Los mocks de loadout entregan FN57, SPAS12 y AK74, más la PM común.
- Los mocks de enemigos evitan acceso a inventario en mutantes y evitan el loot del actor.
- Los logs de Anomaly muestran nuevas runs, entrega de kits y borrado de saves al morir.
- Las herencias LTX revisadas existen en la base de Anomaly 1.5.3; `defines.ltx`
  se incluye antes que `creatures/actor.ltx` en `system.ltx`.
- El instalador pasó una prueba temporal de backup, instalación y restauración.
- `tools/anomaly_roguelike_engine.patch` se aplica limpio sobre el commit upstream.
- El engine parcheado compila con `BUILD_EXIT=0` y sin warnings `LNK4006`.
- El EXE nuevo arranca hasta el main loop y muestra la ventana de Anomaly sin
  crash inmediato.
- `releases/Anomaly-Roguelike-1.5.3.zip` tiene 511 entradas y pasa `testzip`;
  `standalone/Roguelike-Mod.zip` tiene 510 y también pasa `testzip`.

## Correcciones aplicadas

- `roguelike_loot.script`: el actor ya no genera drops sobre su propio cadáver.
- `roguelike_difficulty.script`: solo stalkers hostiles pasan por APIs de inventario.
- `gameplay_disguise.script`: se reconoce la comunidad `actor_roguelike` para que
  el sistema vanilla de disfraces no reporte una facción inexistente.
- `UIMotionIcon.cpp`: se eliminó `#include "../actor.cpp"`, que duplicaba
  implementaciones al compilar `xrGame`.
- `install.ps1` / `uninstall.ps1`: backups y restauración de archivos originales,
  incluida la opción de instalar `bin/AnomalyDX11.exe`.
- `apply_anomaly_engine_patch.py`: aplica o reconoce el patch completo del engine.
- `build_release_package.py`: genera el paquete EXE + overlay con checksum.

## Limitaciones conocidas

- El flujo publicable es el Game Over vanilla con **Nueva partida**. El diálogo
  Experimental de misma semilla/nueva semilla está inactivo y no debe considerarse
  funcional.
- Chips nativos, perks de armas y buffs de enemigos requieren el engine parcheado;
  Anomaly stock no proporciona esas bindings.
- La validación en juego del EXE nuevo se limitó al arranque hasta el main loop.
  No se completó una run nueva, muerte y borrado de saves con este build; la
  automatización de entrada no funcionó sobre la ventana del juego.
- Existen dumps históricos de builds anteriores; no hay un soak test largo nuevo.
- El repo de GitHub es privado. El release `v0.1.0-roguelike` quedó publicado
  como privado y prerelease, con el ZIP y su `.sha256`.

## Artefacto generado

`releases/Anomaly-Roguelike-1.5.3.zip` contiene `bin/AnomalyDX11.exe`, `gamedata/`,
instalador, README y `License.txt`. Requiere la instalación base de Anomaly 1.5.3
para assets, meshes, levels y DLLs. No incluye assets propietarios; el engine se
distribuye bajo su licencia de uso no comercial.

- EXE SHA256: `679992ee55bda2ff10a9f9eb9aa58875c8295d70a3745bba6f1ad68fdc8cafb5`.
- ZIP SHA256: `a5cff57f686a0fa75e170a62605cb92ed31c7320cb239f85b24f35474e64dc5e`.
