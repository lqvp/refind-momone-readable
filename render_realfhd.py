#!/usr/bin/env python3
"""Render a close approximation of the configured real-machine FHD rEFInd menu.

This is not a photograph or a QEMU capture. It uses the theme files in this
repository and the layout constants from rEFInd 0.14.2, with QEMU-only test
artifacts removed: four OS entries, four tools, a 1 GiB ESP name, and timeout 5.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageStat

ROOT = Path(__file__).resolve().parent
WIDTH, HEIGHT = 1920, 1080
BIG_ICON_SIZE = 128
SMALL_ICON_SIZE = 64
TILE_XSPACING = 8
TILE_YSPACING = 16
BIG_TILE = BIG_ICON_SIZE * 9 // 8
SMALL_TILE = SMALL_ICON_SIZE * 4 // 3
ROW0_Y = HEIGHT // 2 - BIG_TILE // 2
ROW1_Y = ROW0_Y + BIG_TILE + TILE_YSPACING
TEXT_Y = ROW1_Y + SMALL_TILE + TILE_YSPACING
FONT_CELL_WIDTH = 8
FONT_HEIGHT = 14
FONT_CANDIDATES = (
    Path("/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf"),
    Path("/usr/share/fonts/TTF/LiberationMono-Regular.ttf"),
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"),
    Path("/usr/share/fonts/TTF/DejaVuSansMono.ttf"),
)
RESAMPLING = Image.Resampling.LANCZOS

# Entry order observed in the real-machine photograph, with the unintended
# fallback/unknown fifth entry removed.
OS_ICONS = (
    "base-icons/os_win8.png",
    "vmlinuz-linux-pf.png",
    "vmlinuz-linux.png",
    "vmlinuz-linux-lts.png",
)
TOOL_ICONS = (
    "func_shutdown.png",
    "func_reset.png",
    "func_firmware.png",
    "func_exit.png",
)
SELECTED_TITLE = "Boot vmlinuz-linux-pf from 1 GiB FAT volume"
TIMEOUT_TEXT = "Automatic boot in 5 seconds"
HINT1 = "Use arrow keys to move cursor; Enter to boot;"
HINT2 = "Insert, Tab, or F2 for more options; Esc or Backspace to refresh"


def row_x(tile_size: int, count: int) -> tuple[int, ...]:
    start = (WIDTH + TILE_XSPACING - (tile_size + TILE_XSPACING) * count) // 2
    return tuple(start + index * (tile_size + TILE_XSPACING) for index in range(count))


def load_icon(name: str, size: int) -> Image.Image:
    path = ROOT / name if name.startswith("base-icons/") else ROOT / "improved" / "icons" / name
    with Image.open(path) as source:
        return source.convert("RGBA").resize((size, size), RESAMPLING)


def draw_entry(canvas: Image.Image, icon: Image.Image, x: int, y: int, tile: int, badge: Image.Image | None) -> None:
    offset = (tile - icon.width) // 2
    canvas.alpha_composite(icon, (x + offset, y + offset))
    if badge is not None and badge.width + 8 < icon.width:
        badge_x = x + offset + icon.width - 8 - badge.width
        badge_y = y + offset + icon.height - 8 - badge.height
        canvas.alpha_composite(badge, (badge_x, badge_y))


def mono_text_width(text: str) -> int:
    return len(text) * FONT_CELL_WIDTH


def load_refind_font() -> ImageFont.ImageFont:
    for path in FONT_CANDIDATES:
        if path.is_file():
            return ImageFont.truetype(str(path), 14)
    return ImageFont.load_default()


def draw_refind_text(canvas: Image.Image, text: str, y: int) -> None:
    """Approximate rEFInd's 8x14 Liberation Mono cell font at widths below 1921."""
    x = (WIDTH - mono_text_width(text)) // 2
    strip = canvas.crop((x, y, x + mono_text_width(text), y + FONT_HEIGHT + 4)).convert("RGB")
    brightness = sum(ImageStat.Stat(strip).mean) / 3
    color = (255, 255, 255, 255) if brightness < 128 else (0, 0, 0, 255)
    draw = ImageDraw.Draw(canvas)
    font = load_refind_font()
    for index, char in enumerate(text):
        draw.text((x + index * FONT_CELL_WIDTH, y), char, font=font, fill=color)


def render() -> Image.Image:
    with Image.open(ROOT / "improved" / "background.png") as source:
        canvas = source.convert("RGBA").resize((WIDTH, HEIGHT), RESAMPLING)

    badge = load_icon("vol_internal.png", BIG_ICON_SIZE // 4)
    for name, x in zip(OS_ICONS, row_x(BIG_TILE, len(OS_ICONS)), strict=True):
        draw_entry(canvas, load_icon(name, BIG_ICON_SIZE), x, ROW0_Y, BIG_TILE, badge)
    for name, x in zip(TOOL_ICONS, row_x(SMALL_TILE, len(TOOL_ICONS)), strict=True):
        draw_entry(canvas, load_icon(name, SMALL_ICON_SIZE), x, ROW1_Y, SMALL_TILE, None)

    draw_refind_text(canvas, SELECTED_TITLE, TEXT_Y)
    draw_refind_text(canvas, TIMEOUT_TEXT, TEXT_Y + FONT_HEIGHT + 4)
    draw_refind_text(canvas, HINT1, HEIGHT - FONT_HEIGHT * 3)
    draw_refind_text(canvas, HINT2, HEIGHT - FONT_HEIGHT * 2)
    return canvas.convert("RGB")


def main() -> None:
    output_dir = ROOT / "final-renders"
    output_dir.mkdir(exist_ok=True)
    full = output_dir / "a1-realistic-fhd.png"
    preview = output_dir / "a1_readable.jpg"
    image = render()
    image.save(full)
    image.resize((1600, 900), RESAMPLING).save(preview, quality=95)
    print(full)
    print(preview)


if __name__ == "__main__":
    main()
