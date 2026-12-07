#!/usr/bin/env python3
"""Render SVG marks at real UI sizes and produce a visual + ASCII proof.

Examples:
    python3 svg_audit.py mark.svg
    python3 svg_audit.py mark.svg avatar.svg --sizes 16,24,32,52 --circle

The sheet shows actual-size light/dark renders and a zoomed light render.
ASCII output at 16/24px makes merged strokes and disappearing details obvious.

Rasterizer order: cairosvg -> macOS qlmanage -> rsvg-convert.
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageOps

LIGHT = (250, 249, 247, 255)
DARK = (32, 32, 30, 255)
INK = (32, 32, 30, 255)
MUTED = (112, 108, 100, 255)


def _load_font(size: int = 14) -> ImageFont.ImageFont:
    for path in (
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/Helvetica.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                pass
    return ImageFont.load_default()


def _render_cairosvg(source: Path, target: int, out: Path) -> bool:
    try:
        import cairosvg  # type: ignore
    except ImportError:
        return False
    cairosvg.svg2png(
        url=str(source), write_to=str(out), output_width=target, output_height=target
    )
    return True


def _render_qlmanage(source: Path, target: int, tmp: Path) -> Path | None:
    if not shutil.which("qlmanage"):
        return None
    result = subprocess.run(
        ["qlmanage", "-t", "-s", str(target), "-o", str(tmp), str(source)],
        capture_output=True,
        text=True,
        timeout=90,
    )
    candidate = tmp / f"{source.name}.png"
    if result.returncode == 0 and candidate.exists():
        return candidate
    return None


def _render_rsvg(source: Path, target: int, out: Path) -> bool:
    if not shutil.which("rsvg-convert"):
        return False
    subprocess.run(
        ["rsvg-convert", "-w", str(target), "-h", str(target), "-o", str(out), str(source)],
        check=True,
        capture_output=True,
        timeout=90,
    )
    return True


def inject_background(svg: str, color: tuple[int, int, int, int]) -> str:
    fill = "#%02x%02x%02x" % color[:3]
    rect = (
        f'<rect x="-10000" y="-10000" width="20000" height="20000" fill="{fill}"/>'
    )
    return re.sub(r"(<svg\b[^>]*>)", r"\1" + rect, svg, count=1)


def rasterize(svg_path: Path, target: int, dark: bool) -> Image.Image:
    source_text = svg_path.read_text(encoding="utf-8")
    ET.fromstring(source_text)
    if dark and "currentColor" in source_text:
        source_text = source_text.replace("currentColor", "#ffffff")

    with tempfile.TemporaryDirectory(prefix="svg-audit-") as td:
        tmp = Path(td)
        work = tmp / f"{svg_path.stem}-{'dark' if dark else 'light'}.svg"
        work.write_text(source_text, encoding="utf-8")
        png = tmp / "render.png"
        if not _render_cairosvg(work, target, png):
            # Quick Look always rasterizes onto opaque white, so bake the target
            # background into the SVG before thumbnailing.
            work.write_text(
                inject_background(source_text, DARK if dark else LIGHT),
                encoding="utf-8",
            )
            ql = _render_qlmanage(work, target, tmp)
            if ql is not None:
                png = ql
            elif not _render_rsvg(work, target, png):
                raise RuntimeError(
                    "No SVG rasterizer found. Install cairosvg (`python3 -m pip install cairosvg`) "
                    "or rsvg-convert, or run on macOS with qlmanage. qlmanage may need to run "
                    "outside a restricted sandbox with Quick Look access."
                )
        image = Image.open(png).convert("RGBA")
    return trim_to_ink(image, DARK if dark else LIGHT)


def trim_to_ink(image: Image.Image, background: tuple[int, int, int, int]) -> Image.Image:
    alpha = image.getchannel("A")
    if alpha.getextrema()[0] < 250:
        box = alpha.getbbox()
    else:
        flat = image.convert("RGB")
        canvas = Image.new("RGB", flat.size, background[:3])
        box = ImageChops.difference(flat, canvas).getbbox()
    return image.crop(box) if box else image


def fit_box(image: Image.Image, size: int) -> Image.Image:
    """Scale to fit inside a square box without changing aspect ratio."""
    size = max(1, size)
    return ImageOps.contain(image, (size, size), Image.Resampling.LANCZOS)


def fit_height(image: Image.Image, height: int) -> Image.Image:
    """Scale to an exact height; width follows the asset aspect ratio."""
    height = max(1, height)
    width = max(1, round(image.width * height / image.height))
    return image.resize((width, height), Image.Resampling.LANCZOS)


def mark_luma(image: Image.Image, background: tuple[int, int, int, int]) -> tuple[float, int]:
    pixels = list(image.convert("RGB").getdata())
    distinct = []
    for red, green, blue in pixels:
        distance = (
            (red - background[0]) ** 2
            + (green - background[1]) ** 2
            + (blue - background[2]) ** 2
        ) ** 0.5
        if distance > 32:
            distinct.append(0.2126 * red + 0.7152 * green + 0.0722 * blue)
    if not distinct:
        return 0.0, 0
    return sum(distinct) / len(distinct), len(distinct)


def ascii_preview(image: Image.Image, px: int, dark: bool) -> str:
    body = fit_box(image, px)
    canvas = Image.new("RGBA", (px, px), DARK if dark else LIGHT)
    canvas.alpha_composite(body, ((px - body.width) // 2, (px - body.height) // 2))
    gray = canvas.convert("L")
    rows = []
    for y in range(px):
        line = ""
        for x in range(px):
            value = gray.getpixel((x, y))
            if dark:
                line += "#" if value > 200 else "+" if value > 150 else "." if value > 100 else " "
            else:
                line += "#" if value < 80 else "+" if value < 170 else "." if value < 235 else " "
        rows.append(line)
    return "\n".join(rows)


def circle_tile(image: Image.Image, px: int, background: tuple[int, int, int, int]) -> Image.Image:
    tile = Image.new("RGBA", (px, px), background)
    mask = Image.new("L", (px, px), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, px - 1, px - 1), fill=255)
    tile.putalpha(mask)
    body = fit_box(image, round(px * 0.7))
    tile.alpha_composite(body, ((px - body.width) // 2, (px - body.height) // 2))
    return tile


def make_sheet(
    renders: dict[tuple[float, bool], Image.Image],
    sizes: list[float],
    zoom: int,
    title: str,
) -> Image.Image:
    font = _load_font(13)
    small = _load_font(11)
    pad = 16
    gap = 18
    label_w = 54
    actual_images = {
        size: fit_height(renders[(size, False)], round(size)) for size in sizes
    }
    zoom_images = {
        size: fit_height(renders[(size, False)], round(size * zoom)) for size in sizes
    }
    actual_w = int(
        max([48, max(sizes), *(image.width for image in actual_images.values())])
    )
    zoom_w = int(max([48, *(image.width for image in zoom_images.values())]))
    row_h = int(max(zoom_w + 34, max(sizes) + 34))
    width = int(pad * 2 + label_w + actual_w * 2 + zoom_w + gap * 4)
    height = int(pad * 2 + 28 + row_h * len(sizes))

    sheet = Image.new("RGBA", (width, height), (255, 255, 255, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text((pad, pad), title, fill=INK, font=font)
    draw.text((pad, pad + 18), "actual 1x", fill=MUTED, font=small)
    draw.text((pad + label_w + actual_w + gap, pad + 18), "dark 1x", fill=MUTED, font=small)
    draw.text(
        (pad + label_w + (actual_w + gap) * 2, pad + 18),
        f"light {zoom}x",
        fill=MUTED,
        font=small,
    )

    y = pad + 34
    for size in sizes:
        row_mid = y + row_h // 2
        draw.text((pad, row_mid - 8), f"{size:g}px", fill=INK, font=font)

        def paste(cell_x: int, cell_w: int, image: Image.Image, bg: tuple[int, int, int, int]) -> None:
            cell = Image.new("RGBA", (cell_w, row_h), (255, 255, 255, 255))
            block = Image.new("RGBA", (cell_w, row_h - 18), bg)
            cell.alpha_composite(block, (0, 0))
            cell.alpha_composite(
                image,
                ((cell_w - image.width) // 2, (row_h - 18 - image.height) // 2),
            )
            sheet.alpha_composite(cell, (cell_x, y))

        light = renders[(size, False)]
        dark = renders[(size, True)]
        x0 = pad + label_w
        paste(x0, actual_w, actual_images[size], LIGHT)
        paste(
            x0 + actual_w + gap,
            actual_w,
            fit_height(dark, round(size)),
            DARK,
        )
        paste(
            x0 + (actual_w + gap) * 2,
            zoom_w,
            zoom_images[size],
            LIGHT,
        )
        y += row_h
    return sheet


def audit(path: Path, sizes: list[float], zoom: int, circle: bool, ascii_sizes: list[float]) -> Path:
    renders: dict[tuple[float, bool], Image.Image] = {}
    for size in sizes:
        for dark in (False, True):
            renders[(size, dark)] = rasterize(path, max(256, round(size * 8)), dark)

    warning = ""
    dark_luma, dark_pixels = mark_luma(
        fit_box(renders[(sizes[-1], True)], 128), DARK
    )
    if dark_pixels == 0:
        warning = (
            "\n  warning: dark render has no pixels distinct from the background; "
            "the asset likely uses explicit black fills and does not invert."
        )
    elif dark_luma < 90:
        warning = (
            f"\n  warning: dark render is very dark (mean luma {dark_luma:.0f}); "
            "the asset may use explicit black fills and not invert."
        )

    sheet = make_sheet(renders, sizes, zoom, path.name)
    if circle:
        tile_size = 128
        tiles = [
            circle_tile(renders[(sizes[-1], True)], tile_size, DARK)
            for _ in range(1)
        ]
        strip = Image.new("RGBA", (sheet.width, tile_size + 40), (255, 255, 255, 255))
        ImageDraw.Draw(strip).text((16, 12), "circle crop", fill=MUTED, font=_load_font(11))
        for index, tile in enumerate(tiles):
            strip.alpha_composite(tile, (16 + index * (tile_size + 20), 30))
        merged = Image.new(
            "RGBA", (sheet.width, sheet.height + strip.height), (255, 255, 255, 255)
        )
        merged.alpha_composite(sheet, (0, 0))
        merged.alpha_composite(strip, (0, sheet.height))
        sheet = merged

    output = path.with_name(f"{path.stem}-audit.png")
    sheet.convert("RGB").save(output)

    print(f"\n{path} -> {output}{warning}")
    for px in ascii_sizes:
        rounded = round(px)
        print(f"\n  {px:g}px light (# + . space):")
        print(
            "\n".join(
                "  " + line
                for line in ascii_preview(renders[(px, False)], rounded, False).splitlines()
            )
        )
        print(f"\n  {px:g}px dark:")
        print(
            "\n".join(
                "  " + line
                for line in ascii_preview(renders[(px, True)], rounded, True).splitlines()
            )
        )
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("svg", nargs="+", type=Path)
    parser.add_argument("--sizes", default="16,24,32,52")
    parser.add_argument("--zoom", type=int, default=6)
    parser.add_argument("--circle", action="store_true", help="add a circular crop preview")
    parser.add_argument("--ascii-sizes", default="16,24")
    parser.add_argument("--no-ascii", action="store_true")
    args = parser.parse_args()

    sizes = sorted({float(value) for value in args.sizes.split(",") if value.strip()})
    ascii_sizes = [] if args.no_ascii else [
        float(value) for value in args.ascii_sizes.split(",") if value.strip()
    ]
    ascii_sizes = [size for size in ascii_sizes if size in sizes]

    for path in args.svg:
        if not path.exists():
            print(f"missing: {path}", file=sys.stderr)
            return 1
        audit(path, sizes, max(1, args.zoom), args.circle, ascii_sizes)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
