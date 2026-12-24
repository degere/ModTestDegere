# Compilar el motor (Windows)

El submódulo `extern/xray-16` se compila con Visual Studio (solo MSVC;
CMake está soportado oficialmente para Linux).

**Estado de verificación en esta máquina (VS 18 Insiders, toolset 14.52/v145):**
`xrCore.dll` compila en Release x64 ✓ (ver abajo los ajustes necesarios).
El build completo de la solución es cuestión de tiempo y disco (~27 GB libres, ajustado).

## Requisitos

- Visual Studio 2019/2022 **o** VS 18 con la carga "Desarrollo para escritorio con C++".
- `nuget.exe` (el motor usa `packages.config`; MSBuild `-restore` no basta).
  Si no está en PATH, se descarga a `%USERPROFILE%\bin\nuget.exe`.
- Git accesible desde `cmd` (`C:\Program Files\Git\cmd` en PATH del sistema).
- `Externals/` del submódulo ya descargados. Para actualizarlos:
  `git -C extern/xray-16 submodule update --init --recursive`.

## Camino corto (script probado)

```bat
tools\build_engine.cmd xrCore Release x64      :: un proyecto
tools\build_engine.cmd engine.sln Release x64  :: solución completa (largo)
```

## Lo que hay que saber (ajustes descubiertos al verificar)

1. **NuGet**: los proyectos usan `packages.config` (SDL2 redist, etc.).
   `nuget restore src\engine.sln -PackagesDirectory src\packages`.
2. **Toolset**: los .vcxproj declaran `v143` (VS 2022). Con VS 18 hay que
   sobrescribir: `-p:PlatformToolset=v145`. Con VS 2022 no hace falta.
3. **Bug del pre-build**: el `PreBuildEvent` de `xrCore.vcxproj` ejecuta
   `call .GitInfo.cmd`, y `cmd` no resuelve nombres de fichero que empiezan
   por punto → falla siempre. Solución sin tocar el submódulo:
   `-p:PreBuildEventUseInBuild=false` (solo pierde el commit incrustado).
4. **Entorno**: compilar desde un shell con `vcvars64.bat` cargado
   (`tools\build_engine.cmd` ya lo hace), no desde Git Bash directamente.

## Compilación manual (Visual Studio / línea de comandos)

```bat
call "C:\...\VC\Auxiliary\Build\vcvars64.bat"
cd extern\xray-16\src
nuget restore engine.sln -PackagesDirectory packages
MSBuild.exe engine.sln -p:Configuration=Release -p:Platform=x64 ^
    -p:PlatformToolset=v145 -p:PreBuildEventUseInBuild=false -m
```

Salida: `extern/xray-16/bin/x64/Release/` con `xrEngine.exe`, `xrLUA.dll`, etc.

## Ejecutarlo

El motor compilado **necesita los assets del juego** (CoP, o el gamedata de
Anomaly para pruebas): coloca los binarios junto a la instalación del juego y
arranca `xrEngine.exe` desde ahí.

## Cuándo tocar el motor

Solo para cosas que los scripts Lua no permiten: hooks de render, nuevas
exportaciones a Lua (`src/xrScriptEngine/`, `src/xrLuaFix/`), física, red.
Todo lo de lógica de roguelike vive en `gamedata/scripts/`.

## Compilar Modded Exes parcheado para Roguelike

El ejecutable publicable no sale de `xray-16`, sino del clone local
`extern/xray-monolith` (rama `roguelike-chip-api` sobre la línea `main`):

```bat
python tools\apply_monolith_patch.py
tools\build_monolith.cmd
python tools\build_release_package.py
```

`build_monolith.cmd` usa rutas relativas al script; la variable `VCVARS` puede
definarse como variable de entorno si Visual Studio está en otra ruta. El
resultado se guarda en `releases/` con sus instrucciones y SHA256 (el EXE y el
nombre del paquete se configuran con `--exe` y `--nombre`). El patch también
puede aplicarse con:

```bat
git -C extern\xray-monolith apply ..\..\tools\anomaly_roguelike_engine.patch
```
