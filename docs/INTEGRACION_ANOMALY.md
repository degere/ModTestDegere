# Integración con Anomaly (callbacks)

**Estado: implementado y validado contra la API de Anomaly 1.5.3** (verificado
contra la guía de modding de Anomaly: sistema de callbacks de `axr_main.script`,
ciclo de vida de scripts y persistencia `save_state`/`load_state`).

## Cómo se carga el mod

Anomaly carga los `.script` de `gamedata/scripts/` de forma perezosa y llama a
la función global `on_game_start()` **en cada script que la define**, una vez
por sesión de juego (cargar partida o nueva partida). Ahí es donde
`roguelike_bootstrap.script` registra sus callbacks. Al volver al menú
principal o salir, el motor llama `on_game_end()` y desregistramos.

Orden de arranque de una sesión:

```
on_game_start() (por script) -> load_state -> on_game_load
-> primer tick -> actor_on_first_update (db.actor disponible)
```

## Callbacks registrados (todos vanilla, sin exes moddeados)

| Callback                  | Momento                                   | Acción del mod                          |
|---------------------------|-------------------------------------------|-----------------------------------------|
| `save_state(m_data)`      | el jugador guarda                         | escribe `m_data.roguelike`              |
| `load_state(m_data)`      | el motor deserializa el guardado          | lee `m_data.roguelike` o marca run nueva |
| `on_game_load()`          | tras load_state, sin `db.actor` aún       | crea la run si es primera carga          |
| `actor_on_first_update()` | primer tick, `db.actor` disponible        | anuncia run nueva/restaurada en pantalla |
| `npc_on_death_callback`   | muere una entidad                         | filtra `victim == actor` y registra      |
| `actor_on_net_destroy`    | el objeto del actor se destruye           | muerte o cambio de nivel (ver abajo)     |
| `on_before_level_changing`| transición de nivel                       | desambigua `actor_on_net_destroy`        |

## Notas de diseño importantes

- **No existe `actor_on_death` en Anomaly 1.5.x.** La única señal directa de
  muerte del actor es `actor_on_before_death`, que **requiere los exes
  moddeados**. Por eso combinamos `npc_on_death_callback` (filtrando el actor)
  con `actor_on_net_destroy` + guardia de cambio de nivel.
- **La persistencia no usa netpacket.** El sistema canónico de Anomaly es la
  tabla `m_data` compartida, serializada por Marshal dentro del `.scoc`. El
  estado se guarda namespaced en `m_data.roguelike = { version, seed, attempt,
  active, modifiers }`. En `m_data` solo se pueden serializar nil, boolean,
  number, string y tablas anidadas (nunca funciones ni game_object).
- **Los handlers son funciones con nombre** en el bootstrap: el sistema de
  callbacks guarda las funciones como claves de tabla, y una función anónima
  no puede desregistrarse después.
- Registro y desregistro defensivos con `pcall`: si la API cambia entre
  versiones de Anomaly, el mod se degrada sin romper la partida (constancia en
  el log: `callback NO registrado: ...`).

## Depuración

- Log del motor: `appdata/logs/xray_<usuario>.log`. Buscar líneas
  `roguelike` / `callback registrado`.
- `debug = true` en `configs/mods/roguelike_mod.ltx` activa el log detallado.
- Si algún día adoptamos los exes moddeados, añadir
  `actor_on_before_death(who_id, flags)` como señal preferente de muerte.
