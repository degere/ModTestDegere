# FASE 7 — Mundo: minijefes, zonas y comercio

> **Actualización FASE 8:** el piloto de Pantanos se retiró y la campaña actual
> comienza en Cordon. Este documento queda como histórico de diseño; el estado
> actual y el bucle de muerte están en [FASE8_PROGRESO.md](FASE8_PROGRESO.md).

**Estado:** piloto histórico; la campaña actual está en FASE 8  
**Fase anterior:** F6 — Spawner y oleadas, verificada  
**Objetivo:** progresión de exploración por fronteras hasta Chernóbil y comercio neutral en campamentos vanilla.

---

## 1. Alcance acordado

### 1.1 Zonas y minijefes

- La zona piloto será **los Pantanos (`k00_marsh`)**, junto a la base de Clear Sky.
- La frontera inicial será con **Cordon**.
- La versión final tendrá **un mínimo de 3 zonas**, cada una con su propio minijefe.
- Se implementará primero la zona piloto y después se replicará el sistema por el resto del mapa.
- Cada minijefe aparecerá **siempre cerca de la frontera** de su zona, no como parte aleatoria de las oleadas.
- Los minijefes **reaparecen en cada run nueva**; no se limita a aparecer una sola vez para todo el metagame.
- El desbloqueo de una zona se producirá al derrotar al jefe que custodia su acceso/frontera.
- Se usarán NPCs vanilla potenciados mediante configs LTX, sin assets nuevos.
- Vida, equipo y loot se escalarán con el nivel del actor; el loot especial podrá incluir chips de tiers superiores.
- Los minijefes quedarán separados del tracking de las oleadas automáticas para no alterar F6.

### 1.2 Cómo funcionará el desbloqueo

La propuesta técnica validada contra Anomaly 1.5.3 es:

1. Localizar los restrictores vanilla que conectan Pantanos con Cordon.
2. Bloquear la transición en `ui_sr_teleport.msg_box_ui` mientras el minijefe fronterizo esté vivo.
3. Impedir también que `txr_routes.scan_route` reactive la ruta automáticamente al tocar el restrictor.
4. Al morir el minijefe, habilitar la transición y guardar el desbloqueo en `m_data.roguelike_world`.
5. Al morir el actor o comenzar una run nueva, restablecer al jefe y bloquear de nuevo la frontera.

Las secciones localizadas en `sr_teleport_sections.ltx` son:

- `mar_space_restrictor_to_escape_1` y `_2`: Pantanos → Cordon.
- `esc_space_restrictor_to_marsh_1` y `_2`: Cordon → Pantanos.

Importante: en estos `space_restrictor`/`sr_teleport`, la comprobación `enable` de LTX está commented out en el script vanilla. Por eso `enable_level_changer(false)` no es suficiente; el override de `ui_sr_teleport.script` y el wrapper de rutas son la barrera efectiva. Se conservan las llamadas a `enable_level_changer` como apoyo para level changers nativos.

### 1.3 Comercio neutral en campamentos vanilla

- Los puntos de comercio estarán en **campamentos vanilla existentes**.
- Los comerciantes pertenecerán a una **facción neutral**, idealmente compartida con el personaje para que matar integrantes de otras facciones no los convierta automáticamente en enemigos.
- Las tiendas tendrán todo el catálogo de objetos tradables: equipamiento, chips, munición, consumibles y artefactos, con las excepciones que imponga el motor.
- El comerciante comprará todos los tipos de objetos admitidos por el sistema de trade.
- El multiplicador inicial de venta al jugador será **x1.5** sobre el precio base; el precio que paga al jugador dependerá del estado/condición del objeto.
- Los multiplicadores y el inventario base serán editables en LTX.
- Campamento piloto confirmado: `mar_base_owl_stalker_trader`, en la base de Clear Sky de Pantanos. Su perfil vanilla es `items\trade\trade_csky_spore.ltx`; el mod usa un wrapper conditional que selecciona `items\trade\trade_roguelike.ltx` solo en Roguelike, sin sustituir globalmente la lógica vanilla.
- El comerciante piloto usa la comunidad neutral `trader`, no `actor_roguelike`. Así las facciones no lo ven como enemigo; la matriz lo deja amigo de `actor_roguelike` y neutral para el resto. La comunidad se asigna al entrar online y persiste en el objeto ALife.
- La puerta vanilla de Sidorovich en Rookie Village usa `esc_trader_door.ltx`. El mod sobrescribe esa condición con `roguelike_trader_door_allowed`: `actor_roguelike` puede abrirla aunque sea hostil a `stalker`; las demás facciones conservan la regla vanilla.

