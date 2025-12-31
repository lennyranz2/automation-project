#!/usr/bin/env python3
from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path
import shutil


@dataclass(frozen=True)
class Result:
    scanned: int
    skipped: int
    planned: int
    moved: int


def build_category_map() -> dict[str, str]:
    # Extension (no dot) -> Folder name
    groups = {
        "Images": {"jpg", "jpeg", "png", "gif", "webp", "heic", "tiff", "bmp", "svg"},
        "Videos": {"mp4", "mov", "m4v", "mkv", "avi", "webm"},
        "Audio": {"mp3", "wav", "m4a", "flac", "aac", "ogg"},
        "Documents": {"pdf", "doc", "docx", "txt", "rtf", "md", "ppt", "pptx", "xls", "xlsx", "csv"},
        "Archives": {"zip", "rar", "7z", "tar", "gz"},
        "Code": {"py", "js", "ts", "json", "yaml", "yml", "html", "css", "sh"},
        "Installers": {"dmg", "pkg"},
    }

    mapping: dict[str, str] = {}
    for folder, exts in groups.items():
        for ext in exts:
            mapping[ext] = folder
    return mapping


def safe_target_path(dest_dir: Path, filename: str) -> Path:
    """
    If file exists, add ' (1)', ' (2)'... before extension.
    """
    candidate = dest_dir / filename
    if not candidate.exists():
        return candidate

    stem = candidate.stem
    suffix = candidate.suffix  # includes dot (".pdf") or ""
    i = 1
    while True:
        new_name = f"{stem} ({i}){suffix}"
        candidate = dest_dir / new_name
        if not candidate.exists():
            return candidate
        i += 1


def organize(source: Path, dest_base: Path, apply: bool) -> Result:
    ext_to_folder = build_category_map()

    scanned = 0
    skipped = 0
    planned = 0
    moved = 0

    if not source.exists() or not source.is_dir():
        raise SystemExit(f"Source folder not found: {source}")

    dest_base.mkdir(parents=True, exist_ok=True)

    for item in source.iterdir():
        scanned += 1

        # Skip folders
        if item.is_dir():
            skipped += 1
            continue

        # Skip hidden files like .DS_Store
        if item.name.startswith("."):
            skipped += 1
            continue

        ext = item.suffix.lower().lstrip(".")  # "" if no extension
        category = ext_to_folder.get(ext, "Other") if ext else "NoExt"

        dest_dir = dest_base / category
        dest_dir.mkdir(parents=True, exist_ok=True)

        target = safe_target_path(dest_dir, item.name)
        planned += 1

        if apply:
            shutil.move(str(item), str(target))
            moved += 1
            print(f"MOVED: {item.name}  ->  {category}/{target.name}")
        else:
            print(f"DRY-RUN: {item.name}  ->  {category}/{target.name}")

    return Result(scanned=scanned, skipped=skipped, planned=planned, moved=moved)


def main() -> None:
    p = argparse.ArgumentParser(
        prog="organize_downloads",
        description="Organize files into folders by file type (safe dry-run by default).",
    )
    p.add_argument(
        "--source",
        type=Path,
        default=Path.home() / "Downloads",
        help="Folder to organize (default: ~/Downloads)",
    )
    p.add_argument(
        "--dest",
        type=Path,
        default=Path.home() / "Downloads" / "Sorted",
        help="Where sorted folders go (default: ~/Downloads/Sorted)",
    )
    p.add_argument(
        "--apply",
        action="store_true",
        help="Actually move files (without this flag, it only prints what would happen).",
    )

    args = p.parse_args()

    result = organize(args.source.expanduser(), args.dest.expanduser(), apply=args.apply)

    print("")
    print("SUMMARY")
    print(f"Scanned:  {result.scanned}")
    print(f"Skipped:  {result.skipped} (folders/hidden)")
    print(f"Planned:  {result.planned}")
    print(f"Moved:    {result.moved if args.apply else 0} ({'apply' if args.apply else 'dry-run'})")


if __name__ == "__main__":
    main()
