# Ready-to-Paste Codex Cloud Continuation Prompt

Work in `coachdinosaur/cddigital_assets2` on branch `agent/ten-marketing-comics` and continue the ten-comic campaign without depending on any laptop files.

Read `README.md`, `campaign/brief.md`, `campaign/manifest.json`, and `campaign/ASSET_PROVENANCE.md` before changing anything. Treat `campaign/manifest.json` as the exact-copy source of truth. Keep all exports at 1080×1350 PNG.

Critical character rule: Coach Dinosaur is the HUMAN anime-style male coach shown in `assets/references/coach-dinosaur-human.png`—spiky dark hair, white polo, navy trousers. Never portray him as a dinosaur, reptile, animal mascot, costume, or anthropomorphic character. Leo must remain visibly white/light-skinned with brown hair. Mia and all three outfits must remain consistent with `assets/artwork/character-anchor.png`.

Generated artwork must remain text-free. Do not ask ImageGen to spell dialogue, claims, CTA copy, feature names, prices, or disclosures. Add all wording only through `scripts/render_campaign.py` using the manifest. Do not add subscription prices.

Run:

```bash
python3 -m pip install -r requirements.txt
python3 scripts/render_campaign.py
python3 scripts/validate_campaign.py
```

Confirm that the branch contains exactly 10 pre-launch exports, 10 Google Play exports, two contact sheets, captions, alt text, source artwork, and validation hashes. Review contact sheets for cast consistency, legibility, child-safe tone, official Google Play badge use, exact trial wording, and the universal Android/plan/connectivity disclosure. Keep videos, audio, `node_modules`, private app source, backend details, credentials, unrelated campaigns, and any nested marketing-video project out of this repository.

Commit only campaign-related changes and update the existing draft PR rather than opening a duplicate.