## 2. Validación técnica de la facción neutral

El motor expone APIs como `set_character_community`, `set_community_relation`, `set_relation` y `set_community_goodwill`. Anomaly también utiliza comunidades de jugador con prefijo `actor_*`.

Se validaron dos rutas: reutilizar una comunidad neutral existente o crear una comunidad propia para actor + comerciantes. La implementación elegida es:

- `actor_roguelike` para el jugador Roguelike, registrado como comunidad nueva con índice 32.
- `trader` para el comerciante piloto, para no hacer que todas las facciones lo atacan.
- La matriz `game_relations.ltx` queda validada como 33×33: `trader` es neutral para las facciones y tiene relación favorable con `actor_roguelike`.

La comunidad nueva no debe tratarse como un simple cambio Lua: la tabla del motor valida su tamaño y sus entradas. La implementación mantiene que:

- actor y comerciantes no se ataquen entre sí;
- matar enemigos de otras facciones no convierta a los comerciantes en enemigos del jugador;
- las facciones hostiles sigan pudiendo atacar al actor fuera de la protección temporal del spawn;
- las misiones y el modo normal no se rompan.

## 2.bis Spawn inicial y facción jugable

La viabilidad se comprobó contra los scripts y configs desempaquetados de Anomaly:

- La UI de nueva partida guarda `new_game_faction` y `new_game_map`.
- `ui_mm_faction_select.on_game_load` lee esa ubicación y fija `start_pos`.
- `plugins/new_game_start_locations.ltx` permite definir la posición por facción o por nivel.
- La config real contiene `roguelike_start_locations` con `rookie_village = l01_escape,true`, que corresponde a Cordon.
- La UI de Roguelike también fuerza `rookie_village` al seleccionar la facción y al comenzar la partida; no queda el antiguo `hidden_base` forzado.
- `simulation_objects.ltx` confirma que `k00_marsh` está vinculado con `l01_escape` (Cordon).

Por tanto, hay dos casos diferentes:

1. **Spawn Roguelike en Cordon:** se fija `rookie_village` en `l01_escape` tanto en el LTX como en la UI de nueva partida.
2. **Protección temporal del spawn:** dentro de 35 m del punto de aparición el actor usa la comunidad genérica `actor` para no recibir disparos inmediatos; al salir se restaura `actor_roguelike`. Fuera de ese radio las facciones y las oleadas conservan su hostilidad normal.
3. **Facción jugable Roguelike:** se llama **Roguelike** (`roguelike`) y solo está visible cuando la casilla Modo Roguelike está activa. Registra su comunidad y configura selección en la UI, textos, iconos, loadout y ubicaciones iniciales. Las clases Pistol, Shotgun y Rifle se conservan.

La facción neutral para los comerciantes no necesita aparecer como facción jugable en el menú. Si se crea una comunidad nueva, `set_character_community` fallará hasta que exista en `game_relations`; no basta con usar un nombre arbitrario en Lua.

## 3. Precios y estado de los objetos

El sistema de trade de Anomaly ya contempla perfiles y condición de los objetos. Se podrá reutilizar, sin reescribir el motor:

- `current_buy_item_exponent`: controla cómo el comerciante valora lo que compra al jugador según su condición; el valor vanilla habitual es `2.25`.
- `current_sell_item_exponent`: controla el factor de condición al venderle objetos al jugador; el valor vanilla habitual es `0.75`.
- Descuentos del perfil piloto: `discount_roguelike` con `sell = 1.5` (precio que paga el jugador) y `buy = 0.2` (pago al jugador).
- `buy_item_exponent = 2.25` y `sell_item_exponent = 0.75`; `buy_item_condition_factor = 0.0` permite comprar objetos con cualquier condición, con valor reducida por su estado.
- `trade_roguelike.ltx` incluye las categorías tradables, excluye `unused`, `money` y `parts`, y agrega los 40 chips Roguelike. El stock generado tiene 1.434 entradas válidas en total, incluidos 40 chips; el rendimiento con ese inventario completo queda pendiente de probar en juego.
- El reabastecimiento usa el sistema `trade_manager` vanilla.

La fórmula del motor ya reduce el valor de objetos dañados. Los valores exactos de aumento de precio y de pago según condición serán configurables y se balancearán con pruebas, no como cifras fijas en Lua.

