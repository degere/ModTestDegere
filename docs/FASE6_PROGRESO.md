# FASE 6 — Spawner, oleadas y balance de dificultad

**Estado:** verificada por el jugador en juego; fase cerrada  
**Fase anterior:** F5 — armas y chips  
**Fase siguiente:** F7 — Mundo

---

## Resumen ejecutivo

F6 introduce las oleadas automáticas escaladas por nivel, incluye mutantes y enemigos élite, ajusta la progresión de XP y cierra la integración de los chips con el loot. También elimina la pausa de oleadas para lootear y añade el botón de looteo selectivo por coincidencias exactas.

La instalación fue copiada correctamente: **484 archivos**, con **0 diferencias** entre el repo y `D:/Anomaly-1.5.3-Full.2/gamedata`. Lua y XML pasaron validación estática. El jugador confirmó que F6 está verificada y que todo funciona; la fase queda cerrada.

## 1. Oleadas por nivel

La tabla `LEVEL_WAVES` de `gamedata/scripts/roguelike_spawner.script` define facciones, grupos e intervalo para los niveles 1–50.

| Niveles | Grupos por oleada | Intervalo | Enemigos aproximados por oleada |
|---|---:|---:|---:|
| 1–9 | 3 | 240 s | 12–15 |
| 10–19 | 3 | 220 s | 12–18; 15–21 con `rl_wave_bandit` |
| 20–34 | 4 | 200 s | 16–24 |
| 35–50 | 5 | 180 s | 20–30 |

- El spawn ocurre alrededor del actor, con distancia base de 16 m y paso de 4 m.
- La mezcla usa el PRNG de la run, por lo que la semilla sigue siendo reproducible.
- El temporizador automático es independiente de las oleadas anteriores y no espera a que mueran todos los enemigos.
- El tope de seguridad es de **80 NPC tracked**; si se alcanza, el spawneo se reintenta.
- Las oleadas de smart terrain pueden modularse con una probabilidad configurable de `45%`.
- No quedó reintroducida ninguna pausa de looteo (`loot_pause` / `loot_until`).

### Nota de regresión

El wrapper de smart terrain contiene una comprobación `wave_blocked()` para las oleadas vanilla moduladas. El temporizador automático utiliza `spawn_test_wave()` y está separado de esa espera. El jugador confirmó el funcionamiento general de F6; esta revisión queda como prevención para futuros cambios, no como pendiente de cierre.

## 2. Enemigos, mutantes y élites

- Las oleadas iniciales incluyen bandidos, zombis y mutantes pequeños.
- Desde niveles superiores aparecen mutantes fuertes y facciones más duras.
- `rl_wave_bandit` incorpora variantes veteranas y élite con mayor peso desde el nivel 10.
- Se añadieron perfiles `rl_enemy_*` y `rl_equip_*`, incluidos enemigos élite con estadísticas y equipo propio.
- Los marcadores de enemigos en el minimapa se agregan al spawnear y se retiran al morir.

## 3. Progresión de XP

### XP de la run

La curva implementada en `roguelike_progression.script` es lineal por tramos:

```text
nivel < 20:  20 * nivel
20–39:      400 + 26 * (nivel - 20)
40–49:      920 + 32 * (nivel - 40)
```

Los requisitos se duplicaron (x2) para hacer más difícil subir de nivel. Ejemplos: nivel 1 necesita 20 XP, nivel 10 necesita 200 XP y nivel 20 necesita 400 XP. El nivel máximo es 50 y cada nivel otorga un punto de mejora.

### XP de metagame

La curva de `roguelike_meta.script` es `50 * meta_nivel`. Con 50.000 XP totales, el personaje llega aproximadamente al nivel 45, con 500/2250 XP para el siguiente nivel.

## 4. Chips y looteo selectivo

- Daño de chips: T1 = 11.25%, T2 = 22.5%, T3 = 45%, T4 = 90%, T5 = 180%.
- Chips de distinto tier se suman linealmente: T5 + T4 = 270%.
- No se permite repetir el mismo tipo y tier en la misma arma; sí se permiten tiers distintos del mismo tipo.
- El botón **Loot matching / Lootear iguales** lootea objetos idénticos que ya existen en el inventario del actor.
- La comparación es por sección exacta: un chip T1 no coincide con uno T2.
- Las armas quedan excluidas del looteo selectivo; **Take All** no cambia.

## 5. Instalación y validación realizada

- Instalador ejecutado con el juego cerrado.
- 484 archivos instalados en `D:/Anomaly-1.5.3-Full.2/gamedata`.
- Comparación repo/instalación: 0 diferencias.
- `luaparser` y parseo XML superados en los archivos modificados.
- Los cambios permanecen sin commit.

## 6. Checklist de regresión para futuras fases

F6 ya fue verificada por el jugador. Estos puntos quedan como checklist para comprobar que los cambios de F7 no la rompan:

1. Comprobar que una oleada automática aparece después del intervalo, incluso si quedan enemigos vivos.
2. Probar F10 y el comando de consola sin errores.
3. Verificar que los mutantes aparecen en las oleadas correspondientes.
4. Probar guardar/cargar durante una oleada y durante el temporizador.
5. Confirmar que no hay pausa de oleadas por looteo.
6. Probar **Loot matching** con un chip T1 idéntico y comprobar que no lootea armas ni chips de otro tier.
7. Revisar `xray_gambo.log` sin errores de spawner, loot o UI.

---

## Próxima fase

Ver [FASE7_PLAN.md](FASE7_PLAN.md): minijefes que desbloquean zonas y puntos de comercio.

## Ampliaciones de enemigos (24-dic, release)

- **Enemigos élite con modificadores** (`roguelike_difficulty.script`):
  `try_make_elite` al spawnear (`elite_chance = 0.08` en `[enemy_chips]`, +0.10
  desde dificultad 4, tope 0.5). Modificadores: `blindado` (chip de armadura +
  reducción de daño), `rapido` (RPM x1.3) y `chips` (fuerza un chip en el arma).
- **Marcas en mapa/minimap**: spot de objeto por tipo con hint ("Elite
  blindado/rapido/con chips"); el tipo se persiste en el objeto de servidor
  (`roguelike_elite`) y se restaura al cargar/cambiar de nivel; se limpia al
  morir. El loot de élites tiene +25% de chance y difficulty +1.
- **Nerf de perros early**: `dog_attack_params_weak` mordida 0.24 -> 0.16 y
  salto 0.32 -> 0.22; `rl_wave_small_mutant` quita pseudodog y deja una entrada
  de perro (resto `flesh_weak`).
