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
Cada run tiene una semilla entera de 31 bits. Todo el azar del mod sale del
PRNG aritmético propio (`rng_next_pure`, LCG estilo glibc) sembrado con esa
semilla, **no** de `math.random` — así una misma semilla produce siempre la
misma run, también entre máquinas. La semilla se persiste en el netpacket del
guardado (`save_packet`/`load_packet` con magic `rglk`).

### Muerte y attempts
`roguelike_core.register_death()` registra el intento y `reset_after_death()`
reinicia solo la progresión de la run. `roguelike_run` centraliza el reset de
campaña, la clonación del cadáver en `roguelike_corpse` y el regreso a Cordon;
la cola temporal de Lua no se usa para perder objetos durante el viaje.

### Configuración en LTX propio
`configs/mods/roguelike_mod.ltx` se lee con `ini_file`, el formato nativo del
motor. No depende de MCM (Mod Config Menu) aunque se puede añadir luego.

### Callbacks defensivos
Todo contacto con la API de Anomaly va envuelto en `pcall` y los nombres de
callback se registran por tabla (`HOOKS` en bootstrap), de forma que un cambio
de API no rompe la partida del jugador — solo deja el mod sin enganchar, y
queda registrado en el log.

## Capa de motor (extern/xray-16)

El submódulo `extern/xray-16` está para cambios C++ puntuales que los scripts
no permiten (por ejemplo, exposición de nuevas funciones a Lua vía `export/`).
Ojo: **Anomaly usa su propio build del motor**, no el de este submódulo. Los
cambios de motor de este repo aplican a un CoP con motor propio; para Anomaly,
la capa script es la que manda. Ver `docs/BUILD_ENGINE.md`.
