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
├── extern/xray-16/      ← motor (submódulo git de OpenXRay/xray-16)
├── standalone/          ← paquete listo para distribuir
├── docs/
│   ├── INSTALACION.md          instalar el mod en Anomaly
│   ├── ARQUITECTURA.md         cómo está organizado el mod
│   ├── BUILD_ENGINE.md         compilar el motor en Windows
│   └── INTEGRACION_ANOMALY.md  conectar callbacks con el juego
└── tools/
    ├── install.ps1             copia gamedata a la carpeta de Anomaly
    └── uninstall.ps1           revierte la instalación
```

## Estado actual

La base del mod está implementada en `gamedata/` y sincronizada con el paquete
standalone y el instalador. La validación realizada es estática y con mocks;
falta la prueba final dentro de Anomaly 1.5.3.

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

## Paquete standalone

También hay una versión lista para distribuir en `standalone/`:

- `standalone/Roguelike-Mod.zip`: paquete comprimido.
- `standalone/Roguelike/`: carpeta equivalente sin comprimir.

Incluye `gamedata`, instalador, desinstalador, README y licencia. Usa una
instalación de Anomaly existente; no incluye el motor ni los assets del juego.
Instrucciones en [standalone/Roguelike/README.md](standalone/Roguelike/README.md).

Más detalles de instalación en [docs/INSTALACION.md](docs/INSTALACION.md).

## Validación

- Parseo de scripts con `luaparser` y de los XML modificados.
- Mocks Lua para loadouts, muerte/save, drops, comercio y progresión.
- Copias de repo, standalone, instalación y ZIP comparadas; el ZIP actual tiene
  509 entradas y pasa `testzip`.
- **Pendiente:** comprobación final en Anomaly 1.5.3 dentro de una partida real.

## Licencias

- Código del mod: a definir por el autor.
- Motor xray-16: submódulo, con su propia licencia (BSD-3-clause modificada; ver `extern/xray-16/License.txt`).
- Anomaly es un mod standalone; sus assets tienen condiciones propias de uso — el contenido de este repo no incluye assets de Anomaly.
