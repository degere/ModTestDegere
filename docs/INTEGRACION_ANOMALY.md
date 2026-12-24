# Integración con Anomaly (callbacks)

**Estado: implementación contra la API de Anomaly 1.5.3 con menú regular de
muerte** (verificado contra la guía de modding de Anomaly: sistema de callbacks
de `axr_main.script`, ciclo de vida de scripts y persistencia
`save_state`/`load_state`). El diálogo Roguelike queda desactivado y los flags
de restart heredados de saves no provocan otro cambio de nivel; el resto del
engine y de los módulos permanece restaurado.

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

## Callbacks registrados (nueva partida y muerte regular)

| Callback                  | Momento                                   | Acción del mod                          |
|---------------------------|-------------------------------------------|-----------------------------------------|
| `save_state(m_data)`      | el jugador guarda                         | escribe `m_data.roguelike`              |
| `load_state(m_data)`      | el motor deserializa el guardado          | lee `m_data.roguelike` o marca run nueva |
| `on_game_load()`          | tras load_state, sin `db.actor` aún       | crea la run si es primera carga          |
| `actor_on_first_update()` | primer tick, `db.actor` disponible        | anuncia run nueva/restaurada en pantalla |
| `actor_on_death`          | muerte del actor                          | registra la muerte; no abre el diálogo Roguelike |
| `npc_on_death_callback`   | fallback de muerte de entidades           | filtra `victim == actor` y registra      |
| `actor_on_net_destroy`    | el objeto del actor se destruye           | fallback de muerte o cambio de nivel     |
| `on_before_level_changing`| transición de nivel                       | desambigua `actor_on_net_destroy`        |

## Notas de diseño importantes

- **La creación de runs usa el flujo vanilla de New game.** Al morir se usa el
  menú regular de Game Over; no se muestra el diálogo Roguelike ni se hereda el
  restart experimental de una save anterior.
- **Ironman por run:** al morir un actor en modo Roguelike se eliminan los
  `.scop`/`.scoc` asociados al `run_id` de esa run, como hace Ironman. Los
  guardados de otras runs se conservan; los saves antiguos sin `run_id` se
  identifican por semilla y clase.
- **Economía y progresión:** los objetos comprados a mercaderes tienen un
  recargo del 15% solo en Roguelike. Subir de nivel cuesta 1.5x la XP base;
  la XP ganada por eliminaciones no se multiplica.
- **La muerte se detecta con `actor_on_death` y callbacks vanilla de respaldo:**
  `npc_on_death_callback` y `actor_on_net_destroy`, desambiguados por
  `on_before_level_changing`.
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
- El flujo de nueva partida no requiere parches de engine. La protección de
  `WeaponMagazined.cpp` se conserva aparte para evitar crashes al disparar
  durante destrucciones de objetos.
