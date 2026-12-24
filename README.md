# Mod Roguelike — S.T.A.L.K.E.R. (Anomaly 1.5.x / xray-16)

Mod roguelike para S.T.A.L.K.E.R. basado en el motor open source
[OpenXRay/xray-16](https://github.com/OpenXRay/xray-16), con [Anomaly 1.5.x](https://www.moddb.com/mods/stalker-anomaly) como plataforma objetivo.

El repo combina **dos capas**:

```text
ModTestDegere/
├── gamedata/            ← el mod: scripts Lua + configs (lo que se distribuye)
│   ├── configs/
│   │   ├── mods/roguelike_mod.ltx
│   │   ├── items/settings/new_game_loadouts.ltx
│   │   └── ui/ui_mm_main_16.xml
│   └── scripts/
│       ├── roguelike_core.script       núcleo: semilla, estado, RNG y config
│       ├── roguelike_run.script        ciclo de vida, muerte y reinicio de run
│       ├── roguelike_meta.script       clases, kits iniciales y metagame
│       ├── roguelike_loot.script       drops de enemigos y mutantes
│       ├── roguelike_progression.script XP, niveles y puntos de mejora
│       ├── roguelike_trade.script      comercio y precios de Roguelike
│       ├── roguelike_death_ui.script   interfaz de muerte
│       ├── roguelike_corpse.script     cadáver persistente y tarea PDA
│       └── roguelike_bootstrap.script  registro de callbacks
├── extern/xray-monolith/ ← Modded Exes (clone local gitignored; rama roguelike-chip-api)
├── standalone/          ← paquete listo para distribuir
├── docs/
│   ├── INSTALACION.md          instalar el mod en Anomaly
│   ├── ARQUITECTURA.md         cómo está organizado el mod
│   ├── BUILD_ENGINE.md         compilar el motor en Windows
│   ├── INTEGRACION_ANOMALY.md  conectar callbacks con el juego
│   └── REVISION_COMPLETA.md    hallazgos y limitaciones del release
└── tools/
    ├── install.ps1             instala con backup
    ├── uninstall.ps1           restaura los originales
    ├── apply_monolith_patch.py  aplica el patch completo
    ├── anomaly_roguelike_engine.patch  parche reproducible del engine
    ├── build_monolith.cmd      compila el engine Modded Exes (DX11 x64)
    └── build_release_package.py  genera el ZIP EXE + overlay
```

## Estado actual

La base del mod está implementada en `gamedata/` y sincronizada con el paquete
standalone y el instalador. La revisión encontró y corrigió errores de loot,
enemigos y disfraces. El flujo publicable de muerte es el Game Over vanilla;
el diálogo Experimental de selección de semilla está inactivo. La validación
realizada es estática y con mocks; falta la prueba final dentro de Anomaly 1.5.3.

- [x] Repo inicializado y motor xray-16 como submódulo.
- [x] Núcleo de run con semilla reproducible, estado persistente y callbacks.
- [x] Flujo vanilla de nueva partida y botón **Nueva partida** en el menú regular de muerte.
- [x] Muerte tipo Ironman: se borran los `.scop`/`.scoc` de la run actual y se conservan los de otras partidas.
- [x] Tres clases con armas de inicio diferenciadas y pistola básica común.
- [x] Cuchillo Roguelike `wpn_knife5`, drops de munición, partes de mutantes y chips.
- [x] Economía y progresión específicas de Roguelike (detalle abajo).
- [x] Paquete standalone, instalador y ZIP actualizados.
- [ ] Prueba final en partida real: nueva run, muerte, reinicio y kits de clase.

## Kits iniciales

| Clase | Arma principal | Secundaria |
|-------|----------------|------------|
| `pistol` | FN Five-seveN (`wpn_fn57`) | PM (`wpn_pm`) |
| `shotgun` | SPAS12 (`wpn_spas12`) | PM (`wpn_pm`) |
| `rifle` | AK74 (`wpn_ak74`) | PM (`wpn_pm`) |

Cada clase recibe 10 cajas de munición de su arma principal, 2 cajas de
`ammo_9x18_fmj` para la PM (32 balas), el cuchillo `wpn_knife5`, 3 vendajes y
3 botiquines.

## Balance actual

- **Drops:** humanos sueltan 10–12 balas; mutantes, 1–3. El paquete extra de
  balas está desactivado.
- **Comercio:** al comprar objetos a mercaderes durante una run Roguelike se
  aplica un recargo del 15%. No se multiplica lo que el juego paga al jugador
  por sus objetos.
- **Progresión:** nivel máximo 50. El costo de subir de nivel se multiplica por
  1.5; la XP ganada al eliminar enemigos no se multiplica.

## Uso rápido

Con Anomaly cerrado, desde esta carpeta:

```powershell
# 1. Instalar el mod en tu carpeta de Anomaly
.\tools\install.ps1 -GamePath "C:\Ruta\A\Anomaly"

# 2. Activar debug en el LTX si quieres ver logs
#    (gamedata/configs/mods/roguelike_mod.ltx → debug = true)
```

Para probar los cambios de kit o de muerte, inicia una **run Roguelike nueva**;
las runs ya iniciadas conservan el loadout con el que comenzaron.

## Paquete para jugar

Para modificar Anomaly hacia el mod, el artefacto de release es
`releases/Anomaly-Roguelike-1.5.3.zip`:

- `bin/AnomalyDX11.exe`: engine compilado con el parche Roguelike.
- `gamedata/`: overlay con scripts, configs, textos y recursos.
- `tools/install.ps1` y `tools/uninstall.ps1`: instalación con backup y restauración.
- `License.txt`: condiciones del engine, uso no comercial.

Requiere una instalación base de Anomaly 1.5.3 con sus assets; no incluye los
assets propietarios del juego. El instalador guarda los originales en
`.roguelike_backup` antes de sobrescribirlos.

El release privado `v0.1.0-roguelike` de GitHub incluye el ZIP y su `.sha256`.

El paquete `standalone/Roguelike-Mod.zip` es solo `gamedata` y no incluye el
motor; con Anomaly stock las funciones nativas de chips no funcionarán.
Instrucciones en [docs/INSTALACION.md](docs/INSTALACION.md).

## Validación

- Parseo de scripts con `luaparser` y de los XML modificados.
- Mocks Lua para loadouts, muerte/save, drops, comercio y progresión.
- Copias de repo, standalone, instalación y ZIP comparadas; el release ZIP tiene
  511 entradas y el standalone 510, ambos pasan `testzip`.
- EXE nuevo compilado correctamente; el release `Anomaly-Roguelike-1.5.3.zip`
  tiene SHA256 `a5cff57f686a0fa75e170a62605cb92ed31c7320cb239f85b24f35474e64dc5e`.
- **Validado:** el EXE nuevo arranca hasta el main loop y muestra la ventana de
  Anomaly sin crash inmediato.
- **Pendiente:** prueba completa en Anomaly 1.5.3 dentro de una partida real:
  nueva run, muerte, borrado de saves y ausencia de errores Lua anteriores.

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

## Licencias

- Código del mod: a definir por el autor.
- OpenXRay/xray-16: referencia externa (https://github.com/OpenXRay/xray-16); ya no es submódulo. Commits locales respaldados en `degere/xray-16` (rama `roguelike-chip-api`).
- Engine Modded Exes del paquete EXE + overlay: conserva `extern/xray-monolith/License.txt`; uso no comercial.
- Anomaly es un mod standalone; sus assets tienen condiciones propias de uso — el contenido de este repo no incluye assets de Anomaly.
