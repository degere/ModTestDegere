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
- [x] Compilación limpia (24-dic): `roguelike-chip-api` compiló con **EXIT=0, 0 errores**,
  EXE generado en `_build/_game/bin_dbg/AnomalyDX11.exe`. Se compiló con MSBuild
  directo (mismos parámetros que `build_monolith.cmd`) porque el shell de esta
  sesión no ejecuta `.cmd` con VCVARS; en Windows real el script funciona.

### Fase 2 — actualizar la base de Modded Exes
- [x] Rama `roguelike-main` creada sobre `upstream/main` (`1ff278a7`) y cherry-pick de
  los 3 commits **sin conflictos**: `e93042fa`, `d31b7eef`, `8f2e66d7`.
  Publicada en el fork `degere/xray-monolith`.
- [x] `.vcxproj` resuelto a favor de upstream (diff vacío; `/LTCG:INCREMENTAL` se conserva).
- [x] Compilación DX11 x64 de `roguelike-main`: **EXIT=0, 0 errores** (24-dic);
  EXE de 35 MB generado en `_build/_game/bin_dbg/`.
- [ ] Verificación en juego (requiere despliegue en la instalación de Anomaly).
- Nota: no se hizo un build baseline separado de upstream limpio; los cherry-picks
  fueron limpios y el toolchain ya está validado. Si el build falla, se comparará
  contra upstream.

### Fase 3 — adaptar y probar el mod
- **Hallazgo (24-dic):** el `gamedata/scripts` del repo de Modded Exes tiene 72
  scripts/lua y **ninguno coincide por nombre** con los scripts del mod; además
  ningún script de Modded Exes referencia `pda.script`, `ui_inventory.script`,
  `level_input.script` o `ui_new_game`. No hay colisiones directas por nombre;
  la fusión solo será necesaria si las pruebas en juego muestran conflictos.
- [x] Despliegue (24-dic, autorizado por el usuario): EXE nuevo en
  `D:\Anomaly-1.5.3-Full.2\bin\AnomalyDX11.exe`; EXE anterior guardado como
  `.pre-modded-exes-20261224` y bin completo en `backups/2026-12-24/`;
  `install.ps1` instaló **506 archivos** con backup en `.roguelike_backup`.
- [x] Fix despliegue (24-dic): el EXE de Modded Exes requiere las DLLs de NVIDIA
  Streamline (`sl.*.dll`, `nvngx_dlss.dll`); se copiaron del build a `bin/` del
  juego tras el error "no se encontró sl.interposer.dll". `build_release_package.py`
  ahora incluye estas DLLs en el paquete.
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

1. ✅ Build de `roguelike-main` verificado (EXIT=0) y desplegado en
   `D:\Anomaly-1.5.3-Full.2` con backups.
2. **El usuario ejecuta el checklist de la Fase 3 en juego** y reporta resultados
   (logs en `appdata/logs` y `users/roguelike.log`; `debug = true` sigue activo a
   propósito para las pruebas).
3. Corregir lo que falle, `debug = false` en release y empaquetar el release de
   Modded Exes.
4. Mejoras de la Fase 4 (orden 1→7), una por rama.

### Progreso Fase 4
- **F4.1 Modo corto:** implementado y desplegado. Incluye selector en el menú de
  nuevo juego (junto al desplegable de clases): "Modo de campaña" con
  `Modo normal` / `Modo corto`, guardado en `character_creation` y leído por
  `roguelike_run.read_mode()` al crear la run. LTX `[core] campaign_mode` sigue
  como valor por defecto si el menú no escribe selección.

## 6. Release (24-dic, segunda mitad)

- `debug = false` en `[core]` de `roguelike_mod.ltx` (release).
- Paquete generado con `tools/build_release_package.py`:
  `releases/Anomaly-Roguelike-1.5.3.zip` (+ `.sha256`), con el EXE de
  `roguelike-main` (SetMaxHealth/GetMaxHealth), DLLs de runtime, gamedata
  completa, instalador y README (`docs/INSTALACION.md` con créditos a la
  comunidad).
- Checklist final pendiente de verificación en juego por el jugador: 3 clases y
  kit, niveles/perks (compra y persistencia de clase), chips (instalación,
  penalties y barras netas), guardar/cargar (incluida la restauración de
  élites), muerte/borrado de saves con resumen al morir, minijefes/zonas,
  oleadas early balanceadas (nerf de perros) y log sin errores Lua.
- Ajustes post-release: el engine fuerza `backpack_avaliable = true` en
  `CCustomOutfit` (todas las armaduras permiten mochila) y el taller de
  mejoras vanilla cobra solo dinero, sin kits/partes (chips intactos).
  Patch del engine regenerado y validado (`PATCH_APPLIES_OK`).
