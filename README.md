# Mod Roguelike — S.T.A.L.K.E.R. (Anomaly 1.5.x / xray-16)

Mod roguelike para S.T.A.L.K.E.R. basado en el motor open source
[OpenXRay/xray-16](https://github.com/OpenXRay/xray-16), con [Anomaly 1.5.x](https://www.moddb.com/mods/stalker-anomaly) como plataforma objetivo.

El repo combina **dos capas**:

```
Mod-Roguelike-stalker/
├── gamedata/            ← el mod: scripts Lua + configs (lo que se distribuye)
│   ├── configs/
│   │   ├── mods/roguelike_mod.ltx      configuración del mod
│   │   └── text/{eng,spa}/...          localización
│   └── scripts/
│       ├── roguelike_core.script       núcleo: semilla, estado, RNG, config
│       ├── roguelike_run.script        ciclo de vida de la run
│       └── roguelike_bootstrap.script  registro de callbacks
├── extern/xray-16/      ← motor (submódulo git de OpenXRay/xray-16)
├── docs/
│   ├── INSTALACION.md          instalar el mod en Anomaly
│   ├── ARQUITECTURA.md         cómo está organizado el mod
│   ├── BUILD_ENGINE.md         compilar el motor en Windows
│   └── INTEGRACION_ANOMALY.md  conectar callbacks con el juego
└── tools/
    ├── install.ps1             copia gamedata a la carpeta de Anomaly
    └── uninstall.ps1           revierte la instalación
```

## Estado

- [x] Repo inicializado, motor como submódulo
- [x] Esqueleto del mod (núcleo de run, semilla reproducible, callbacks)
- [x] Verificación de compilación del motor: `xrCore.dll` compila (Release x64, VS 18 Insiders + toolset v145, ver `docs/BUILD_ENGINE.md`)
- [ ] Integración de callbacks con `bind_stalker` (ver `docs/INTEGRACION_ANOMALY.md`)
- [ ] Requiere instalación de Anomaly para pruebas reales

## Uso rápido

```powershell
# 1. Instalar el mod en tu carpeta de Anomaly
.\tools\install.ps1 -GamePath "C:\Ruta\A\Anomaly"

# 2. Activar debug en el LTX si quieres ver logs
#    (gamedata/configs/mods/roguelike_mod.ltx → debug = true)
```

Más detalles en [docs/INSTALACION.md](docs/INSTALACION.md).

## Licencias

- Código del mod: a definir por el autor.
- Motor xray-16: submódulo, con su propia licencia (BSD-3-clause modificada; ver `extern/xray-16/License.txt`).
- Anomaly es un mod standalone; sus assets tienen condiciones propias de uso — el contenido de este repo no incluye assets de Anomaly.