## 4. Persistencia y compatibilidad

- El jefe y el bloqueo de frontera se guardan en `m_data.roguelike_world` con la semilla de la run, sin serializar IDs de objetos.
- El desbloqueo es exclusivo de la run y se pierde al morir el actor o al comenzar una run nueva; se libera el jefe anterior para que reaparezca.
- Se detectan muertes online y offline (`npc_on_death_callback`, `monster_on_death_callback` y `squad_on_npc_death`).
- Las saves existentes sin `roguelike_world` reciben valores por defecto y no rompen la carga.
- En partida normal, los wrappers de comercio y rutas no aplican cambios.

## 5. Orden de implementación

1. **Zona piloto:** Pantanos (`k00_marsh`), frontera con Cordon — implementado en el repo.
2. **Minijefe fronterizo:** `rl_border_boss_marsh`, spawn cerca del waypoint de rechazo y desbloqueo al morir — implementado; prueba en juego pendiente.
3. **Comerciante neutral piloto:** wrapper conditional, comunidad `trader` y perfil `trade_roguelike.ltx` — implementado.
4. **Inventario y precios:** stock completo, chips, venta x1.5 y pago según condición — implementado; balance y rendimiento pendientes.
5. **Persistencia:** `m_data.roguelike_world`, muerte y nueva run — implementado; save/load en juego pendiente.
6. **Expansión:** ruta completa Cordón → Basura → Bar → Military → Radar → Pripyat → Stancia → Chernóbil — implementada en el repo; pruebas en juego pendientes.
7. **Pruebas e instalación:** siempre con Anomaly y `AnomalyDX11` cerrados.

## 6. Decisiones aún abiertas

| Decisión | Estado |
|---|---|
| Zona piloto y frontera | Definidas: Pantanos (`k00_marsh`) → Cordon (`l01_escape`); secciones `mar_space_restrictor_to_escape_1/2` y `esc_space_restrictor_to_marsh_1/2` |
| Spawn inicial | Implementado: Cordon (`rookie_village`, `l01_escape`) con protección temporal de 35 m |
| Campamento vanilla piloto | Confirmado: `mar_base_owl_stalker_trader`, base de Clear Sky |
| Escenario final de Chernóbil | Confirmado: `l12_stancia_2` (Chernóbil NPP Norte) |
| Facción neutral y jugable | Jugador: `actor_roguelike`; comerciante piloto: comunidad neutral `trader`, amigo del jugador y neutral para las facciones |
| Desbloqueo por run | Implementado en `m_data.roguelike_world`; se pierde al morir o al comenzar una run nueva |
| Multiplicador inicial de venta | Implementado: **x1.5** (`sell = 1.5`); pago `buy = 0.2` y condición con exponente 2.25; balance pendiente |
| Inventario base | Implementado: 1.434 entradas en total, incluidos 40 chips; rendimiento del stock completo pendiente de prueba |

## 7. Conexión con el endgame

- La campaña permite avanzar de zona en zona, matando los jefes fronterizos, hasta llegar a **Chernóbil NPP**. Los niveles relacionados son `l12_stancia` (Sur) y `l12_stancia_2` (Norte), ya confirmado como escenario final.
- **F8 — Endgame** implementa la horda de Chernóbil, el jefe final en `l12_stancia_2` (Chernóbil NPP Norte) y el trigger de victoria cuando el jugador lo mate.
- F7 debe dejar la ruta y los desbloqueos preparados para conectar ese final.
- El balance final, empaquetado y pulido visual pertenecen a **F9 — Pulido**.

## 8. Criterio de cierre de F7

- El minijefe fronterizo bloquea la transición y su muerte la habilita.
- El jefe reaparece en una run nueva y el bloqueo se restaura correctamente.
- El sistema funciona con save/load y no interfiere con las oleadas de F6.
- Actor y comerciantes neutrales no se atacan; las facciones hostiles siguen siendo hostiles.
- Las tiendas tienen stock base, compran los objetos admitidos y aplican precios según condición.
- La expansión a un mínimo de 3 zonas usa el mismo patrón sin duplicar lógica.
- La ruta permite avanzar hasta Chernóbil y queda preparada para el jefe final de F8.
- Partida normal sin modo roguelike permanece intacta.

## 9. Archivos del piloto y validación realizada

Implementados en `gamedata/`:

