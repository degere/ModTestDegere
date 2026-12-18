# Modo Roguelike — Documento de diseño

**Mod:** ModTestDegere · **Plataforma:** S.T.A.L.K.E.R. Anomaly 1.5.3
**Estado del documento:** borrador v1 — pendiente de validación del jugador.

---

## 1. Visión general

Un **modo de juego roguelike incremental** para Anomaly, seleccionable como un
modo más en la pantalla de nueva partida. El jugador empieza desarmado y con
poco equipo en los alrededores de la base de Clear Sky (los Pantanos), donde
conviven **zombis, bandidos y monolito**. Eliminar enemigos da experiencia;
subir de nivel (1–50) da puntos para **resistencias**, **huecos de artefacto**
y **perks** de especialización con armas. Todo enemigo puede soltar **loot**
(partes de armas, armas especiales). Las armas admiten más modificaciones que
en el juego base (cadencia, precisión, daño…), reutilizando texturas e iconos
del juego original.

Tres pilares:

1. **Combate con progresión**: XP → nivel → puntos → stats/perks.
2. **Loot con suerte sembrada**: el PRNG de la run decide qué suelta cada
   enemigo (reproducible, sin depender del reloj).
3. **Armas con más profundidad**: sistema de mejoras ampliado sobre las armas
   base, sin necesidad de assets nuevos.

---

## 2. Selección de modo

- En la pantalla de **nueva partida** de Anomaly aparece una casilla
  **"Modo Roguelike"** junto a los modos existentes.
- La elección se guarda en el estado persistente de la run
  (`m_data.roguelike.mode = "roguelike"`): los saves saben en qué modo están.
- Sin el modo activo, el juego funciona exactamente igual que Anomaly vanilla
  (el mod es inerte).
- Implementación: parche del UI de nueva partida (`ui_new_game`) + registro
  del modo; se valida contra los scripts desempaquetados de Anomaly.

---

## 3. El mundo y los enemigos

### 3.1 Ámbito

- La run empieza en los **Pantanos**, cerca de la base de Clear Sky.
- Zona inicial de combate: alrededores de la base, con presencia escalonada de
  bandidos (primeros niveles), zombis (media) y monolito (niveles altos).
- *(Propuesta, pendiente de confirmar)* El modo se desarrolla **solo en los
  Pantanos** como arena expandida; la facción dominante y su fuerza escalan con
  el nivel del jugador. Abrir el resto de la Zona se decide más adelante.

### 3.2 Facciones y curva de aparición

| Nivel jugador | Mezcla aproximada               | Equipo típico                     |
|---------------|---------------------------------|-----------------------------------|
| 1–10          | Bandidos                        | Pistolas, escopetas podridas, poco |
| 8–25          | Bandidos + zombis               | SMG, escopetas, algunas mejoras   |
| 20–40         | Zombis + avanzadillas monolito  | Rifles de asalto, artefactos      |
| 35–50         | Monolito (élite)                | Equipamiento de élite, loot raro  |

- El spawner usa **smart terrains existentes** de los Pantanos y crea
  poblaciones por oleadas; la mezcla se calcula con el PRNG de la run.
- Los enemigos usan configs vanilla (sin NPCs nuevos): el mod cambia *quién
  aparece, con qué y con qué loot*, no sus modelos.

---

## 4. Sistema de loot

- **Todos los enemigos tienen probabilidad de soltar loot** al morir
  (en su cuerpo, como objetos normales del inventario).
- Tablas de loot por facción y por "tier" de nivel del enemigo:

| Tipo de loot                | Fuente principal        | Rareza |
|-----------------------------|-------------------------|--------|
| Munición y consumibles      | todos                   | común  |
| Partes de armas (mejoras)   | bandidos, zombis        | común/rara |
| Armas modificadas           | élites bandidas         | rara   |
| Armas especiales            | monolito                | épica  |
| Artefactos                  | élites y jefes de oleada| épica  |

- El drop lo decide el **PRNG de la run** (semilla reproducible, ya
  implementado en `roguelike_core`): dos runs con la misma semilla y las
  mismas acciones reciben el mismo loot.
