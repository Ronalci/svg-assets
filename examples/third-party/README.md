# Third-party Icons

This directory deliberately does **not** contain the 24 platform SVGs used in the sample integration section.

Platform icons are trademarks. Bundling vectorized copies in an MIT-licensed repository would make it look like the repository grants redistribution rights. Instead:

- `manifest.json` records the platforms, App Store queries, countries, and shared tile parameters.
- `scripts/official_brand_tile.py` regenerates each icon from the official 512px App Store artwork.

No page screenshot is included, so the repository does not carry a specific product page together with third-party marks.

## Generate

```bash
python3 scripts/official_brand_tile.py \
  --query "Slack" --name slack --country us \
  --out /tmp/brand-tiles
```

Verify the printed `trackName` matches the intended app before using the result. For Chinese platforms without an App Store listing, use the official press kit or brand resource page.

## Shared tile

| Parameter | Value |
| --- | --- |
| Canvas | `64 × 64` |
| Radius | `14.2` (22.2%) |
| Source | official 512px artwork, center-cropped |
| Display | 24px in source cards, 28px in the "more sources" row |
| Hairline | `#201f1b` at 14% opacity, 1.1px |

Do not recolor a platform's internal mark, flatten it to one color, or replace it with a hand-drawn approximation. Unify only the outer tile.

## Trademark notice

All platform names and logos are trademarks of their respective owners. Use them only to identify integrations, not to imply endorsement or partnership. Do not redistribute the generated SVGs as a standalone icon pack.
