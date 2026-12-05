"""Prüft das öffentliche Archiv und richtet die lokale Beweissuche offline ein."""
import argparse
import hashlib
import json
import os
import re
import shutil
import stat
import sys
import tempfile
import zipfile
from datetime import date
from pathlib import Path

from verify_books import BOOKS, COMMIT, ROOT, VENDOR, digest


def parts_for(name):
    if not isinstance(name, str):
        raise ValueError("Paketpfad muss Text sein.")
    parts = name.split("/")
    for part in parts:
        if (not re.fullmatch(r"[a-zA-Z0-9._-]+", part) or part.endswith(".")
                or re.fullmatch(r"(?i:CON|PRN|AUX|NUL|COM[0-9]|LPT[0-9])", part.split(".")[0])
                or part.startswith(".") and part not in {".gitattributes", ".gitignore"}):
            raise ValueError("Ungültiger relativer Paketpfad.")
    if len(parts) > 1 and parts[0] not in {"beispiele", "data", "evidence", "vendor"}:
        raise ValueError("Verzeichnis liegt außerhalb des Lieferumfangs.")
    return parts


def package_path(name, *, allow_missing=False):
    path = ROOT
    parts = parts_for(name)
    for index, part in enumerate(parts):
        path = path / part
        last = index == len(parts) - 1
        try:
            info = path.lstat()
        except FileNotFoundError:
            if last and allow_missing:
                return path
            raise ValueError(f"Fehlende Paketdatei: {name}") from None
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError(f"Verknüpfungen sind im Paketpfad unzulässig: {name}")
        if not (stat.S_ISREG(info.st_mode) if last else stat.S_ISDIR(info.st_mode)):
            raise ValueError(f"Unerwarteter Dateityp im Paketpfad: {name}")
    if not path.resolve(strict=True).is_relative_to(ROOT):
        raise ValueError("Paketpfad außerhalb des Archivordners.")
    return path


def unique_fields(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Doppelter JSON-Feldname im Paket.")
    return obj


def read(name):
    return json.loads(package_path(name).read_text(encoding="utf-8"), object_pairs_hook=unique_fields)


def verify_files():
    manifest = read("quellmanifest.json")
    if (not isinstance(manifest, dict) or set(manifest) != {"format", "date", "digest", "coverage", "files"}
            or manifest["format"] != "halveth.math.public-files.v1" or manifest["digest"] != "SHA-256"
            or not isinstance(manifest["coverage"], str) or not manifest["coverage"].strip()
            or not isinstance(manifest["date"], str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", manifest["date"])
            or not isinstance(manifest["files"], list) or not manifest["files"]):
        raise ValueError("Ungültiges Paketmanifest.")
    date.fromisoformat(manifest["date"])
    files = manifest["files"]
    seen = set()
    paths = []
    for entry in files:
        if (not isinstance(entry, dict) or set(entry) != {"path", "bytes", "sha256"}
                or type(entry["bytes"]) is not int or entry["bytes"] < 0
                or not isinstance(entry["sha256"], str) or not re.fullmatch("[a-f0-9]{64}", entry["sha256"])):
            raise ValueError("Ungültiger Dateieintrag im Paketmanifest.")
        name = entry["path"]
        parts_for(name)
        if name.casefold() in seen or name.casefold() == "quellmanifest.json":
            raise ValueError("Doppelter Paketpfad oder Selbstverweis im Manifest.")
        seen.add(name.casefold())
        paths.append(package_path(name))
    for entry, path in zip(files, paths):
        if path.stat().st_size != entry["bytes"] or digest(path) != entry["sha256"]:
            raise ValueError(f"Abweichende Paketdatei: {entry['path']}")
    return len(files)


def unpack_books(install):
    info = read("vendor/metamath.json")
    archive = package_path("vendor/metamath.zip")
    expected = {book + ".mm": sha for book, sha in BOOKS.items()}
    files = info["files"]
    if info["commit"] != COMMIT or set(files) != set(expected) or digest(archive) != info["archive_sha256"]:
        raise ValueError("Metamath-Archiv und Herkunftsangaben stimmen nicht überein.")
    with zipfile.ZipFile(archive) as source:
        if sorted(source.namelist()) != sorted(expected):
            raise ValueError("Das Metamath-Archiv enthält abweichende Dateien.")
        for name, sha in expected.items():
            entry = source.getinfo(name)
            if entry.file_size != files[name]["bytes"] or sha != files[name]["sha256"]:
                raise ValueError(f"Abweichende Quelldaten für {name}")
            with source.open(entry) as stream:
                if hashlib.file_digest(stream, "sha256").hexdigest() != sha:
                    raise ValueError(f"Abweichende Quellbytes für {name}")
            target = package_path("vendor/" + name, allow_missing=True)
            if not install:
                continue
            if target.exists():
                if digest(target) != sha:
                    raise ValueError(f"Abweichende vorhandene Datei {name}. Für den Aufbau eine frische Paketkopie verwenden.")
                continue
            with tempfile.NamedTemporaryFile(dir=VENDOR, prefix=".metamath-", delete=False) as tmp:
                tmp_name = Path(tmp.name)
            try:
                with source.open(entry) as src, tmp_name.open("wb") as out:
                    shutil.copyfileobj(src, out)
                if digest(tmp_name) != sha:
                    raise ValueError(f"Abweichung beim Auspacken von {name}")
                # Windows rename and POSIX link both refuse an existing destination.
                try:
                    if os.name == "nt":
                        tmp_name.rename(target)
                    else:
                        os.link(tmp_name, target)
                except FileExistsError:
                    if digest(package_path("vendor/" + name)) != sha:
                        raise ValueError(f"Die Datei {name} wurde während des Aufbaus verändert.")
            finally:
                tmp_name.unlink(missing_ok=True)
    return sum(row["bytes"] for row in files.values())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("aktion", choices=("pruefen", "einrichten"))
    args = parser.parse_args()
    file_count = verify_files()
    size = unpack_books(install=args.aktion == "einrichten")
    print(f"{file_count} Paketdateien und fünf Beweisquellen ({size:,} Byte) per SHA-256 geprüft.", flush=True)
    if args.aktion == "einrichten":
        import proof_index
        proof_index.build()
        print(json.dumps(proof_index.stats(), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, zipfile.BadZipFile) as exc:
        sys.exit(f"Archivprüfung: {exc}")

