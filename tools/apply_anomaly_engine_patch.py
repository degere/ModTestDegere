"""Aplica el patch completo de engine Roguelike a extern/xray-anomaly.

Usage: python tools/apply_anomaly_engine_patch.py

El patch incluye la API nativa de stats de armas y los fixes de death/restart.
No modifica el fork si el patch ya está aplicado o si el árbol está parcialmente
parcheado; en ese caso muestra cómo resolverlo manualmente.
"""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
ENGINE = ROOT / "extern" / "xray-anomaly"
PATCH = ROOT / "tools" / "anomaly_roguelike_engine.patch"


def run_git(args, quiet=False):
    return subprocess.run(
        ["git", *args],
        cwd=ENGINE,
        check=False,
        stdout=subprocess.DEVNULL if quiet else None,
        stderr=subprocess.DEVNULL if quiet else None,
    )


def main():
    if not ENGINE.is_dir():
        print(f"No existe el repo de engine: {ENGINE}")
        return 1
    if not PATCH.is_file():
        print(f"No existe el patch: {PATCH}")
        return 1

    check = run_git(["apply", "--check", str(PATCH)], quiet=True)
    if check.returncode == 0:
        result = run_git(["apply", str(PATCH)])
        if result.returncode != 0:
            return result.returncode
        print("Parche completo de engine aplicado.")
        return 0

    reverse = run_git(["apply", "--check", "--reverse", str(PATCH)], quiet=True)
    if reverse.returncode == 0:
        print("El patch completo ya está aplicado.")
        return 0

    print("El árbol no está limpio ni tiene el patch aplicado por completo.")
    print("Revisa los cambios locales o aplica el patch en un clone upstream.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
