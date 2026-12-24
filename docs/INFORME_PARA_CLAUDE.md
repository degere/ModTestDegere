# Informe de estado del proyecto para contraste con la guía de Claude

**Para:** Claude (autor de la guía "adaptar el mod Roguelike a Modded Exes", 24-dic-2026)
**De:** Victor Gamboa — repo `ModTestDegere` (dentro del contenedor `Mod-Roguelike-stalker`)
**Fecha:** 24 de diciembre de 2026
**Propósito:** presentar el estado real y verificado del repo para comparar contra la guía generada anteriormente y ajustar el plan.

---

## 1. Estructura del repo

- El repo raíz `Mod-Roguelike-stalker` es un **contenedor** (solo README + .gitignore).
- El mod vive en `ModTestDegere/`, que es un **repo git independiente**.
- release publicado: `releases/Anomaly-Roguelike-1.5.3.zip` y `standalone/Roguelike-Mod.zip`, ambos para **Anomaly 1.5.3** con engine parcheado.
- Docs `FASE1`–`FASE8` y `REVISION_COMPLETA.md` son **histórico** del mod sobre Anomaly.

## 2. Hallazgo clave sobre el motor

La carpeta `extern/xray-anomaly` **no es Anomaly**. Verificado con git:

- `git remote -v` → origen: `https://github.com/themrdemonized/xray-monolith.git` (**Modded Exes**).
- Clone **shallow** (4 commits), rama local `roguelike-chip-api`.
- Commits locales propios sobre upstream:

| Commit | Mensaje | Archivos tocados |
| --- | --- | --- | --- |
| `a7ac3eb` | feat(script): API nativa de stats de arma para mods (roguelike chips) | 4 (`Weapon.h`, `script_game_object*.cpp/h`, `script_game_object_inventory_owner.cpp`) |
| `3c50cc8` | feat(script): get/set_weapon_mag_size en bindings Lua | bindings Lua |
| `2e8a532` | fix: preparar engine Roguelike para release | 14 archivos, **incluido `src/xrEngine/xrEngine.vcxproj`** |

- El patch `tools/anomaly_roguelike_engine.patch` (16 archivos: 15 de `xrGame`/`xrServerEntities` + el `.vcxproj`) **ya está reflejado en esos commits locales**. No hace falta `git apply`.

## 3. Build y herramientas

- `tools/build_anomaly_final.cmd` compila `engine-vs2026.sln` en `extern/xray-anomaly/src`, config **DX11 x64**, toolset **v145**, con **VS 18 Insiders** (`C:\Program Files\Microsoft Visual Studio\18\Insiders\...`).
- `tools/vs/vs_buildtools.exe` y `tools/nuget/nuget.exe` ya están descargados.
- `License.txt` presente en el clone del motor.

## 4. Verificación de los "Hoy" de la Fase 4 de la guía

| Afirmación de la guía | Verificado en repo | ¿Coincide? |
| --- | --- |--- |
| `roguelike_campaign` tiene tabla `ZONES` fija con 7 minijefes | Sí: 7 zonas (Cordón, Basura, Bar, Military, Radar, Pripyat, Stancia) | ✅ |
| `roguelike_endgame` fija el jefe final en `l12_stancia_2` | Sí: `FINAL_LEVEL = "l12_stancia_2"`, `rl_final_boss_monolith` | ✅ |
| `roguelike_core` usa Park–Miller con **un solo estado global** | Sí: `rng_state` global único | ✅ |
| Semilla: la guía no menciona opciones ya existentes | **`seed_mode = random\|date\|fixed` y `fixed_seed` ya existen** en `roguelike_mod.ltx` [core] y en `roguelike_core` | ⚠️ la guía está desactualizada aquí |
| `roguelike_perks`: árbol común de run + uno por clase | Sí: perks con `kind = "run"` y `kind = "class"`, sin campo `branch` | ✅ |
| `roguelike_chips` admite hasta 10 chips | Sí: `MAX_CHIPS = 10` | ✅ |
| `roguelike_meta` guarda XP por clase en appdata | Sí: roster de 3 personajes (clases), archivo propio en appdata | ✅ |
| Muerte: reset a Cordon + cadáver recuperable (`roguelike_run`/`roguelike_corpse`) | Sí: reaparición en `l01_escape`, clonación a `inv_backpack`, borrado de saves (ironman) | ✅ |
| No existen `campaign_mode` ni `death_mode` | Confirmado: no aparecen en scripts ni configs | ✅ (las mejoras 1 y 7 siguen siendo nuevas) |

## 5. Plan de optimización: claims verificados

| Claim | Evidencia |
| --- | --- | --- |
| `debug = true` en releases | ✅ `[core] debug = true` en `roguelike_mod.ltx` |
| Diagnóstico de peso cada 5 s en `roguelike_perks` | ✅ línea ~515 (si perk de carga comprado) |
| Sync de armas cada 1 s en perks | ✅ línea ~521 |
| `roguelike_highlight` usa `level.iterate_nearest` | ✅ línea 147 |
| Varios scripts enganchados a `actor_on_update` | ✅ 9 scripts `roguelike*.script` |

## 6. Discrepancias encontradas (para que Claude las revise)

1. **El port a Modded Exes ya está adelantado**: el clone local ya es de xray-monolith y el parche ya está aplicado como commits nativos (incl. el `.vcxproj` que la guía decía excluir).
2. **La guía asume punto de partida Anomaly** (`extern/xray-anomaly` como clone de Anomaly 1.5.3), pero en realidad es un clone de xray-monolith con nombre engañoso.
3. **`seed_mode`/`fixed_seed` ya existen**; la guía los presenta como trabajo nuevo (mejora 2).
4. **El metagame XP por clase ya existe** en `roguelike_meta`; la guía lo reconoce, pero la mejora 5 (alijo) parte de eso.
5. **El release público es para Anomaly 1.5.3**; no hay docs que verifiquen Modded Exes + mod en juego. La transición de docs/tools/standalone al nuevo destino está pendiente.
6. **Nombres engañosos**: `extern/xray-anomaly`, `tools/build_anomaly_*`, `apply_anomaly_engine_patch.py` apuntan en realidad a xray-monolith.
7. **El submódulo `extern/xray-16` (OpenXRay) no participa del build activo**; su rol es ambiguo.

## 7. Preguntas para Claude

1. ¿Confirma que el destino es **Modded Exes (xray-monolith)** y que el release de Anomaly 1.5.3 queda como histórico?
2. ¿Recomienda renombrar `extern/xray-anomaly` → `extern/xray-monolith` y los tools `build_anomaly_*`?
3. ¿Qué hacer con `extern/xray-16` (OpenXRay)? ¿Se elimina o se documenta como referencia?
4. ¿Cuál es el orden recomendado de las mejoras de la Fase 4 una vez validado el port?
5. ¿Hay algún paso de las Fases 1–3 de la guía que debamos repetir aunque el parche ya esté aplicado como commits?

## 8. Evidencia reproducible

Comandos usados para verificar (ejecutar desde `ModTestDegere/`):

```bash
cd extern/xray-anomaly && git remote -v && git log --oneline
cd extern/xray-anomaly && git show --stat a7ac3eb && git show --stat 2e8a532
grep -n "seed_mode\|fixed_seed" gamedata/configs/mods/roguelike_mod.ltx
grep -n "MAX_CHIPS" gamedata/scripts/roguelike_chips.script
grep -n "FINAL_LEVEL" gamedata/scripts/roguelike_endgame.script
grep -rn "campaign_mode\|death_mode" gamedata/scripts gamedata/configs
```
