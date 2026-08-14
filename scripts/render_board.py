#!/usr/bin/env python3
"""Render the reusable, empty Coach Dinosaur perspective chessboard.

The playable surface and every later piece anchor are produced by the same
projective transform.  This keeps artwork and chess coordinates in agreement.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parents[1]
CANVAS = (1600, 1200)
SUPERSAMPLE = 2

# White-side view: these are the outer corners of a8, h8, h1, a1.
PLAYABLE_CORNERS = {
    "a8_nw": (380.0, 190.0),
    "h8_ne": (1220.0, 190.0),
    "h1_se": (1480.0, 930.0),
    "a1_sw": (120.0, 930.0),
}

OUTER_CORNERS = {
    "nw": (325.0, 145.0),
    "ne": (1275.0, 145.0),
    "se": (1545.0, 1015.0),
    "sw": (55.0, 1015.0),
}

COLORS = {
    "background_top": "#071B30",
    "background_bottom": "#020913",
    "frame": "#0D3042",
    "frame_highlight": "#1A5062",
    "frame_shadow": "#06131F",
    "front": "#071C2B",
    "side": "#09283A",
    "gold": "#F2BE56",
    "gold_shadow": "#9B6726",
    "light": "#E2F2DD",
    "dark": "#2F8068",
    "grid": "#0B3440",
    "cream": "#FAF7E8",
    "muted": "#9EB7C5",
    "ink": "#041522",
}


def hex_rgba(value: str, alpha: int = 255) -> tuple[int, int, int, int]:
    value = value.removeprefix("#")
    return tuple(int(value[index : index + 2], 16) for index in (0, 2, 4)) + (alpha,)


def lerp_color(start: str, end: str, amount: float) -> tuple[int, int, int, int]:
    a = hex_rgba(start)
    b = hex_rgba(end)
    return tuple(round(a[index] + (b[index] - a[index]) * amount) for index in range(4))


def projective_coefficients(
    top_left: tuple[float, float],
    top_right: tuple[float, float],
    bottom_right: tuple[float, float],
    bottom_left: tuple[float, float],
) -> tuple[float, float, float, float, float, float, float, float]:
    """Return coefficients mapping a unit square to the destination quadrilateral."""
    x0, y0 = top_left
    x1, y1 = top_right
    x2, y2 = bottom_right
    x3, y3 = bottom_left
    dx1 = x1 - x2
    dx2 = x3 - x2
    dx3 = x0 - x1 + x2 - x3
    dy1 = y1 - y2
    dy2 = y3 - y2
    dy3 = y0 - y1 + y2 - y3

    denominator = dx1 * dy2 - dx2 * dy1
    if abs(denominator) < 1e-12:
        raise ValueError("Degenerate board quadrilateral")
    g = (dx3 * dy2 - dx2 * dy3) / denominator
    h = (dx1 * dy3 - dx3 * dy1) / denominator
    a = x1 - x0 + g * x1
    b = x3 - x0 + h * x3
    c = x0
    d = y1 - y0 + g * y1
    e = y3 - y0 + h * y3
    f = y0
    return a, b, c, d, e, f, g, h


H = projective_coefficients(
    PLAYABLE_CORNERS["a8_nw"],
    PLAYABLE_CORNERS["h8_ne"],
    PLAYABLE_CORNERS["h1_se"],
    PLAYABLE_CORNERS["a1_sw"],
)


def project(file_coordinate: float, row_from_top: float) -> tuple[float, float]:
    """Project logical grid coordinates in the inclusive range 0..8."""
    u = file_coordinate / 8.0
    v = row_from_top / 8.0
    a, b, c, d, e, f, g, h = H
    denominator = g * u + h * v + 1.0
    return (
        (a * u + b * v + c) / denominator,
        (d * u + e * v + f) / denominator,
    )


def scale_point(point: tuple[float, float]) -> tuple[int, int]:
    return round(point[0] * SUPERSAMPLE), round(point[1] * SUPERSAMPLE)


def scale_points(points: list[tuple[float, float]]) -> list[tuple[int, int]]:
    return [scale_point(point) for point in points]


def font_path(override: str | None) -> Path:
    candidates = [
        Path(override) if override else None,
        ROOT / "fonts" / "Inter-Bold.ttf",
        Path("C:/Windows/Fonts/segoeuib.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    ]
    for candidate in candidates:
        if candidate and candidate.exists():
            return candidate
    raise FileNotFoundError("Provide --font or add fonts/Inter-Bold.ttf")


def get_font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(path), size * SUPERSAMPLE)


def polygon_area(points: list[tuple[float, float]]) -> float:
    return 0.5 * sum(
        points[index][0] * points[(index + 1) % len(points)][1]
        - points[(index + 1) % len(points)][0] * points[index][1]
        for index in range(len(points))
    )


def draw_background(image: Image.Image) -> None:
    draw = ImageDraw.Draw(image)
    width, height = image.size
    for y in range(height):
        amount = y / max(1, height - 1)
        draw.line((0, y, width, y), fill=lerp_color(COLORS["background_top"], COLORS["background_bottom"], amount))

    glow = Image.new("RGBA", image.size, (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(glow)
    glow_draw.ellipse(
        scale_points([(210, -160), (1390, 910)]),
        fill=(38, 174, 155, 72),
    )
    glow = glow.filter(ImageFilter.GaussianBlur(180 * SUPERSAMPLE))
    image.alpha_composite(glow)

    decoration = Image.new("RGBA", image.size, (0, 0, 0, 0))
    decoration_draw = ImageDraw.Draw(decoration)
    for x in range(-500, 2100, 150):
        decoration_draw.line(
            (x * SUPERSAMPLE, 0, (x - 680) * SUPERSAMPLE, image.height),
            fill=(119, 218, 199, 12),
            width=1 * SUPERSAMPLE,
        )
    for y in range(120, 1200, 120):
        decoration_draw.line(
            (0, y * SUPERSAMPLE, image.width, y * SUPERSAMPLE),
            fill=(119, 218, 199, 8),
            width=1 * SUPERSAMPLE,
        )
    image.alpha_composite(decoration)


def draw_board_shadow(image: Image.Image) -> None:
    shadow = Image.new("RGBA", image.size, (0, 0, 0, 0))
    shadow_draw = ImageDraw.Draw(shadow)
    shadow_draw.ellipse(scale_points([(55, 900), (1555, 1150)]), fill=(0, 0, 0, 185))
    shadow = shadow.filter(ImageFilter.GaussianBlur(42 * SUPERSAMPLE))
    image.alpha_composite(shadow)


def draw_frame_and_squares(image: Image.Image, face_path: Path) -> tuple[list[list[tuple[float, float]]], dict[str, dict]]:
    draw = ImageDraw.Draw(image)
    outer = [
        OUTER_CORNERS["nw"],
        OUTER_CORNERS["ne"],
        OUTER_CORNERS["se"],
        OUTER_CORNERS["sw"],
    ]

    # Visible slab faces are rendered behind the playable top plane.
    draw.polygon(
        scale_points([
            OUTER_CORNERS["ne"],
            OUTER_CORNERS["se"],
            (1500, 1095),
            (1260, 210),
        ]),
        fill=hex_rgba(COLORS["side"]),
    )
    draw.polygon(
        scale_points([
            OUTER_CORNERS["sw"],
            OUTER_CORNERS["se"],
            (1500, 1095),
            (100, 1095),
        ]),
        fill=hex_rgba(COLORS["front"]),
    )
    draw.line(
        scale_points([OUTER_CORNERS["sw"], OUTER_CORNERS["se"]]),
        fill=hex_rgba(COLORS["gold_shadow"]),
        width=4 * SUPERSAMPLE,
    )

    # Subtle fascia stripes emphasize the physical thickness.
    for y, alpha in ((1047, 75), (1077, 45)):
        draw.line(
            scale_points([(115, y), (1485, y)]),
            fill=hex_rgba(COLORS["frame_highlight"], alpha),
            width=2 * SUPERSAMPLE,
        )

    draw.polygon(scale_points(outer), fill=hex_rgba(COLORS["frame"]))
    draw.line(
        scale_points(outer + [outer[0]]),
        fill=hex_rgba(COLORS["frame_highlight"]),
        width=4 * SUPERSAMPLE,
        joint="curve",
    )

    grid = [[project(file_index, row_index) for file_index in range(9)] for row_index in range(9)]
    squares: dict[str, dict] = {}

    for row_index in range(8):
        rank = 8 - row_index
        for file_index, file_name in enumerate("abcdefgh"):
            name = f"{file_name}{rank}"
            polygon = [
                grid[row_index][file_index],
                grid[row_index][file_index + 1],
                grid[row_index + 1][file_index + 1],
                grid[row_index + 1][file_index],
            ]
            is_dark = (file_index + rank) % 2 == 1
            color_name = "dark" if is_dark else "light"
            draw.polygon(
                scale_points(polygon),
                fill=hex_rgba(COLORS[color_name]),
                outline=hex_rgba(COLORS["grid"], 205),
                width=2 * SUPERSAMPLE,
            )

            center = project(file_index + 0.5, row_index + 0.5)
            top_width = math.dist(polygon[0], polygon[1])
            bottom_width = math.dist(polygon[3], polygon[2])
            left_height = math.dist(polygon[0], polygon[3])
            right_height = math.dist(polygon[1], polygon[2])
            squares[name] = {
                "file": file_name,
                "rank": rank,
                "color": color_name,
                "polygon": [[round(x, 3), round(y, 3)] for x, y in polygon],
                "center": [round(center[0], 3), round(center[1], 3)],
                "local_square_width": round((top_width + bottom_width) / 2.0, 3),
                "local_square_height": round((left_height + right_height) / 2.0, 3),
                "screen_winding_area": round(polygon_area(polygon), 3),
            }

    playable = [
        PLAYABLE_CORNERS["a8_nw"],
        PLAYABLE_CORNERS["h8_ne"],
        PLAYABLE_CORNERS["h1_se"],
        PLAYABLE_CORNERS["a1_sw"],
    ]
    draw.line(
        scale_points(playable + [playable[0]]),
        fill=hex_rgba(COLORS["gold"]),
        width=6 * SUPERSAMPLE,
        joint="curve",
    )

    coordinate_face = get_font(face_path, 28)
    small_coordinate_face = get_font(face_path, 24)
    for file_index, file_name in enumerate("abcdefgh"):
        left = grid[8][file_index]
        right = grid[8][file_index + 1]
        x = (left[0] + right[0]) / 2.0
        y = 976.0
        draw.text(
            scale_point((x, y)),
            file_name,
            font=coordinate_face,
            fill=hex_rgba(COLORS["gold"]),
            stroke_width=1 * SUPERSAMPLE,
            stroke_fill=hex_rgba(COLORS["ink"]),
            anchor="mm",
        )

    for row_index in range(8):
        top = grid[row_index][0]
        bottom = grid[row_index + 1][0]
        x = (top[0] + bottom[0]) / 2.0 - 34.0
        y = (top[1] + bottom[1]) / 2.0
        draw.text(
            scale_point((x, y)),
            str(8 - row_index),
            font=small_coordinate_face,
            fill=hex_rgba(COLORS["gold"]),
            stroke_width=1 * SUPERSAMPLE,
            stroke_fill=hex_rgba(COLORS["ink"]),
            anchor="mm",
        )

    # Small physical-board details, all outside the playable 64 squares.
    for point in ((344, 172), (1256, 172), (91, 994), (1509, 994)):
        x, y = scale_point(point)
        radius = 7 * SUPERSAMPLE
        draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=hex_rgba(COLORS["gold_shadow"]), outline=hex_rgba(COLORS["gold"]), width=2 * SUPERSAMPLE)

    fascia_face = get_font(face_path, 20)
    draw.text(
        scale_point((800, 1060)),
        "COACH DINOSAUR  •  CHESS LAB",
        font=fascia_face,
        fill=hex_rgba(COLORS["gold"], 215),
        anchor="mm",
    )
    return grid, squares


def make_debug(clean: Image.Image, squares: dict[str, dict], face_path: Path) -> Image.Image:
    debug = clean.copy()
    overlay = Image.new("RGBA", debug.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    title_face = get_font(face_path, 28)
    draw.rounded_rectangle(
        (430 * SUPERSAMPLE, 52 * SUPERSAMPLE, 1170 * SUPERSAMPLE, 116 * SUPERSAMPLE),
        radius=24 * SUPERSAMPLE,
        fill=hex_rgba(COLORS["ink"], 225),
        outline=hex_rgba(COLORS["gold"], 220),
        width=2 * SUPERSAMPLE,
    )
    draw.text(
        scale_point((800, 83)),
        "64-SQUARE PLACEMENT PROOF",
        font=title_face,
        fill=hex_rgba(COLORS["cream"]),
        anchor="mm",
    )

    id_face = get_font(face_path, 17)
    for square_name, square in squares.items():
        center = tuple(square["center"])
        cx, cy = scale_point(center)
        local_height = square["local_square_height"]
        dot_radius = max(4, round(local_height * 0.055)) * SUPERSAMPLE
        draw.ellipse(
            (cx - dot_radius, cy - dot_radius, cx + dot_radius, cy + dot_radius),
            fill=hex_rgba(COLORS["gold"]),
            outline=hex_rgba(COLORS["ink"]),
            width=2 * SUPERSAMPLE,
        )
        label_y = center[1] + max(15.0, local_height * 0.17)
        label_fill = COLORS["ink"] if square["color"] == "light" else COLORS["cream"]
        draw.text(
            scale_point((center[0], label_y)),
            square_name,
            font=id_face,
            fill=hex_rgba(label_fill),
            stroke_width=1 * SUPERSAMPLE,
            stroke_fill=hex_rgba(COLORS["cream"] if square["color"] == "light" else COLORS["ink"], 180),
            anchor="mm",
        )

    debug.alpha_composite(overlay)
    return debug


def build_geometry(grid: list[list[tuple[float, float]]], squares: dict[str, dict]) -> dict:
    intersections = []
    for row_index, row in enumerate(grid):
        for file_index, (x, y) in enumerate(row):
            intersections.append(
                {
                    "file_boundary": file_index,
                    "row_boundary_from_top": row_index,
                    "pixel": [round(x, 3), round(y, 3)],
                }
            )

    a, b, c, d, e, f, g, h = H
    return {
        "schema": "coach-dinosaur-perspective-board/v1",
        "asset": "assets/board/coach-dinosaur-empty-board-3d.png",
        "debug_asset": "assets/board/coach-dinosaur-empty-board-3d-debug.png",
        "canvas": {"width": CANVAS[0], "height": CANVAS[1]},
        "orientation": {
            "side_at_bottom": "white",
            "bottom_files_left_to_right": list("abcdefgh"),
            "left_ranks_bottom_to_top": list(range(1, 9)),
            "corner_contract": {
                "bottom_left": "a1 dark",
                "bottom_right": "h1 light",
                "top_left": "a8 light",
                "top_right": "h8 dark",
            },
        },
        "playable_corners": {
            key: [round(value[0], 3), round(value[1], 3)]
            for key, value in PLAYABLE_CORNERS.items()
        },
        "homography_unit_square_to_pixels": [
            [round(a, 9), round(b, 9), round(c, 9)],
            [round(d, 9), round(e, 9), round(f, 9)],
            [round(g, 9), round(h, 9), 1.0],
        ],
        "placement_contract": {
            "accepted_position_sources": ["FEN", "explicit square list"],
            "piece_anchor": "sprite base-center lands on square center",
            "scale_rule": "scale each sprite from local_square_width; do not eyeball or ask an image model to place pieces",
            "occlusion_order": "render back ranks first (rank 8 toward rank 1)",
        },
        "grid_intersections": intersections,
        "squares": squares,
    }


def save_png(image: Image.Image, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    final = image.convert("RGB").resize(CANVAS, Image.Resampling.LANCZOS)
    final.save(destination, format="PNG", optimize=True, compress_level=9)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--font", help="Optional path to a bold TrueType font")
    parser.add_argument("--output-root", type=Path, default=ROOT)
    args = parser.parse_args()

    destination_root = args.output_root.resolve()
    face_path = font_path(args.font)
    canvas = Image.new("RGBA", (CANVAS[0] * SUPERSAMPLE, CANVAS[1] * SUPERSAMPLE), (0, 0, 0, 255))
    draw_background(canvas)
    draw_board_shadow(canvas)
    grid, squares = draw_frame_and_squares(canvas, face_path)
    debug = make_debug(canvas, squares, face_path)

    clean_path = destination_root / "assets" / "board" / "coach-dinosaur-empty-board-3d.png"
    debug_path = destination_root / "assets" / "board" / "coach-dinosaur-empty-board-3d-debug.png"
    geometry_path = destination_root / "assets" / "board" / "board-geometry.json"
    save_png(canvas, clean_path)
    save_png(debug, debug_path)
    geometry_path.parent.mkdir(parents=True, exist_ok=True)
    geometry_path.write_text(json.dumps(build_geometry(grid, squares), indent=2) + "\n", encoding="utf-8")

    print(clean_path)
    print(debug_path)
    print(geometry_path)


if __name__ == "__main__":
    main()
