#!/usr/bin/env python3
"""Validate the campaign's files, copy contract, dimensions, and exclusions."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "campaign" / "manifest.json"
EXPECTED_GLOBAL_COPY = {
    "prelaunch_footer": "COMING SOON TO GOOGLE PLAY — Parents: follow Coach Dinosaur for launch updates.",
    "playstore_trial": "One-time 7-day Gold trial for eligible verified accounts.",
    "disclosure": "Android only; feature access varies by plan; online features require sign-in and connection.",
}
FORBIDDEN_EXTENSIONS = {".mp4", ".mov", ".mkv", ".webm", ".m4a", ".mp3", ".wav"}
FORBIDDEN_PARTS = {"node_modules", "marketing-video", "backend", "credentials"}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    errors: list[str] = []
    checked: list[Path] = []

    if len(manifest.get("comics", [])) != 10:
        errors.append("Manifest must contain exactly 10 comics")
    if tuple(manifest.get("campaign", {}).get("canvas", [])) != (1080, 1350):
        errors.append("Manifest canvas must be 1080x1350")
    for key, expected in EXPECTED_GLOBAL_COPY.items():
        actual = manifest.get("global_copy", {}).get(key)
        if actual != expected:
            errors.append(f"Global copy mismatch for {key}")

    for comic in manifest.get("comics", []):
        for mode, suffix in (("prelaunch", "prelaunch"), ("playstore", "playstore")):
            output = ROOT / "outputs" / mode / f"comic-{comic['id']}-{comic['slug']}-{suffix}.png"
            if not output.exists():
                errors.append(f"Missing output: {output.relative_to(ROOT)}")
                continue
            checked.append(output)
            with Image.open(output) as image:
                if image.size != (1080, 1350):
                    errors.append(f"Wrong dimensions: {output.relative_to(ROOT)} = {image.size}")
                if image.format != "PNG":
                    errors.append(f"Not PNG: {output.relative_to(ROOT)}")
                if image.info:
                    errors.append(f"PNG metadata not stripped: {output.relative_to(ROOT)} keys={sorted(image.info)}")

        for source_key in ("artwork", "screenshot"):
            source = ROOT / comic[source_key]
            if not source.exists():
                errors.append(f"Missing {source_key}: {source.relative_to(ROOT)}")

    for contact in (
        ROOT / "outputs" / "contact-sheets" / "prelaunch-contact-sheet.png",
        ROOT / "outputs" / "contact-sheets" / "playstore-contact-sheet.png",
    ):
        if not contact.exists():
            errors.append(f"Missing contact sheet: {contact.relative_to(ROOT)}")
        else:
            checked.append(contact)
            with Image.open(contact) as image:
                if image.format != "PNG":
                    errors.append(f"Contact sheet not PNG: {contact.relative_to(ROOT)}")
                if image.info:
                    errors.append(f"Contact sheet metadata not stripped: {contact.relative_to(ROOT)} keys={sorted(image.info)}")

    for required in (
        ROOT / "campaign" / "captions.md",
        ROOT / "campaign" / "alt-text.md",
        ROOT / "fonts" / "Inter-Regular.ttf",
        ROOT / "fonts" / "Inter-Bold.ttf",
        ROOT / "fonts" / "Inter-ExtraBold.ttf",
        ROOT / "licenses" / "Inter-LICENSE.txt",
        ROOT / "assets" / "brand" / "google-play-badge-en.png",
        ROOT / "assets" / "references" / "coach-dinosaur-human.png",
        ROOT / "assets" / "artwork" / "character-anchor.png",
    ):
        if not required.exists():
            errors.append(f"Missing required file: {required.relative_to(ROOT)}")

    badge_path = ROOT / "assets" / "brand" / "google-play-badge-en.png"
    if badge_path.exists():
        with Image.open(badge_path) as badge:
            badge.load()
            if badge.mode != "RGBA" or badge.getextrema()[3][0] != 0:
                errors.append("Google Play badge must retain transparent pixels")

    for path in ROOT.rglob("*"):
        if ".git" in path.parts or not path.is_file():
            continue
        if path.suffix.lower() in FORBIDDEN_EXTENSIONS:
            errors.append(f"Forbidden media file: {path.relative_to(ROOT)}")
        if FORBIDDEN_PARTS.intersection(path.parts):
            errors.append(f"Forbidden path: {path.relative_to(ROOT)}")

    validation_dir = ROOT / "validation"
    validation_dir.mkdir(parents=True, exist_ok=True)
    hash_lines = [f"{sha256(path)}  {path.relative_to(ROOT).as_posix()}" for path in sorted(checked)]
    (validation_dir / "sha256sums.txt").write_text("\n".join(hash_lines) + "\n", encoding="utf-8")
    report = {
        "status": "failed" if errors else "passed",
        "checked_final_pngs": len([path for path in checked if path.parent.name in {"prelaunch", "playstore"}]),
        "checked_contact_sheets": len([path for path in checked if path.parent.name == "contact-sheets"]),
        "canvas": [1080, 1350],
        "errors": errors,
    }
    (validation_dir / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    if errors:
        raise SystemExit("\n".join(errors))
    print("Validation passed: 20 final PNGs, 2 contact sheets, copy contract, and exclusion rules.")


if __name__ == "__main__":
    main()
