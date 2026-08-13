# Coach Dinosaur: 10-Comic Campaign Kit

Public, curated production kit for ten four-panel marketing comics for the Coach Dinosaur Android chess-training app. The kit separates generated, text-free story art from deterministic typography and UI composition so every claim, caption, CTA, and disclosure remains exact and reproducible.

## Campaign output

- 10 pre-launch PNGs and 10 Google Play PNGs
- 1080 × 1350 px portrait, four panels per comic
- Human Coach Dinosaur, Mia, and light-skinned Leo
- Navy chessboard backdrop, mint/teal highlights, amber accents, bold white typography
- Exact inventory claims only where supplied by the campaign brief
- No subscription prices
- Android, plan-access, sign-in, and connection disclosure on every export

Final files use stable names such as:

- `outputs/prelaunch/comic-01-endgame-prelaunch.png`
- `outputs/playstore/comic-01-endgame-playstore.png`

The complete naming map and exact copy live in [`campaign/manifest.json`](campaign/manifest.json).

The human Coach Dinosaur identity is anchored to `assets/references/coach-dinosaur-human.png`; the green dinosaur/king image is the app mark, not the coach character. Source artwork is normalized to a 1000 × 1000 indexed PNG and final campaign files remain full 1080 × 1350 PNGs.

## Reproduce

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/render_campaign.py
python scripts/validate_campaign.py
```

Or run `make campaign` after installing the dependency.

The renderer produces all 20 exports, two contact sheets, captions, alt text, and validation hashes. It does not call an image model. Generated art is intentionally stored as text-free source under `assets/artwork/`.

## Repository map

| Path | Purpose |
|---|---|
| `campaign/brief.md` | Creative, audience, legal, and publishing rules |
| `campaign/manifest.json` | Exact dialogue, claims, captions, alt text, file names, and asset mapping |
| `campaign/CLOUD_CONTINUATION_PROMPT.md` | Ready-to-paste handoff for a separate Codex Cloud task |
| `assets/references/` | Curated, re-encoded app screenshots and the repository-backed human coach reference |
| `assets/brand/` | Re-encoded app mark and official Google Play badge |
| `assets/artwork/` | Character anchor and ten text-free ImageGen story sheets |
| `fonts/`, `licenses/` | Inter font files and their SIL Open Font License |
| `scripts/render_campaign.py` | Deterministic 1080 × 1350 compositor |
| `scripts/validate_campaign.py` | Dimensions, count, copy, metadata, and exclusion checks |
| `outputs/` | Twenty final PNGs and two contact sheets |

## Curation boundary

This repository intentionally excludes videos, audio, `node_modules`, private application source, backend details, credentials, unrelated campaigns, and the nested marketing-video project. Source provenance is documented in [`campaign/ASSET_PROVENANCE.md`](campaign/ASSET_PROVENANCE.md).

## Brand and licensing

Inter is included under the SIL Open Font License in `licenses/Inter-LICENSE.txt`. The Google Play badge and Coach Dinosaur brand assets are not covered by the font license; use them only for this campaign and in accordance with the applicable Google Play brand guidance. See [`LICENSES.md`](LICENSES.md).
