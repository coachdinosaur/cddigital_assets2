# Coach Dinosaur Board Approval Gate

This folder contains **only the reusable empty board foundation**. No comic and
no chess pieces are included at this stage.

## Approval assets

- `assets/board/coach-dinosaur-empty-board-3d.png` — clean board to approve
- `assets/board/coach-dinosaur-empty-board-3d-debug.png` — 64-square placement proof
- `assets/board/board-geometry.json` — exact square polygons and centers
- `validation/board-report.json` — automated geometry validation

## Coordinate contract

The board is shown from White's side:

- files `a` through `h` run left to right along the bottom
- ranks `1` through `8` run bottom to top
- `a1` is the dark bottom-left square
- `h1` is light, `a8` is light, and `h8` is dark

Later pieces must be placed from an explicit FEN or square list. Each piece's
base-center is registered to the square center stored in `board-geometry.json`.
The image model must not invent or position pieces.

## Rebuild and validate

```powershell
python scripts/render_board.py --font path/to/Inter-Bold.ttf
python scripts/validate_board.py
```

Comic 1 begins only after the clean board is approved.