- `scripts/roguelike_trade.script`: wrapper conditional de perfil y comunidad del comerciante.
- `scripts/roguelike_world.script`: minijefe, frontera, run y persistencia.
- `scripts/ui_sr_teleport.script`: override vanilla con la barrera de frontera.
- `configs/items/trade/trade_roguelike.ltx`: perfil, precios y stock.
- `configs/creatures/roguelike_enemies.ltx`: sección `rl_border_boss_marsh`.
- `configs/text/eng/string_roguelike.xml` y `configs/text/spa/string_roguelike.xml`: mensaje de frontera bloqueada.

Validación estática completada: sintaxis Lua de los scripts nuevos y modificados, XML de textos y UI, matriz de relaciones 33×33 y stock sin duplicados y sin los siete identificadores inexistentes o no tradables detectados. **No se instaló ni se ejecutó Anomaly en esta etapa.**

Pruebas pendientes en juego:

1. Nueva run Roguelike: spawn en Pantanos, aparición única del minijefe y bloqueo de ambas direcciones.
2. Matar al minijefe: apertura de la frontera y persistencia al guardar/cargar.
3. Morir o iniciar otra run: reaparece el jefe y vuelve el bloqueo.
4. Comerciante: comunidad neutral, stock/chips, venta x1.5 y compra según condición.
5. Rendimiento del stock completo de 1.434 entradas; si el motor lo lastra, reducir stock visual sin perder el catálogo tradable.
6. Partida normal: comerciante, rutas y oleadas sin cambios.

## 10. Expansión completa implementada en el repo

- Nuevo módulo `scripts/roguelike_campaign.script`: siete zonas de destino, mini-jefes por frontera y desbloqueo secuencial por run.
- Ruta: `l01_escape` → `l02_garbage` → `l05_bar` → `l07_military` → `l10_radar` → `l11_pripyat` → `l12_stancia` → `l12_stancia_2`.
- Los mini-jefes aparecen en el nivel de origen junto a la frontera principal: Cordón, Basura, Bar, Military, Radar, Pripyat y Stancia.
- El estado se guarda en `m_data.roguelike_campaign` (`seed`, `unlocked`, `boss_dead`); morir o empezar otra run reinicia la campaña.
- Las entradas alternativas a una zona bloqueada también se cierran mediante las rutas de `txr_routes`; el viaje rápido se intercepta con `ChangeLevel` para no saltarse el progreso.
- `ui_sr_teleport.script` consulta tanto el piloto (`roguelike_world`) como la campaña (`roguelike_campaign`). El piloto de Pantanos permanece separado.
- Se añadieron `rl_border_boss_cordon`, `rl_border_boss_garbage`, `rl_border_boss_bar`, `rl_border_boss_military`, `rl_border_boss_radar`, `rl_border_boss_pripyat` y `rl_border_boss_stancia` a `roguelike_enemies.ltx`.

Validación estática: sintaxis Lua, existencia de las 16 secciones principales en `txr_routes` y de las 7 secciones de mini-jefes en la config. Instalación completada: 496 archivos sincronizados sin diferencias. La ejecución en Anomaly y el save/load siguen pendientes de prueba en juego.

## 11. Resistencia de mini-jefes contra un solo disparo

- Se verificó en el motor que el `health` online de un NPC está normalizado a `0..1`; los valores `Health = 500`, `650`, etc. del LTX no crean una barra equivalente para los stalkers.
- `roguelike_campaign.script` ahora limita el daño final de `rl_border_boss_marsh` y de los siete jefes de campaña mediante `BOSS_DAMAGE_CAP` (del 10% al 5% de vida por impacto).
- El límite se aplica en `npc_on_before_hit` y en el hook `CBeforeHitAfterCalcs` del motor, después de armadura, inmunidades y escala de hueso. El respaldo considera los multiplicadores de cuello/cabeza/ojos/mandibula para también cubrir ejecutables sin ese hook; no modifica a los enemigos normales.
- El archivo instalado en `D:\Anomaly-1.5.3-Full.2\gamedata\scripts\roguelike_campaign.script` quedó sincronizado con el repo y su sintaxis Lua valida.
- Prueba en juego pendiente: varios impactos para matar al mini-jefe, comprobación de que no muere con un headshot y verificación de que al morir se abre la frontera y persiste el desbloqueo.

## 12. Escolta de mini-jefes

