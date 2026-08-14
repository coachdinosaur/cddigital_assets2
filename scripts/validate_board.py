#!/usr/bin/env python3
"""Validate board geometry before any comic or piece placement is attempted."""

from __future__ import annotations

import hashlib
import json
import math
from collections import Counter
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
GEOMETRY_PATH = ROOT / "assets" / "board" / "board-geometry.json"
CLEAN_PATH = ROOT / "assets" / "board" / "coach-dinosaur-empty-board-3d.png"
DEBUG_PATH = ROOT / "assets" / "board" / "coach-dinosaur-empty-board-3d-debug.png"
REPORT_PATH = ROOT / "validation" / "board-report.json"


def signed_area(points: list[list[float]]) -> float:
    return 0.5 * sum(
        points[index][0] * points[(index + 1) % len(points)][1]
        - points[(index + 1) % len(points)][0] * points[index][1]
        for index in range(len(points))
    )


def cross(a: list[float], b: list[float], point: list[float]) -> float:
    return (b[0] - a[0]) * (point[1] - a[1]) - (b[1] - a[1]) * (point[0] - a[0])


def inside_convex_polygon(point: list[float], polygon: list[list[float]]) -> bool:
    values = [cross(polygon[index], polygon[(index + 1) % len(polygon)], point) for index in range(len(polygon))]
    return all(value > 1e-6 for value in values) or all(value < -1e-6 for value in values)


def edge_key(a: list[float], b: list[float]) -> tuple[tuple[float, float], tuple[float, float]]:
    first = (round(a[0], 3), round(a[1], 3))
    second = (round(b[0], 3), round(b[1], 3))
    return tuple(sorted((first, second)))  # type: ignore[return-value]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    geometry = json.loads(GEOMETRY_PATH.read_text(encoding="utf-8"))
    squares = geometry["squares"]
    expected_names = {f"{file_name}{rank}" for file_name in "abcdefgh" for rank in range(1, 9)}

    colors = Counter(square["color"] for square in squares.values())
    centers = [tuple(square["center"]) for square in squares.values()]
    minimum_center_distance = min(math.dist(a, b) for index, a in enumerate(centers) for b in centers[index + 1 :])
    intersections = [tuple(item["pixel"]) for item in geometry["grid_intersections"]]

    edge_counts: Counter = Counter()
    for square in squares.values():
        polygon = square["polygon"]
        for index in range(4):
            edge_counts[edge_key(polygon[index], polygon[(index + 1) % 4])] += 1

    playable = [
        geometry["playable_corners"]["a8_nw"],
        geometry["playable_corners"]["h8_ne"],
        geometry["playable_corners"]["h1_se"],
        geometry["playable_corners"]["a1_sw"],
    ]
    square_area_sum = sum(signed_area(square["polygon"]) for square in squares.values())
    playable_area = signed_area(playable)

    with Image.open(CLEAN_PATH) as clean, Image.open(DEBUG_PATH) as debug:
        image_sizes = {"clean": list(clean.size), "debug": list(debug.size)}

    checks = {
        "clean_and_debug_are_1600x1200": image_sizes == {"clean": [1600, 1200], "debug": [1600, 1200]},
        "exactly_81_unique_grid_intersections": len(intersections) == 81 and len(set(intersections)) == 81,
        "exactly_64_unique_square_names": set(squares) == expected_names and len(squares) == 64,
        "exactly_64_unique_centers": len(centers) == 64 and len(set(centers)) == 64,
        "all_centers_are_inside_their_squares": all(inside_convex_polygon(square["center"], square["polygon"]) for square in squares.values()),
        "all_polygons_have_consistent_positive_screen_winding": all(signed_area(square["polygon"]) > 0 for square in squares.values()),
        "squares_partition_playable_quad": abs(square_area_sum - playable_area) < 1.0,
        "interior_and_boundary_edges_are_shared_correctly": Counter(edge_counts.values()) == Counter({2: 112, 1: 32}),
        "32_dark_and_32_light": colors == Counter({"dark": 32, "light": 32}),
        "corner_color_contract": {
            name: squares[name]["color"] for name in ("a1", "h1", "a8", "h8")
        } == {"a1": "dark", "h1": "light", "a8": "light", "h8": "dark"},
        "bottom_files_are_a_through_h": geometry["orientation"]["bottom_files_left_to_right"] == list("abcdefgh"),
        "left_ranks_are_1_through_8": geometry["orientation"]["left_ranks_bottom_to_top"] == list(range(1, 9)),
        # Far-rank anchors are intentionally closer under perspective. 60 px is
        # still comfortably above the later sprite-registration tolerance.
        "square_centers_are_well_separated": minimum_center_distance > 60.0,
    }

    report = {
        "status": "passed" if all(checks.values()) else "failed",
        "checks": checks,
        "metrics": {
            "square_count": len(squares),
            "grid_intersection_count": len(intersections),
            "minimum_center_distance_px": round(minimum_center_distance, 3),
            "playable_area_px2": round(playable_area, 3),
            "sum_of_square_areas_px2": round(square_area_sum, 3),
        },
        "files": {
            "clean": {"path": str(CLEAN_PATH.relative_to(ROOT)).replace("\\", "/"), "sha256": sha256(CLEAN_PATH)},
            "debug": {"path": str(DEBUG_PATH.relative_to(ROOT)).replace("\\", "/"), "sha256": sha256(DEBUG_PATH)},
            "geometry": {"path": str(GEOMETRY_PATH.relative_to(ROOT)).replace("\\", "/"), "sha256": sha256(GEOMETRY_PATH)},
        },
        "comic_rendered": False,
        "piece_count": 0,
    }
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    if report["status"] != "passed":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
