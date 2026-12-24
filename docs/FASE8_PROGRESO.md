# FASE 8 — Bucle de muerte, cadáver recuperable y campaña desde Cordon

**Estado:** implementación en el repo; validación en juego pendiente.

## Cambios aplicados

- Al morir en una run Roguelike se conserva la semilla, el intento, la clase y
  el metagame, pero se reinician nivel, XP de run, puntos, modificadores y
  perks de run.
- `roguelike_run.script` solicita el regreso a `l01_escape` en la aldea de
  principiantes de Cordon. Los flags de transición evitan confundir el
  `actor_on_net_destroy` del viaje con una segunda muerte.
- `roguelike_campaign.script` y `roguelike_endgame.script` exponen `reset_run`;
  el reset del actor se centraliza en `roguelike_run` para no duplicarlo.
- `roguelike_corpse.script` crea un `inv_backpack` en el punto de muerte y clona
  sincrónicamente los objetos ALife dentro de él, incluidos subárboles de
  addons/munición. Los originales solo se liberan cuando su rama completa se
  clonó correctamente.
- La condición, munición, addons y metadatos de los objetos se copian mediante
  los packets de `utils_stpk`. Los chips y sus bases se remapean a los nuevos
  IDs con `roguelike_chips.remap_item_id`.
- La tarea `roguelike_corpse_mission` es una tarea storyline normal del PDA.
  Su objetivo es el cadáver más reciente y el stash permanece hasta vaciarse.
  Se admiten varios cadáveres si se muere antes de recuperar el anterior.
- Se eliminó el piloto mod de Pantanos (`k00_marsh`,
  `rl_border_boss_marsh`) y la campaña comienza directamente en Cordon. Se
  conservan la protección del spawn y la puerta del mercader en Cordon, así
  como el contenido vanilla de Pantanos.

## Persistencia

`m_data.roguelike_corpse` guarda los IDs, orden, nivel y vértices de las cajas.
Los objetos siguen siendo objetos ALife hijos de cada caja; no depende de la
cola temporal de eventos de Lua. Los metadatos propios del mod se guardan en
`m_data`, no en variables de usuario de los objetos que se liberan.

## Validación estática realizada

- Parseo de todos los scripts `roguelike*.script` con `luaparser`.
- Parseo XML de los archivos de texto español e inglés.
- Mocks Lua ejecutados: reset de run, clonación con addon, fallo de clonación
  sin liberar originales, remapeo de chips y creación/restauración de la tarea.
- Comprobación de que no quedan referencias activas al piloto en scripts y
  configs propios del mod.
- Los 16 archivos modificados son idénticos en repo, standalone, instalación de
  Anomaly y ZIP; el ZIP tiene 504 entradas y pasó `testzip`.

## Validación en juego pendiente

1. Morir con armas equipadas, munición, addons y chips: comprobar que el stash
   contiene todo y que el actor comienza en Cordon con nivel 1 y kit de clase.
2. Cambiar de nivel y guardar/cargar: el marcador y el stash deben persistir.
3. Vaciar el stash: la tarea debe completarse y la caja/marcador retirarse.
4. Matar un mini-jefe, morir y comprobar que todas las fronteras se bloquean
   y que los jefes y el encuentro final vuelven a spawnear.
5. Comprobar que Pantanos vanilla sigue disponible fuera del modo Roguelike y
   que no aparece el antiguo mini-jefe piloto.
