"""Construye el paquete publicable Anomaly + overlay Roguelike.

Usage: python tools/build_release_package.py

Requiere el EXE compilado en extern/xray-anomaly/_build/_game/bin_dbg/.
No incluye assets propietarios de Anomaly.
"""
from pathlib import Path
import hashlib
import shutil
import zipfile

ROOT = Path(__file__).resolve().parents[1]
ENGINE_EXE = ROOT / "extern" / "xray-anomaly" / "_build" / "_game" / "bin_dbg" / "AnomalyDX11.exe"
RELEASE_DIR = ROOT / "releases"
STAGING = RELEASE_DIR / "Anomaly-Roguelike-1.5.3"
ZIP_PATH = RELEASE_DIR / "Anomaly-Roguelike-1.5.3.zip"


def copy_file(source, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)


def main():
    if not ENGINE_EXE.is_file():
        raise SystemExit(f"No existe el EXE compilado: {ENGINE_EXE}")

    newest_source = max(
        p.stat().st_mtime
        for p in (ROOT / "extern" / "xray-anomaly" / "src").rglob("*")
        if p.is_file()
    )
    if ENGINE_EXE.stat().st_mtime < newest_source:
        raise SystemExit("El EXE es más viejo que las fuentes; recompila antes de empaquetar.")

    if STAGING.exists():
        shutil.rmtree(STAGING)
    STAGING.mkdir(parents=True)

    shutil.copytree(ROOT / "gamedata", STAGING / "gamedata")
    copy_file(ENGINE_EXE, STAGING / "bin" / "AnomalyDX11.exe")
    for name in ("install.ps1", "uninstall.ps1"):
        copy_file(ROOT / "tools" / name, STAGING / "tools" / name)
    copy_file(ROOT / "extern" / "xray-anomaly" / "License.txt", STAGING / "License.txt")
    copy_file(ROOT / "docs" / "INSTALACION.md", STAGING / "README.md")

    RELEASE_DIR.mkdir(parents=True, exist_ok=True)
    if ZIP_PATH.exists():
        ZIP_PATH.unlink()
    files = sorted(p for p in STAGING.rglob("*") if p.is_file())
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path, path.relative_to(STAGING).as_posix())
    with zipfile.ZipFile(ZIP_PATH) as archive:
        bad = archive.testzip()
        if bad:
            raise SystemExit(f"ZIP corrupto: {bad}")
        count = len(archive.namelist())

    digest = hashlib.sha256(ZIP_PATH.read_bytes()).hexdigest()
    (RELEASE_DIR / "Anomaly-Roguelike-1.5.3.sha256").write_text(
        f"{digest}  {ZIP_PATH.name}\n", encoding="utf-8"
    )
    print(f"Paquete: {ZIP_PATH}")
    print(f"Archivos: {count}; bytes: {ZIP_PATH.stat().st_size}")
    print(f"SHA256: {digest}")


if __name__ == "__main__":
    main()
