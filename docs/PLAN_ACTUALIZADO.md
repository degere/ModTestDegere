# Plan actualizado — alineado con la guía v2 de Claude

**Fecha:** 24 de diciembre de 2026
**Base:** guía "adaptar el mod Roguelike a Modded Exes" **v2** (recibida en chat),
que incorpora los hallazgos de `INFORME_PARA_CLAUDE.md`. Este documento reemplaza al
plan anterior; el cotejo detallado sigue en `INFORME_PARA_CLAUDE.md`.

---

## 1. Qué cambió de la guía v1 a la v2

| Aspecto | v1 | v2 |
| --- | --- | --- |
| Punto de partida | Asumía port pendiente desde Anomaly | Reconoce que el port ya está adelantado (clone de monolith + 3 commits locales) |
| Fase 0 | "Preparar" (instalar VS, copias) | "Asegurar lo que ya tienes": subir commits a fork, `fetch --unshallow`, anotar base upstream, respaldar EXE, check patch vs commits |
| Fase 1 | Compilar Modded Exes limpio | **Nueva:** ordenar nombres y tools (renombrar carpeta y scripts, quitar rutas fijas, resolver `xray-16`) |
| Fase 2 | Aplicar el parche excluyendo `.vcxproj` | Actualizar la base: compilar upstream limpio, rebase/cherry-pick de los 3 commits, resolver `.vcxproj` a favor de upstream |
| Fase 3 | Adaptar y probar el mod | Ídem + revisar contenido del ZIP publicado y `debug = false` en release |
| Mejora 2 (semilla) | Presentaba `seed_mode` como trabajo nuevo | Reconoce que `seed_mode`/`fixed_seed` ya existen; el trabajo nuevo son flujos separados y variantes |
| Optimización | Base = motor actual | La base nueva (Modded Exes MT) podría aportar rendimiento; falta medir |

## 2. Verificación de las afirmaciones nuevas de la v2

| Afirmación | Resultado |
| --- | --- |
| Commit upstream `1ff278a` (21-dic) | ✅ Verificado: `refs/heads/main` de xray-monolith = `1ff278a7e097b58554fd01335a0cfd336c342029` |
| Existe rama `main-legacy` | ✅ Verificado: `main-legacy` = `6718f6d7` (= `dev-legacy`) |
| Rama base del clone local `all-in-one-vs2022-wpo` | ⚠️ **Ya no existe en upstream** (0 coincidencias en los 24 heads remotos). Afecta al `git fetch --unshallow`: la referencia remota ya no está; la base se recupera del boundary del clone superficial. |
| "La rama principal ya es la versión MT" | ⚠️ Plausible (existen `main` y `main-legacy`), pero no hay rama llamada `MT`; solo `SSS24-MT` y `dev-mt-render-oxr-port`. No verificable por nombre. |
| `build_release_package.py` tiene rutas fijas | ✅ Confirmado: apunta a `extern/xray-anomaly/_build/_game/bin_dbg/AnomalyDX11.exe` y a nombres `Anomaly-Roguelike-1.5.3` |
| `.gitignore` cubre el motor | ✅ Contiene `extern/xray-anomaly/`; al renombrar a `xray-monolith` hay que actualizar la entrada |
| `extern/xray-16` "si nada lo usa" | ⚠️ **Sí está referenciado**: `tools/build_engine.cmd`, `docs/BUILD_ENGINE.md`, `docs/ARQUITECTURA.md`, `.gitmodules`. La condición de la guía no se cumple tal cual: eliminar implica también `build_engine.cmd` y esos docs. |
| Los 3 commits del parche existen | ✅ En el clone local (`a7ac3eb`, `3c50cc8`, `2e8a532`), **solo en local** (el repo del mod tiene origin `degere/ModTestDegere`, pero el motor es un clone aparte y gitignored) |

## 3. Fases de la guía v2: estado y notas

