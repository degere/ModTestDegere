# Compilar el motor (Windows)

El motor publicable del mod es **Modded Exes** (`themrdemonized/xray-monolith`),
clonado en `extern/xray-monolith` (rama `roguelike-chip-api` sobre la línea `main`).

## Compilar Modded Exes parcheado para Roguelike

```bat
python tools\apply_monolith_patch.py
tools\build_monolith.cmd
python tools\build_release_package.py
```

`build_monolith.cmd` compila `engine-vs2026.sln` en DX11 x64 (toolset v145) y usa
rutas relativas al script. La variable `VCVARS` puede definirse como variable de
entorno si Visual Studio está en otra ruta (por defecto busca VS 18 Insiders).
El resultado se guarda en `releases/` con sus instrucciones y SHA256 (el EXE y el
nombre del paquete se configuran con `--exe` y `--nombre`).

## Requisitos

- Visual Studio 2019/2022 **o** VS 18 con la carga "Desarrollo para escritorio con C++".
- `nuget.exe` (el motor usa `packages.config`; MSBuild `-restore` no basta).
- Git accesible desde `cmd`.

## Patch manual

```bat
git -C extern\xray-monolith apply ..\..\tools\anomaly_roguelike_engine.patch
```

## Ejecutarlo

El motor compilado **necesita los assets del juego** (Anomaly 1.5.3): coloca los
binarios junto a la instalación del juego y arranca `AnomalyDX11.exe` desde ahí.

## Cuándo tocar el motor

Solo para cosas que los scripts Lua no permiten: hooks de render, nuevas
exportaciones a Lua, física, red. Todo lo de lógica de roguelike vive en
`gamedata/scripts/`.

## OpenXRay (xray-16)

`extern/xray-16` se eliminó como submódulo el 24-dic-2026. Referencia externa:
https://github.com/OpenXRay/xray-16 . Los commits locales de su rama
`roguelike-chip-api` están respaldados en https://github.com/degere/xray-16 .