- El spawn automático ya no crea un NPC solitario: crea **el mini-jefe más 4 guardias** alrededor de la frontera, a 3 metros del punto principal.
- La escolta usa **2 regulares + 2 veteranos/élite de la facción del jefe**: bandidos veteranos en Cordón/Pantanos; zombied, Duty, Army, Greh y Monolito con regulares y élites en las zonas correspondientes.
- Se crea primero el grupo completo y el jefe solo si los 4 guardias se crearon; si falla uno, se cancelan los objetos parciales y se reintenta.
- Los IDs de los guardias se liberan al morir el actor o reiniciar la run, junto con el jefe. El piloto de Pantanos usa la misma regla.
- Prueba en juego pendiente: comprobar que cada spawn muestra 5 NPC (jefe + 4 guardias), que no queda un jefe solo si falla un spawn y que la limpieza no duplica grupos al reiniciar.

## 13. Arma garantizada de mini-jefes

- Al morir cualquiera de los ocho mini-jefes (`rl_border_boss_marsh`, `rl_border_boss_cordon`, `rl_border_boss_garbage`, `rl_border_boss_bar`, `rl_border_boss_military`, `rl_border_boss_radar`, `rl_border_boss_pripyat` y `rl_border_boss_stancia`), `roguelike_loot.script` crea un arma adicional al suelo junto al cadáver. No se deja dentro del inventario del cuerpo porque `death_manager` aleatoriza la condición de las armas ahí contenidas.
- El pool es vanilla y de gama media/alta: `wpn_lr300`, `wpn_abakan`, `wpn_groza`, `wpn_val` y `wpn_svd`. Se filtran con `ini_sys:section_exist` antes de elegir una al azar.
- La arma se crea sin registrarla, se establece `data.condition = 1.0` con `utils_stpk.get_weapon_data`/`set_weapon_data` y después se registra. Así la durabilidad completa se conserva también si el item está offline, siguiendo el patrón vanilla de `treasure_manager` y `tasks_pump_station_defense`.
- La detección usa la sección del game object y, como respaldo, la del server object. No modifica las probabilidades ni los drops de enemigos normales.
- Corrección de crash al guardar: `spawn_item3` registra automaticamente los objetos con `parent_id = 65535` aunque se pase `false`. El script comprueba el registro y no reproduce `alife():register` sobre ese objeto; solo lo hace cuando el objeto todavía no está registrado.
- Prueba en juego pendiente: matar un mini-jefe, recoger el arma del suelo, guardar la partida y comprobar que no hay crash y que la durabilidad queda al 100%.

## 14. Precios por categoría en vendedores

- `roguelike_trade.script` registra el callback vanilla `on_get_item_cost`. Durante una run Roguelike, al comprar al vendedor (`profile.mode = 2`) aplica factores configurables: munición `0.5`, resto del catálogo `1.5` y chips de reparación `roguelike_chip_wpnheal*` `0.5`.
- Los factores están en `[trade]` de `configs/mods/roguelike_mod.ltx`: `ammo`, `other` y `repair_chip`. Un valor `0.5` deja el 50% del precio y `1.5` el 150%.
- No se modifica el precio al vender objetos al comerciante (`profile.mode = 1`) ni el comercio fuera del modo Roguelike.
- Prueba en juego pendiente: comparar el precio de una caja de balas, un arma/medkit y un chip `wpnheal` antes y después, y comprobar que la venta al vendedor conserva su cálculo vanilla.

## 15. F8 — Endgame en Chernóbil