- Las probabilidades se definen en LTX editable
  (`configs/mods/roguelike_mod.ltx` o LTX propio de loot), para poder ajustar
  el balance sin tocar código.

---

## 5. Progresión del personaje

### 5.1 Experiencia y niveles

- **Nivel máximo: 50.**
- XP por eliminar enemigos (según facción y tier); posible bonus por
  headshots y por sobrevivir oleadas.
- Curva propuesta: `xp(nivel) = 100 · nivel^1.5` (ajustable en LTX).
  Nivel 50 ≈ 17.500 kills equivalentes de bajo nivel; el peso de enemigos
  altos reduce el grind real.
- Al subir de nivel: mensaje en pantalla y **1 punto de mejora**.

### 5.2 Puntos de mejora (1 por nivel)

Cada punto se gasta en una de estas ramas:

| Rama             | Efecto por punto                                   | Máx. |
|------------------|----------------------------------------------------|------|
| **Resistencias** | +X% a una resistencia (bala, rasguño, quemadura, química, electricidad, radiación, psíquica, golpe) | 10 por resistencia |
| **Huecos de artefacto** | +1 hueco de artefacto equipable             | 3 huecos extra |

- *(Propuesta)* Las resistencias se aplican como mitigación de daño real vía
  interceptación del hit sobre el actor; los huecos extra se materializan como
  "artefactos pasivos" que el jugador equipa (mecánica vanilla compatible).

### 5.3 Perks (especialización con armas)

- Se **desbloquean por umbrales de nivel** (ej. niveles 5/10/15/20/25) o con
  puntos dedicados — pendiente de decidir (ver §10).
- Un perk sube la **especialidad** con una clase de arma:

| Perk (ejemplos)            | Clase        | Efecto                          |
|----------------------------|--------------|---------------------------------|
| "Gatillo fácil"            | Pistolas     | + daño y cadencia               |
| "Escopetero"               | Escopetas    | + daño, menos dispersión        |
| "Ráfaga controlada"        | Subfusiles   | + precisión y control de retroceso |
| "Tirador"                  | Rifles       | + daño y precisión              |
| "Francotirador"            | Sniper       | + daño, menos oscilación        |
| "Demolidor"                | Lanzagranadas/explosivos | + daño de explosión |

- Cada perk tiene varios rangos (ej. 3), con efecto acumulativo.
- *(Propuesta)* Los perks se muestran en el **nombre/descripción** del perk y
  en un panel de personaje; sin texturas nuevas — se usan iconos base.

---

## 6. Modificaciones de armas ampliadas

- Las armas del juego base admiten **más partes de mejora que en vanilla**,
  en categorías nuevas además de las existentes:

| Categoría de parte | Efecto típico                            |
|--------------------|------------------------------------------|
| Cadencia           | + cadencia de disparo                    |
| Precisión          | − dispersión, menos retroceso            |
| Daño               | + daño por disparo                       |
| Fiabilidad         | − desgaste por uso, menos atascos        |
| Carga/ergonomía    | − peso, + velocidad de puntería          |

- **Sin assets nuevos**: las partes reutilizan iconos y texturas base del
  juego (misma estética que las mejoras vanilla de Anomaly).
- La parte equipada se indica en el arma: el nombre muestra el modificador
  (ej. "AKM [Precisión+2]") y la descripción detalla el efecto.
- Las partes son **objetos del inventario** (se pueden encontrar como loot,
  §4, e intercambiar); se instalan sobre el arma desde el inventario.
- Implementación: secciones LTX nuevas derivadas de armas base + lógica de
  aplicación de stats; se valida el tope real de modificación por arma contra
  el sistema vanilla de Anomaly (upgrades de árboles) para decidir si el sistema
  ampliado convive con los árboles vanilla o los sustituye en este modo.

---

## 7. Muerte y final de run

