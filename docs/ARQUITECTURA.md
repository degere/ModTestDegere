# Arquitectura del mod

## Capas

```
┌─────────────────────────────────────────────┐
│  Anomaly 1.5.x (juego, motor X-Ray)         │
│    callbacks de script, netpackets, HUD     │
└───────────────▲─────────────────────────────┘
                │ (callbacks defensivos, pcall)
┌───────────────┴─────────────────────────────┐
│  roguelike_bootstrap.script                 │  ← registro / desregistro
├─────────────────────────────────────────────┤
│  roguelike_run.script                       │  ← ciclo de vida: new game,
│                                             │    muerte, save/load packet
├─────────────────────────────────────────────┤
│  roguelike_core.script                      │  ← estado, semilla, RNG, config
│                                             │    (sin APIs del juego salvo log)
└─────────────────────────────────────────────┘
```

**Regla de dependencia:** `bootstrap → run → core`; `run` llama de forma perezosa
a `corpse`, `campaign` y `endgame`. El `core` no conoce APIs del juego (solo
logging), de modo que la lógica roguelike se puede unit-testear fuera del juego
con cualquier intérprete de Lua.

## Decisiones de diseño

### Semilla reproducible
Cada run tiene una semilla entera de 31 bits. El PRNG aritmético propio
(`rng_next_pure`) se usa para las tiradas deterministas de loot y chips; la
generación de una semilla nueva puede usar tiempo y `math.random`. La semilla
se persiste en el estado de la run y permite reproducir esas tiradas.

### Muerte y attempts
`roguelike_core.register_death()` registra el intento y el borrado Ironman de los
saves de la run. El flujo publicable usa el Game Over vanilla y su botón **Nueva
partida**; el diálogo Experimental con selección de semilla y el regreso
automático a Cordon están inactivos. La clonación del cadáver en
`roguelike_corpse` se conserva para recuperar el botín.

### Configuración en LTX propio
`configs/mods/roguelike_mod.ltx` se lee con `ini_file`, el formato nativo del
motor. No depende de MCM (Mod Config Menu) aunque se puede añadir luego.

### Callbacks defensivos
Todo contacto con la API de Anomaly va envuelto en `pcall` y los nombres de
callback se registran por tabla (`HOOKS` en bootstrap), de forma que un cambio
de API no rompe la partida del jugador — solo deja el mod sin enganchar, y
queda registrado en el log.

## Capas de motor

### OpenXRay (`xray-16`) — eliminado como submódulo

El submódulo `extern/xray-16` se eliminó el 24-dic-2026. Referencia externa:
https://github.com/OpenXRay/xray-16 . Los commits locales de su rama
`roguelike-chip-api` están respaldados en https://github.com/degere/xray-16 .

### `extern/xray-monolith`

Clone local de Modded Exes (`themrdemonized/xray-monolith`, rama
`roguelike-chip-api` sobre la línea `main`) con la API nativa de stats de armas
y los fixes de death/crash usados por Roguelike. El patch completo y reaplicable
está en `tools/anomaly_roguelike_engine.patch`; el script
`tools/apply_monolith_patch.py` lo aplica o reconoce si ya está instalado.
El paquete EXE + overlay incluye el ejecutable compilado y requiere los assets
base de Anomaly 1.5.3. Ver `docs/INSTALACION.md` y `docs/BUILD_ENGINE.md`.