- Nuevo módulo `scripts/roguelike_endgame.script`, independiente de los mini-jefes fronterizos. Solo actúa cuando el modo Roguelike está activo y `roguelike_campaign.is_level_locked("l12_stancia_2")` devuelve `false`, es decir, después de derrotar al último mini-jefe de Stancia.
- Al entrar en `l12_stancia_2` se crea una horda de **8 monolitas** (4 regulares y 4 élite) más `rl_final_boss_monolith`. Las monolitas usan `rl_final_horde_monolith_0` y `rl_final_horde_monolith_elite`, secciones propias que permiten limpiarlas después de cargar una save sin liberar enemigos normales. El punto principal usa el objeto real `aes2_monolith_camp1` del nivel; si el smart terrain todavía no está en `db.storage`, usa una vertex válida 22 m delante del actor como respaldo, sin coordenadas fijas.
- El grupo se crea completo antes de marcar el encuentro como iniciado. Si falla cualquier NPC, se liberan los objetos parciales y se reintenta cada 2 s. No se crean hordas adicionales mientras el jefe exista o el encuentro ya esté iniciado.
- `rl_final_boss_monolith` hereda de `rl_enemy_monolith_elite`, tiene `Health = 2000` y se añade a `BOSS_DAMAGE_CAP` con un máximo de `0.035` de vida por impacto final. No cambia los enemigos normales ni la partida normal.
- La muerte del jefe final se detecta por `npc_on_death_callback`, `monster_on_death_callback` y `squad_on_npc_death`; también se comprueba el objeto ALife en el update. La victoria muestra un aviso y queda guardada en `m_data.roguelike_endgame` (`seed`, `spawned`, `dead`).
- Al morir el actor o cambiar de semilla se liberan el jefe y la horda y se reinicia el encuentro, siguiendo la regla de las runs Roguelike. Una save de otra semilla no hereda la victoria.
- Validación estática realizada: LuaJIT de `roguelike_endgame.script` y `roguelike_campaign.script`, inclusión de `roguelike_enemies.ltx` en `spawn_sections.ltx` y existencia de `aes2_monolith_camp1` en el `level.spawn` de `l12_stancia_2`.
- Pruebas mock con LuaJIT: spawn de 9 NPC, no duplicados, victoria/save/limpieza, recarga con IDs en memoria vacíos y ningún spawn en modo normal.
- Pruebas en juego pendientes: entrar en Chernóbil con la campaña desbloqueada, comprobar 9 NPC y que no se dupliquen al cambiar de nivel/cargar; matar al jefe final y verificar el aviso de victoria; guardar/cargar después de la victoria; morir y comprobar que el encuentro se reinicia; entrar en Chernóbil en partida normal y comprobar que no aparece nada.

## 16. Misión normal Roguelike

- La misión se integra en el sistema normal de tareas de Anomaly y aparece en **PDA → Tareas** (`eptTasks`) con el nombre **Roguelike**, no en una pestaña custom.
- `configs/misc/task/tm_roguelike.ltx` define `roguelike_mode_mission` como tarea storyline; `task_manager.ltx` la incluye automáticamente con `#include "tm_*.ltx"`. Se entrega automáticamente solo cuando `roguelike_core.is_mode_active()` es verdadero.
- `roguelike_mission.script` consulta los metadatos y el estado real de `roguelike_world`, `roguelike_campaign` y `roguelike_endgame`; no duplica la lógica de muerte ni guarda una segunda campaña. Registra los functores `roguelike_mode_text`, `roguelike_mode_target` y `roguelike_mode_status` en los namespaces vanilla de tareas.
- Primero hay que eliminar los 8 mini-jefes fronterizos. Después la descripción cambia a **«Mata al jefe final de Monolito en Chernóbil»** y el objetivo principal pasa a `rl_final_boss_monolith`; la tarea no se completa al morir solo los 8.
- El marcador storyline apunta al siguiente objetivo: al NPC si ya existe y a su restrictor de frontera si todavía no spawnneó. Al spawnear, el objetivo pasa al jefe; al morir o cambiar de objetivo se retiran los spots blink anteriores.
- Todos los cruces de frontera pendientes tienen además un marcador `secondary_task_location` creado con `map_add_object_spot_ser`, visible offline y después de cambiar de nivel/cargar. Se retiran al desbloquear el cruce o completar la misión; los hints con prefijo `Roguelike:` permiten reconocer y limpiar los marcadores serializables de sesiones anteriores sin apoderarse de otros spots.
- `actor_on_task_callback` limpia los marcadores y el estado se guarda en `m_data.roguelike_mission` (`version = 2`, `seed`, `completed`). Las saves antiguas que decían completado al matar solo los 8 se migran al objetivo final; una save versión 2 completada tras matar al jefe final permanece completada. Al morir el actor o cambiar de semilla se reinicia; una partida normal no entrega la tarea.
- Se eliminaron `eptMission`, `ui_roguelike_mission_tab.script` y `ui_roguelike_mission.xml`; se conservan `eptTasks` y `eptPerks`. Textos ES/EN en `string_roguelike.xml`.
- Validación realizada: sintaxis LuaJIT, XML y mock de entrega, múltiples fronteras persistentes, frontera → jefe → muerte → jefe final → completado/save/recarga → modo normal.
- Pruebas en juego pendientes: abrir PDA → Tareas, comprobar el nombre Roguelike y todos los cruces en mapa/minimapa, spawnear un jefe y verificar el cambio de objetivo, eliminar los 8 y comprobar la instrucción final, matar al jefe final y comprobar completado, guardar/cargar y entrar en partida normal.