- Al morir el jugador sube su **contador de intentos** (ya implementado).
- *(Decisión pendiente — la más importante del diseño, ver §10)*:
  - **Opción A — roguelike puro:** muerte definitiva → se borra el guardado y
    se empieza de nivel 1 con nueva semilla.
  - **Opción B — incremental/roguelite:** la muerte mantiene perks y parte del
    progreso metagame; el nivel actual y el equipo se reinician.
  - **Opción C — configurable** (elegido por defecto en v1 si no hay
    preferencia).

---

## 8. Persistencia (esquema)

Estado de la run en `m_data.roguelike` (serializado por Marshal; ya operativo):

```lua
m_data.roguelike = {
    version   = 1,
    seed      = 12345,        -- semilla de la run (PRNG reproducible)
    attempt   = 2,            -- número de intento
    active    = true,
    mode      = "roguelike",  -- modo elegido en nueva partida
    level     = 7,            -- nivel del personaje (1..50)
    xp        = 1340,
    points    = 2,            -- puntos de mejora sin gastar
    resist    = { bullet = 2, burn = 0, ... },
    art_slots = 1,            -- huecos extra de artefacto comprados
    perks     = { pistol = 1, shotgun = 0, ... },
    modifiers = {},           -- modificadores activos de la run
}
```

Reglas: solo tipos serializables (números, strings, booleanas, tablas);
siempre con valores por defecto al cargar (`or`), para tolerar guardados
antiguos y actualizaciones del mod.

---

## 9. Arquitectura (scripts)

| Script                        | Responsabilidad                                   | Estado |
|-------------------------------|---------------------------------------------------|--------|
| `roguelike_core.script`       | PRNG con semilla, config LTX, logging             | ✅ hecho |
| `roguelike_bootstrap.script`  | Registro de callbacks (patrón on_game_start)      | ✅ hecho |
| `roguelike_run.script`        | Ciclo de run, muerte, persistencia m_data         | ✅ hecho |
| `roguelike_progression.script`| XP, niveles, puntos, resistencias, slots          | planeado |
| `roguelike_loot.script`       | Tablas de loot y drops al morir enemigos          | planeado |
| `roguelike_spawner.script`    | Oleadas y mezcla de facciones en los Pantanos     | planeado |
| `roguelike_weapons.script`    | Partes de mejora ampliadas y aplicación de stats  | planeado |
| `roguelike_perks.script`      | Perks de especialización con armas                | planeado |
| `roguelike_ui.script`         | Panel de personaje / nivel (y MCM si procede)     | planeado |

Configs nuevos: `configs/roguelike/loot.ltx`, `progression.ltx`,
`weapons_parts.ltx` (todo editable sin recompilar). Textos en
`configs/text/{eng,spa}/string_roguelike.xml`.

---

## 10. Decisiones abiertas (para resolver con el jugador)

1. **Muerte** (§7): ¿A (puro), B (incremental) o C (configurable)?
2. **Perks**: ¿desbloqueo automático por nivel o se compran con puntos
   también? ¿Se puede subir un mismo perk varias veces?
3. **Pantanos como arena única** o expansión posterior al resto de la Zona.
4. **Curva de dificultad**: ¿oleadas explícitas (tipo defensa) o aparición
   continua por el mapa?
5. **Mejoras de arma**: ¿conviven con los árboles de mejora vanilla de
   Anomaly o los sustituyen dentro del modo?

---

## 11. Roadmap

- **F0 — Esqueleto** *(completado)*: PRNG con semilla, callbacks verificados
  contra la API de Anomaly 1.5.3, persistencia m_data, instalador.
- **F1 — Modo y progresión**: casilla "Modo Roguelike" en nueva partida, XP y
  niveles 1–50, puntos, panel básico de personaje.
- **F2 — Loot**: tablas de loot y drops por muerte de enemigo.
- **F3 — Perks y resistencias**: efectos reales sobre el combate.
- **F4 — Armas**: partes de mejora ampliadas.
- **F5 — Spawner**: oleadas/facciones en los Pantanos.
- **F6 — Pulido**: balance, UI final, empaquetado como addon instalable.