### Fase 0 — asegurar lo que ya tienes (PRIORIDAD ALTA)
- [x] **Subir los 3 commits del motor a un fork en GitHub.** ✅ Hecho (24-dic):
  fork `degere/xray-monolith` creado y rama `roguelike-chip-api` publicada
  (head `2e8a532`; verificar: https://github.com/degere/xray-monolith/tree/roguelike-chip-api).
- [x] Historial completo (24-dic): `fetch --unshallow` desde el fork `degere/xray-monolith`
  (la rama remota original `all-in-one-vs2022-wpo` ya no existe en upstream);
  `is-shallow-repository = false`. Remote `fork` agregado al clone.
- [x] Anotado (24-dic): la base `3785504c` (`.coderabbit.yaml`) es ancestro de
  `upstream/main` y `git log upstream/main..roguelike-chip-api` lista **exactamente los
  3 commits** → la rama está sobre la **línea `main` (MT)**, no sobre `main-legacy`.
  `main` actual = `1ff278a7` (21-dic).
- [x] Respaldo (24-dic) en `backups/2026-12-24/`: `AnomalyDX11.exe` + `.pdb`,\n  `Anomaly-Roguelike-1.5.3.zip` (+ `.sha256`) y `Roguelike-Mod.zip`.\n- [x] Cotejo (24-dic): `tools/anomaly_roguelike_engine.patch` es **idéntico** al diff\n  `3785504c..roguelike-chip-api` (509 líneas, sin diferencias de contenido).\n  No se regenera.

### Fase 1 — ordenar nombres y herramientas
- [x] Carpeta renombrada a `extern/xray-monolith` + `.gitignore` actualizado (24-dic).
- [x] Tools renombrados con `git mv`: `build_monolith.cmd` y `apply_monolith_patch.py`.
- [x] Rutas actualizadas (24-dic): `build_monolith.cmd` usa rutas relativas al
  script (`VCVARS` configurable por entorno); `build_release_package.py` acepta
  `--exe` y `--nombre` (sin rutas fijas); docs `ARQUITECTURA`, `BUILD_ENGINE` y
  `INSTALACION` actualizadas.
- [x] `extern/xray-16` resuelto (24-dic): commits locales respaldados en el fork
  `degere/xray-16` (rama `roguelike-chip-api`, head `e9a3484`); submódulo,
  `build_engine.cmd` y refs en docs/README/.gitignore eliminados.
- [ ] Compilación limpia. **Listo cuando:** un clon nuevo compila siguiendo solo la documentación.

### Fase 2 — actualizar la base de Modded Exes
- [ ] Compilar upstream actual (`main` = `1ff278a`) sin cambios y verificar que Anomaly inicia.
- [ ] Rama nueva + rebase/cherry-pick de los 3 commits.
- [ ] Resolver `.vcxproj` a favor de upstream; retry `/LTCG` solo si el enlazado falla.
- [ ] Compilar DX11 x64 y anotar commit base. **Listo cuando:** compila, arranca y conserva las funciones Lua.

### Fase 3 — adaptar y probar el mod
- [ ] Comparar `gamedata` con el de Modded Exes (`pda.script`, `ui_inventory.script`, `level_input.script`, XML de UI); fusionar desde el de Modded Exes.
- [ ] Revisar el ZIP publicado: el EXE de Modded Exes necesita su propia carpeta `gamedata`.
- [ ] `debug = false` en release (hoy `[core] debug = true`).
- [ ] Checklist de partida: 3 clases, niveles/perks, chips, guardar/cargar, muerte/borrado de saves, minijefe/zonas, log sin errores Lua.

### Fase 4 — mejoras (orden de la guía v2, sin cambios)
1. Modo corto · 2. Variedad con semilla (flujos separados; `seed_mode` ya existe) ·
3. Ramas de perks · 4. Chips con desventaja · 5. Base entre runs (alijo) ·
6. Reputación de facciones · 7. Muerte no Ironman.

### Optimización
Línea base con 3 escenas repetibles → scripts (debug, diag de peso 5 s, HUD, sync 1 s,
`iterate_nearest`, temporizador central) → carga de juego → motor solo con evidencia del profiler.

## 4. Decisiones

**Resueltas por la guía v2:**
- Destino = Modded Exes (xray-monolith); el release de Anomaly 1.5.3 sigue vigente hasta que un build nuevo pase las pruebas.
- Renombrado de carpeta y tools: aprobado (Fase 1).
- `seed_mode` ya existe: no repetirlo.
- Orden de mejoras 1→7: confirmado.

**También resueltas con el usuario (24-dic):**
- `extern/xray-16`: commits respaldados en `degere/xray-16` (rama `roguelike-chip-api`);
  submódulo y `build_engine.cmd` eliminados.
- Commits del motor subidos al fork `degere/xray-monolith` (rama `roguelike-chip-api`).

**Abiertas:** ninguna de las decisiones anteriores queda pendiente.

## 5. Próximo paso propuesto

Empezar por la **Fase 0**: primero el respaldo local (copia del EXE publicado) y la
verificación patch vs commits; luego el push del fork (requiere autorización) y el
`fetch --unshallow`. Después la Fase 1 (renombres, reversibles y locales).
