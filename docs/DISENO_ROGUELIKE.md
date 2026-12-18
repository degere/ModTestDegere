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

Cuatro pilares:

1. **Combate con progresión**: XP → nivel → puntos → stats/perks.
2. **Personajes con memoria**: varios personajes, cada uno con su propio árbol
   de perks único que **persiste entre runs** (progresión metagame).
3. **Loot con suerte sembrada**: el PRNG de la run decide qué suelta cada
   enemigo (reproducible, sin depender del reloj).
4. **Armas con más profundidad**: sistema de mejoras ampliado sobre las armas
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

### 3.1 Ámbito y campaña hacia Chernóbil

- La run empieza en los **Pantanos**, cerca de la base de Clear Sky.
- El combate es **continuo por el mapa**: más enemigos apareciendo por la
  Zona, con la mezcla de facciones escalando según el nivel del jugador.
- El objetivo a largo plazo es **avanzar territorio hasta Chernóbil**, donde
  espera el final del modo:
  - una **horda grande de enemigos del monolito**;
  - un **"super enemigo" (jefe final)**: un personaje con mucha más vida y
    resistencia que un enemigo normal (usa un NPC vanilla potenciado, sin
    modelos nuevos).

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

### 5.3 Sistema mixto: puntos de run y árbol metagame

El sistema de perks tiene **dos capas**:

**Capa 1 — puntos de run (dentro de la partida).** Cada nivel otorga 1 punto
que se reparte libremente entre resistencias, huecos de artefacto y perks de
combate. Estos perks se **pierden al morir**: pertenecen a la run.

**Capa 2 — árbol metagame del personaje (entre partidas).** Cada **personaje**
del roster tiene un árbol propio que se alimenta de la **XP total acumulada en
todas sus runs** (incluidas las muertes). Ese árbol desbloquea **perks únicos
permanentes** con los que el personaje empieza cada run nueva. Cada personaje
tiene una especialización distinta, por ejemplo:

| Personaje | Especialización   | Perk único de ejemplo                      |
|-----------|-------------------|--------------------------------------------|
| "El Pistolero" | Pistolas     | Empieza con pistola mejorada y +15% daño   |
| "El Cazador"   | Escopetas    | Empieza con escopeta y dispersión reducida |
| "El Fusilero"  | Rifles       | Empieza con rifle y +precisión             |

- El roster y sus árboles **viven fuera de los guardados** (persisten aunque
  se borre la partida): es la progresión incremental del modo.
- Empezar una run permite elegir personaje del roster; crear personaje nuevo
  es gratis. *(Propuesta)* v1 lanza con 3 personajes (escopeta, pistola,
  rifle) y árboles sencillos — "algo no tan complicado", ampliable después.
- Implementación de la persistencia metagame: fichero de settings en
  `$app_data_root$` (la misma vía que usa MCM para su configuración); se
  valida el mecanismo exacto durante F1.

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

Al morir el jugador:

1. Sube su **contador de intentos** de la run (ya implementado).
2. El personaje **gana XP metagame** por todo lo conseguido en la run
   (enemigos, niveles, distancia hacia Chernóbil): nada de lo vivido se
   pierde del todo.
3. La run termina: nivel, equipo y puntos de run se reinician.
4. Con la XP acumulada, el jugador puede **desbloquear perks únicos en el
   árbol de su personaje** y empezar una run nueva partiendo con ellos
   (mejor arma inicial, stats base, etc.).

Este bucle "muero → mi personaje mejora → la siguiente run empieza más
fuerte" es el corazón incremental del mod. La dificultad de los enemigos
reinicia con la run; el progreso del personaje no.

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

Además, fuera de los guardados (persistencia metagame entre runs):

```lua
-- fichero de personaje(s) en $app_data_root$ (mecanismo tipo MCM)
roguelike_meta = {
    version     = 1,
    active_char = "pistolero",
    characters  = {
        pistolero = { xp_total = 4500, perks = { pistol_master = 2 }, ... },
        cazador   = { xp_total = 1200, perks = {}, ... },
        fusilero  = { xp_total = 0,    perks = {}, ... },
    },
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
| `roguelike_meta.script`       | Roster de personajes, XP metagame, árboles        | planeado |
| `roguelike_loot.script`       | Tablas de loot y drops al morir enemigos          | planeado |
| `roguelike_spawner.script`    | Población continua y escalado de facciones        | planeado |
| `roguelike_weapons.script`    | Partes de mejora ampliadas y aplicación de stats  | planeado |
| `roguelike_perks.script`      | Perks de run y perks únicos metagame              | planeado |
| `roguelike_boss.script`       | Horda final de Chernóbil y jefe                   | planeado |
| `roguelike_ui.script`         | Panel de personaje / nivel (y MCM si procede)     | planeado |

Configs nuevos: `configs/roguelike/loot.ltx`, `progression.ltx`,
`weapons_parts.ltx` (todo editable sin recompilar). Textos en
`configs/text/{eng,spa}/string_roguelike.xml`.

---

## 10. Decisiones ya tomadas

1. **Muerte**: roguelite — la run se pierde, pero el personaje gana XP
   metagame y desbloquea perks únicos permanentes (§5.3, §7).
2. **Perks**: sistema mixto — puntos de run para stats/resistencias + árbol
   metagame por personaje alimentado por XP total acumulada (§5.3).
3. **Combate**: población continua por el mapa; la campaña avanza hacia
   Chernóbil con horda de monolito y jefe final (§3.1).

## 10.bis Decisiones abiertas (para resolver con el jugador)

1. **Roster inicial**: ¿3 personajes (pistola / escopeta / rifle) para v1, o
   quieres más clases desde el principio?
2. **Acceso a Chernóbil**: ¿el mapa completo está disponible desde el inicio
   (con enemigos acordes a tu nivel en cada zona), o hay que "ganarse" el
   avance (ej. level gates o distancias crecientes)?
3. **Jefe final**: ¿un NPC vanilla único potenciado (ej. un monolito experto
   con ropa de élite) o una figura con nombre propio y mecánica especial?
4. **Mejoras de arma**: ¿conviven con los árboles de mejora vanilla de
   Anomaly o los sustituyen dentro del modo?

---

## 11. Roadmap

- **F0 — Esqueleto** *(completado)*: PRNG con semilla, callbacks verificados
  contra la API de Anomaly 1.5.3, persistencia m_data, instalador.
- **F1 — Modo y progresión**: casilla "Modo Roguelike" en nueva partida, XP y
  niveles 1–50, puntos, panel básico de personaje.
- **F2 — Metagame**: roster de personajes, XP total, árbol de perks únicos,
  persistencia entre runs.
- **F3 — Loot**: tablas de loot y drops por muerte de enemigo.
- **F4 — Perks y resistencias**: efectos reales sobre el combate (capa 1).
- **F5 — Armas**: partes de mejora ampliadas.
- **F6 — Spawner**: población continua y escalado de facciones.
- **F7 — Endgame**: campaña a Chernóbil, horda de monolito y jefe.
- **F8 — Pulido**: balance, UI final, empaquetado como addon instalable.
