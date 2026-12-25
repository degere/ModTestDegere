# Mod Roguelike para S.T.A.L.K.E.R. Anomaly

Convierte Anomaly 1.5.3 en un roguelike: empiezas en Cordon, eliges una clase, mejoras tu personaje y tus armas, y avanzas zona por zona hasta el jefe Monolito en Chernóbil.

> **Estado:** prerelease (`v0.1.0-roguelike`). Validado con análisis de scripts, mocks y arranque del ejecutable. Falta una prueba completa en partida con el build actual.

## Características

- **Tres clases:** pistola, escopeta y fusil.
- **Muerte Ironman:** al morir se borran los guardados de la run.
- **Progresión:** 50 niveles, puntos de mejora y perks.
- **Chips:** modifican armas y armaduras; los enemigos también pueden usarlos.
- **Campaña:** cada zona se desbloquea al derrotar a su minijefe.
- **Oleadas** de enemigos con dificultad creciente y marcadores de botín.

## Requisitos

- Instalación base de Anomaly 1.5.3 (este repo no incluye sus assets).
- Windows con PowerShell 5.1 o superior.
- El motor parcheado, incluido en el paquete EXE + overlay. Con Anomaly sin parchear, los chips y algunas mejoras no funcionan.

## Instalación

1. Descarga `Anomaly-Roguelike-1.5.3.zip` desde Releases.
2. Cierra Anomaly y extrae el paquete.
3. Ejecuta:

```powershell
.\tools\install.ps1 -GamePath "C:\Ruta\A\Anomaly"
```

4. Abre el juego con `bin/AnomalyDX11.exe` y crea una partida Roguelike nueva.

El instalador respalda los archivos originales. Para revertir:

```powershell
.\tools\uninstall.ps1 -GamePath "C:\Ruta\A\Anomaly"
```

## Clases

| Clase | Arma principal | Secundaria |
|---|---|---|
| Pistola | FN Five-seveN | PM |
| Escopeta | SPAS-12 | PM |
| Fusil | AK-74 | PM |

Todas reciben munición, cuchillo, 3 vendajes y 3 botiquines.

## Estructura

| Carpeta | Contenido |
|---|---|
| `gamedata/` | El mod: scripts Lua, configuración y texturas |
| `tools/` | Instalación, parche del motor y empaquetado |
| `docs/` | Arquitectura, compilación e historial de diseño |
| `extern/xray-16` | Submódulo de OpenXRay |

## Documentación

- [Instalación](docs/INSTALACION.md)
- [Arquitectura](docs/ARQUITECTURA.md)
- [Compilar el motor](docs/BUILD_ENGINE.md)
- [Estado y limitaciones](docs/REVISION_COMPLETA.md)

## Licencias

El archivo [LICENSE](LICENSE) del repo es MIT. El motor y sus derivados conservan sus propias licencias (uso no comercial en el caso del motor de Anomaly). Los assets del juego pertenecen a sus autores y no se incluyen.
