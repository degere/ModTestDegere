# Integración con Anomaly (callbacks)

El esqueleto del mod se carga solo, pero para que reaccione al ciclo de juego
hay que conectarlo. Este documento describe las opciones, de la menos invasiva
a la más invasiva. **Estado: pendiente de validar con Anomaly instalado** —
los nombres exactos de callback se comprueban con el juego delante.

## Opción 1 — Callbacks del sistema de script de Anomaly (preferida)

Anomaly 1.5.x centraliza callbacks en `RegisterScriptCallback` /
`AddScriptCallback` (módulo `modules.script` / `ui_events` según versión).
`roguelike_bootstrap.script` ya intenta registrarse a:

| Callback         | Momento                          | Acción del mod            |
|------------------|----------------------------------|---------------------------|
| `on_game_start`  | nueva partida                    | `roguelike_run.on_new_game` |
| `actor_on_death` | muere el actor                   | `roguelike_run.on_actor_death` |
| `on_before_save` | guardado                         | serializa estado          |
| `on_after_load`  | carga                            | restaura estado           |

Si el nombre real difiere en tu build (se comprueba en el log:
`callback NO disponible: ...`), se ajusta la tabla `HOOKS` del bootstrap.

## Opción 2 — Parche mínimo a `bind_stalker.script`

Anomaly incluye `gamedata/scripts/bind_stalker.script`. Sustituirlo entero
rompe compatibilidad con otros mods; si hace falta, el parche es:

```lua
-- En actor_binder:net_spawn / net_destroy de bind_stalker.script:
-- (añadir al final de la función correspondiente)
if roguelike_run then
    pcall(roguelike_run.on_new_game)   -- solo en nueva partida
end
```

Y en el binder `save`/`load`:

```lua
if roguelike_run then
    pcall(roguelike_run.save_packet, packet_data)
    pcall(roguelike_run.load_packet, packet_data)
end
```

## Opción 3 — MoD manifesto

Para distribución limpia como mod instalable de Anomaly se añade
`configs/mods/roguelike_mod.ltx` como manifiesto (ya incluido como
configuración) y, en su momento, un `.archive` empaquetado en `releases/`
(excluido del repo por `.gitignore`).

## Depuración

- `debug = true` en `roguelike_mod.ltx` activa el log.
- Consola in-game: `roguelike_core.log("prueba")` desde la consola de Lua
  (Anomaly trae consola de script con `-dev`).
