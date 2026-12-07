#!/usr/bin/env python3
"""Turn an official 512px app icon into a uniform 64x64 SVG tile.

Examples:
    python3 official_brand_tile.py --source feishu-512.png --name feishu
    python3 official_brand_tile.py --query "飞书" --name feishu --country cn
    python3 official_brand_tile.py --query "Slack" --name slack --country us --match Slack

The artwork is traced, not redrawn. Internal composition and colors stay intact;
only the outer 64px tile, 22% radius and optional hairline are unified.

Dependencies: Pillow, vtracer. Network is needed for --query.
Trademarks remain with their owners; use for identification only.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
import tempfile
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image

USER_AGENT = "svg-assets/1.0 (+https://github.com/Ronalci/svg-assets)"
TILE_RADIUS = 14.2  # 22.2% of 64
TRACE_SIZE = 192


def _get_json(url: str) -> dict:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def search_apps(query: str, country: str, limit: int = 8) -> list[dict]:
    params = urllib.parse.urlencode(
        {
            "media": "software",
            "entity": "software",
            "limit": str(limit),
            "country": country,
            "term": query,
        }
    )
    data = _get_json(f"https://itunes.apple.com/search?{params}")
    return data.get("results", [])


def choose_app(results: list[dict], app_id: str | None, match: str | None) -> dict:
    if app_id:
        for item in results:
            if str(item.get("trackId")) == str(app_id):
                return item
        raise SystemExit(f"no result with trackId={app_id}")
    if match:
        for item in results:
            if match.lower() in (item.get("trackName") or "").lower():
                return item
    if results:
        return results[0]
    raise SystemExit("no App Store result")


def download(url: str, dest: Path) -> None:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=60) as response:
        dest.write_bytes(response.read())


def flatten_square(source: Path) -> Image.Image:
    image = Image.open(source).convert("RGBA")
    side = min(image.width, image.height)
    left = (image.width - side) // 2
    top = (image.height - side) // 2
    image = image.crop((left, top, left + side, top + side))
    canvas = Image.new("RGBA", image.size, (255, 255, 255, 255))
    canvas.alpha_composite(image)
    return canvas.convert("RGB").resize(
        (TRACE_SIZE, TRACE_SIZE), Image.Resampling.LANCZOS
    )


def trace_body(source: Path, work: Path) -> str:
    try:
        import vtracer  # type: ignore
    except ImportError:
        raise SystemExit(
            "vtracer is required: python3 -m pip install vtracer\n"
            "If you only need PNG tiles, keep the 512px source and skip this script."
        )

    config = vtracer.Config(
        mode="spline",
        filter_speckle=1,
        color_precision=7,
        layer_difference=12,
        path_precision=1,
        optimize=2,
    )
    traced = work / "traced.svg"
    vtracer.convert_file(str(source), str(traced), config)
    text = traced.read_text(encoding="utf-8")
    body = re.sub(r"^.*?<svg[^>]*>", "", text, flags=re.S)
    body = re.sub(r"</svg>\s*$", "", body, flags=re.S)
    return body.strip()


def wrap_tile(body: str, name: str, label: str, slug: str) -> str:
    tile_id = f"tile-{slug}"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64" role="img" aria-labelledby="title">
<title>{html.escape(label)}</title>
<defs><clipPath id="{tile_id}"><rect width="64" height="64" rx="{TILE_RADIUS}"/></clipPath></defs>
<g clip-path="url(#{tile_id})">
<g transform="scale(.3333333333)">{body}</g>
</g>
<rect x=".55" y=".55" width="62.9" height="62.9" rx="13.65" fill="none" stroke="#201f1b" stroke-opacity=".14" stroke-width="1.1"/>
</svg>
'''


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--query", help="App Store search term")
    parser.add_argument("--country", default="cn", help="App Store country code")
    parser.add_argument("--app-id", help="exact App Store trackId")
    parser.add_argument("--match", help="substring to match in trackName")
    parser.add_argument("--source", type=Path, help="local official 512px PNG")
    parser.add_argument("--name", help="output slug, e.g. feishu")
    parser.add_argument("--label", help="title shown in SVG; defaults to name")
    parser.add_argument("--out", type=Path, default=Path("brand-icons"))
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    if not args.name:
        parser.error("--name is required")
    slug = re.sub(r"[^a-z0-9-]+", "-", args.name.lower()).strip("-")
    if not slug:
        parser.error("--name must contain latin letters or digits")
    if not args.source and not args.query:
        parser.error("provide --source or --query")

    args.out.mkdir(parents=True, exist_ok=True)
    destination = args.out / f"{slug}.svg"
    if destination.exists() and not args.overwrite:
        parser.error(f"{destination} exists; pass --overwrite to replace it")

    with tempfile.TemporaryDirectory(prefix="brand-tile-") as td:
        work = Path(td)
        source = args.source
        label = args.label or args.name
        if source is None:
            results = search_apps(args.query, args.country)
            app = choose_app(results, args.app_id, args.match)
            label = args.label or app.get("trackName") or args.name
            artwork = app.get("artworkUrl512") or app.get("artworkUrl100")
            if not artwork:
                raise SystemExit("result has no artwork URL")
            print(f"source: {app.get('trackName')} ({app.get('trackId')})")
            source = work / f"{slug}-512.png"
            download(artwork, source)

        square = flatten_square(source)
        square_path = work / f"{slug}-192.png"
        square.save(square_path)
        body = trace_body(square_path, work)
        svg = wrap_tile(body, args.name, label, slug)
        ET.fromstring(svg)
        destination.write_text(svg, encoding="utf-8")

    print(f"wrote {destination} ({destination.stat().st_size} bytes)")
    print("Trademarks remain with their owners; use for identification only.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except urllib.error.URLError as error:
        print(f"network error: {error}", file=sys.stderr)
        raise SystemExit(1)
