#!/usr/bin/env python3
"""Render the complete Coach Dinosaur comic campaign deterministically."""

from __future__ import annotations

import json
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "campaign" / "manifest.json"
WIDTH, HEIGHT = 1080, 1350

HEADER_H = 112
ART_X, ART_Y, ART_SIZE = 90, 112, 900
PANEL_SIZE = ART_SIZE // 2
PROOF_Y, PROOF_H = 1012, 140
FOOTER_Y = PROOF_Y + PROOF_H

FONT_REGULAR = ROOT / "fonts" / "Inter-Regular.ttf"
FONT_BOLD = ROOT / "fonts" / "Inter-Bold.ttf"
FONT_EXTRA = ROOT / "fonts" / "Inter-ExtraBold.ttf"


def font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(path), size=size)


def load_manifest() -> dict:
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


def rgb(hex_color: str) -> tuple[int, int, int]:
    value = hex_color.removeprefix("#")
    return tuple(int(value[index : index + 2], 16) for index in (0, 2, 4))


def rounded_mask(size: tuple[int, int], radius: int) -> Image.Image:
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size[0], size[1]), radius=radius, fill=255)
    return mask


def wrap_pixels(draw: ImageDraw.ImageDraw, text: str, face: ImageFont.FreeTypeFont, max_width: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = word if not current else f"{current} {word}"
        if draw.textbbox((0, 0), candidate, font=face)[2] <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines or [""]


def draw_centered_lines(
    draw: ImageDraw.ImageDraw,
    lines: list[str],
    face: ImageFont.FreeTypeFont,
    center_x: int,
    start_y: int,
    fill: tuple[int, int, int] | tuple[int, int, int, int],
    spacing: int = 5,
) -> int:
    y = start_y
    for line in lines:
        box = draw.textbbox((0, 0), line, font=face)
        line_width = box[2] - box[0]
        line_height = box[3] - box[1]
        draw.text((center_x - line_width / 2, y), line, font=face, fill=fill)
        y += line_height + spacing
    return y


def draw_background(canvas: Image.Image, colors: dict) -> None:
    ink = rgb(colors["ink"])
    navy = rgb(colors["navy"])
    canvas.paste(ink, (0, 0, WIDTH, HEIGHT))
    draw = ImageDraw.Draw(canvas)
    tile = 90
    for row, y in enumerate(range(0, HEIGHT, tile)):
        for column, x in enumerate(range(0, WIDTH, tile)):
            if (row + column) % 2 == 0:
                draw.rectangle((x, y, x + tile, y + tile), fill=(*navy, 80))


def draw_header(canvas: Image.Image, comic: dict, colors: dict) -> None:
    draw = ImageDraw.Draw(canvas)
    amber = rgb(colors["amber"])
    mint = rgb(colors["mint"])
    white = rgb(colors["white"])

    draw.rounded_rectangle((34, 22, 100, 82), radius=18, fill=amber)
    number_face = font(FONT_EXTRA, 27)
    number_box = draw.textbbox((0, 0), comic["id"], font=number_face)
    draw.text(
        (67 - (number_box[2] - number_box[0]) / 2, 34),
        comic["id"],
        font=number_face,
        fill=rgb(colors["ink"]),
    )

    title_face = font(FONT_EXTRA, 38)
    feature_face = font(FONT_BOLD, 18)
    draw.text((118, 17), comic["title"], font=title_face, fill=white)
    draw.text((120, 70), comic["feature"], font=feature_face, fill=mint)

    mark_path = ROOT / "assets" / "brand" / "coach-dinosaur-app-mark.png"
    with Image.open(mark_path) as opened:
        mark = opened.convert("RGBA")
        mark.thumbnail((72, 72), Image.Resampling.LANCZOS)
        canvas.alpha_composite(mark, (972, 20))


def draw_artwork(canvas: Image.Image, comic: dict) -> None:
    path = ROOT / comic["artwork"]
    with Image.open(path) as opened:
        art = ImageOps.fit(opened.convert("RGBA"), (ART_SIZE, ART_SIZE), method=Image.Resampling.LANCZOS)
    mask = rounded_mask((ART_SIZE, ART_SIZE), 24)
    canvas.paste(art, (ART_X, ART_Y), mask)


def draw_bubble(canvas: Image.Image, panel_index: int, dialogue: dict, colors: dict) -> None:
    panel_column = panel_index % 2
    panel_row = panel_index // 2
    panel_x = ART_X + panel_column * PANEL_SIZE
    panel_y = ART_Y + panel_row * PANEL_SIZE

    tail = dialogue.get("tail", "left")
    bubble_width = 388
    x = panel_x + (18 if tail == "left" else PANEL_SIZE - bubble_width - 18)
    y = panel_y + 13

    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    max_text_width = bubble_width - 34

    size = 23
    while size >= 18:
        face = font(FONT_BOLD, size)
        lines = wrap_pixels(draw, dialogue["text"], face, max_text_width)
        line_height = draw.textbbox((0, 0), "Ag", font=face)[3]
        bubble_height = 24 + len(lines) * (line_height + 4)
        if bubble_height <= 126:
            break
        size -= 1

    speaker_colors = {
        "Coach": rgb(colors["mint"]),
        "Mia": rgb(colors["amber"]),
        "Leo": rgb(colors["teal"]),
        "Rook": rgb(colors["mint"]),
    }
    border = speaker_colors.get(dialogue["speaker"], rgb(colors["mint"]))
    fill = (250, 253, 252, 246)
    text_fill = rgb(colors["ink"])
    bottom = y + bubble_height
    draw.rounded_rectangle((x, y, x + bubble_width, bottom), radius=22, fill=fill, outline=(*border, 255), width=4)

    if tail == "left":
        points = [(x + 44, bottom - 2), (x + 67, bottom - 2), (x + 38, bottom + 20)]
    else:
        points = [(x + bubble_width - 67, bottom - 2), (x + bubble_width - 44, bottom - 2), (x + bubble_width - 38, bottom + 20)]
    draw.polygon(points, fill=fill)
    draw.line((points[0], points[2]), fill=(*border, 255), width=4)
    draw.line((points[1], points[2]), fill=(*border, 255), width=4)

    text_y = y + 13
    for line in lines:
        draw.text((x + 17, text_y), line, font=face, fill=text_fill)
        text_y += line_height + 4
    canvas.alpha_composite(layer)


def paste_contained(canvas: Image.Image, image_path: Path, box: tuple[int, int, int, int]) -> None:
    x, y, width, height = box
    with Image.open(image_path) as opened:
        item = opened.convert("RGBA")
        item.thumbnail((width, height), Image.Resampling.LANCZOS)
    destination_x = x + (width - item.width) // 2
    destination_y = y + (height - item.height) // 2
    canvas.alpha_composite(item, (destination_x, destination_y))


def draw_proof(canvas: Image.Image, comic: dict, manifest: dict) -> None:
    colors = manifest["palette"]
    draw = ImageDraw.Draw(canvas)
    ink = rgb(colors["ink"])
    navy_light = rgb(colors["navy_light"])
    white = rgb(colors["white"])
    amber = rgb(colors["amber"])
    muted = rgb(colors["muted"])

    draw.rounded_rectangle((42, PROOF_Y + 8, 1038, PROOF_Y + PROOF_H - 8), radius=24, fill=navy_light, outline=(*rgb(colors["teal"]), 130), width=2)
    draw.rounded_rectangle((54, PROOF_Y + 17, 178, PROOF_Y + 123), radius=18, fill=ink)
    paste_contained(canvas, ROOT / comic["screenshot"], (62, PROOF_Y + 20, 108, 100))

    proof_face = font(FONT_EXTRA, 23)
    claim_face = font(FONT_BOLD, 18)
    label_face = font(FONT_BOLD, 13)
    proof_lines = wrap_pixels(draw, comic["proof"], proof_face, 820)
    claim_lines = wrap_pixels(draw, comic["claim"], claim_face, 820)

    y = PROOF_Y + 23
    for line in proof_lines[:2]:
        draw.text((198, y), line, font=proof_face, fill=amber)
        y += 29
    y += 1
    for line in claim_lines[:2]:
        draw.text((198, y), line, font=claim_face, fill=white)
        y += 24

    has_inventory_number = any(character.isdigit() for character in comic["proof"])
    label = manifest["global_copy"]["inventory_snapshot_label" if has_inventory_number else "feature_preview_label"]
    label_width = draw.textbbox((0, 0), label, font=label_face)[2]
    draw.text((1012 - label_width, PROOF_Y + 112), label, font=label_face, fill=muted)


def draw_footer(canvas: Image.Image, mode: str, manifest: dict) -> None:
    colors = manifest["palette"]
    copy = manifest["global_copy"]
    draw = ImageDraw.Draw(canvas)
    ink = rgb(colors["ink"])
    amber = rgb(colors["amber"])
    white = rgb(colors["white"])
    muted = rgb(colors["muted"])
    mint = rgb(colors["mint"])

    draw.rectangle((0, FOOTER_Y, WIDTH, HEIGHT), fill=ink)
    draw.line((42, FOOTER_Y + 1, 1038, FOOTER_Y + 1), fill=mint, width=3)

    if mode == "prelaunch":
        face = font(FONT_EXTRA, 23)
        lines = wrap_pixels(draw, copy["prelaunch_footer"], face, 950)
        draw_centered_lines(draw, lines, face, WIDTH // 2, FOOTER_Y + 25, amber, spacing=7)
    else:
        badge_path = ROOT / "assets" / "brand" / "google-play-badge-en.png"
        paste_contained(canvas, badge_path, (52, FOOTER_Y + 20, 238, 72))
        trial_face = font(FONT_EXTRA, 21)
        trial_lines = wrap_pixels(draw, copy["playstore_trial"], trial_face, 680)
        draw_centered_lines(draw, trial_lines, trial_face, 660, FOOTER_Y + 26, white, spacing=7)

    draw.line((52, HEIGHT - 72, 1028, HEIGHT - 72), fill=(*rgb(colors["navy_light"]), 255), width=2)
    disclosure_face = font(FONT_REGULAR, 16)
    disclosure_lines = wrap_pixels(draw, copy["disclosure"], disclosure_face, 950)
    draw_centered_lines(draw, disclosure_lines, disclosure_face, WIDTH // 2, HEIGHT - 55, muted, spacing=5)


def save_png(image: Image.Image, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_suffix(destination.suffix + ".tmp")
    indexed = image.convert("RGB").quantize(
        colors=256,
        method=Image.Quantize.MEDIANCUT,
        dither=Image.Dither.FLOYDSTEINBERG,
    )
    indexed.save(temporary, format="PNG", optimize=True, compress_level=9)
    temporary.replace(destination)


def render_comic(comic: dict, mode: str, manifest: dict) -> Path:
    canvas = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 255))
    draw_background(canvas, manifest["palette"])
    draw_header(canvas, comic, manifest["palette"])
    draw_artwork(canvas, comic)
    for index, dialogue in enumerate(comic["dialogue"]):
        draw_bubble(canvas, index, dialogue, manifest["palette"])
    draw_proof(canvas, comic, manifest)
    draw_footer(canvas, mode, manifest)

    suffix = "prelaunch" if mode == "prelaunch" else "playstore"
    destination = ROOT / "outputs" / mode / f"comic-{comic['id']}-{comic['slug']}-{suffix}.png"
    save_png(canvas, destination)
    return destination


def draw_contact_sheet(paths: list[Path], destination: Path, title: str) -> None:
    columns, rows = 5, 2
    thumb_width, thumb_height = 205, 256
    label_height = 46
    margin = 24
    header = 74
    cell_width = thumb_width + margin
    cell_height = thumb_height + label_height + margin
    sheet_width = columns * cell_width + margin
    sheet_height = header + rows * cell_height + margin
    sheet = Image.new("RGB", (sheet_width, sheet_height), (6, 23, 41))
    draw = ImageDraw.Draw(sheet)
    draw.text((margin, 18), title, font=font(FONT_EXTRA, 30), fill=(248, 251, 252))
    label_face = font(FONT_BOLD, 13)

    for index, path in enumerate(paths):
        column = index % columns
        row = index // columns
        x = margin + column * cell_width
        y = header + row * cell_height
        with Image.open(path) as opened:
            thumb = ImageOps.contain(opened.convert("RGB"), (thumb_width, thumb_height), method=Image.Resampling.LANCZOS)
        sheet.paste(thumb, (x + (thumb_width - thumb.width) // 2, y))
        label = path.stem.replace("comic-", "").replace("-prelaunch", "").replace("-playstore", "")
        lines = textwrap.wrap(label, width=28)[:2]
        for line_index, line in enumerate(lines):
            draw.text((x, y + thumb_height + 8 + line_index * 17), line, font=label_face, fill=(185, 203, 216))

    save_png(sheet.convert("RGBA"), destination)


def write_copy_files(manifest: dict) -> None:
    captions = ["# Campaign Captions", "", "Copy is sourced from `campaign/manifest.json`.", ""]
    alt_text = ["# Campaign Alt Text", "", "Copy is sourced from `campaign/manifest.json`.", ""]
    for comic in manifest["comics"]:
        heading = f"## {comic['id']} — {comic['title']}"
        captions.extend(
            [
                heading,
                "",
                "### Pre-launch",
                "",
                comic["prelaunch_caption"],
                "",
                "### Google Play",
                "",
                comic["playstore_caption"],
                "",
            ]
        )
        alt_text.extend([heading, "", comic["alt"], ""])

    (ROOT / "campaign" / "captions.md").write_text("\n".join(captions).rstrip() + "\n", encoding="utf-8")
    (ROOT / "campaign" / "alt-text.md").write_text("\n".join(alt_text).rstrip() + "\n", encoding="utf-8")


def main() -> None:
    manifest = load_manifest()
    if tuple(manifest["campaign"]["canvas"]) != (WIDTH, HEIGHT):
        raise ValueError("Manifest canvas does not match renderer canvas")

    mode_paths: dict[str, list[Path]] = {"prelaunch": [], "playstore": []}
    for comic in manifest["comics"]:
        for mode in mode_paths:
            mode_paths[mode].append(render_comic(comic, mode, manifest))

    draw_contact_sheet(
        mode_paths["prelaunch"],
        ROOT / "outputs" / "contact-sheets" / "prelaunch-contact-sheet.png",
        "Coach Dinosaur • Pre-launch Comics",
    )
    draw_contact_sheet(
        mode_paths["playstore"],
        ROOT / "outputs" / "contact-sheets" / "playstore-contact-sheet.png",
        "Coach Dinosaur • Google Play Comics",
    )
    write_copy_files(manifest)
    print("Rendered 20 campaign PNGs, 2 contact sheets, captions, and alt text.")


if __name__ == "__main__":
    main()
