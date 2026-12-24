"""Construye el paquete publicable Modded Exes + overlay Roguelike.

Usage: python tools/build_release_package.py [--exe RUTA_EXE] [--nombre NOMBRE]

Por defecto usa el EXE compilado en
 extern/xray-monolith/_build/_game/bin_dbg/AnomalyDX11.exe
y el nombre de release Anomaly-Roguelike-1.5.3. Ambas rutas se pueden
sobrescribir con argumentos, sin editar el script.
No incluye assets propietarios de Anomaly.
"""
from pathlib import Path
import argparse
import hashlib
import shutil
import zipfile

ROOT = Path(__file__).resolve().parents[1]
ENGINE = ROOT / "extern" / "xray-monolith"
DEFAULT_EXE = ENGINE / "_build" / "_game" / "bin_dbg" / "AnomalyDX11.exe"
DEFAULT_NOMBRE = "Anomaly-Roguelike-1.5.3"


def copy_file(source, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exe", type=Path, default=DEFAULT_EXE,
                        help="Ruta del EXE compilado del engine.")
    parser.add_argument("--nombre", default=DEFAULT_NOMBRE,
                        help="Nombre del paquete de release (sin extension).")
    args = parser.parse_args()

    engine_exe = args.exe.resolve()
    release_dir = ROOT / "releases"
    staging = release_dir / args.nombre
    zip_path = release_dir / f"{args.nombre}.zip"
    sha_path = release_dir / f"{args.nombre}.sha256"

    if not engine_exe.is_file():
        raise SystemExit(f"No existe el EXE compilado: {engine_exe}")

    newest_source = max(
        p.stat().st_mtime
        for p in (ENGINE / "src").rglob("*")
        if p.is_file()
    )
    if engine_exe.stat().st_mtime < newest_source:
        raise SystemExit("El EXE es más viejo que las fuentes; recompila antes de empaquetar.")

    if staging.exists():
        shutil.rmtree(staging)
    staging.mkdir(parents=True)

    shutil.copytree(ROOT / "gamedata", staging / "gamedata")
    copy_file(engine_exe, staging / "bin" / engine_exe.name)
    # DLLs de runtime (p. ej. NVIDIA Streamline sl.*.dll, nvngx_dlss.dll):
    # el EXE de Modded Exes las necesita junto a él en bin/.
    for dll in engine_exe.parent.glob("*.dll"):
        copy_file(dll, staging / "bin" / dll.name)
    for name in ("install.ps1", "uninstall.ps1"):
        copy_file(ROOT / "tools" / name, staging / "tools" / name)
    copy_file(ENGINE / "License.txt", staging / "License.txt")
    copy_file(ROOT / "docs" / "INSTALACION.md", staging / "README.md")

    release_dir.mkdir(parents=True, exist_ok=True)
    if zip_path.exists():
        zip_path.unlink()
    files = sorted(p for p in staging.rglob("*") if p.is_file())
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path, path.relative_to(staging).as_posix())
    with zipfile.ZipFile(zip_path) as archive:
        bad = archive.testzip()
        if bad:
            raise SystemExit(f"ZIP corrupto: {bad}")
        count = len(archive.namelist())

    digest = hashlib.sha256(zip_path.read_bytes()).hexdigest()
    sha_path.write_text(f"{digest}  {zip_path.name}\n", encoding="utf-8")
    print(f"Paquete: {zip_path}")
    print(f"Archivos: {count}; bytes: {zip_path.stat().st_size}")
    print(f"SHA256: {digest}")


if __name__ == "__main__":
    main()
