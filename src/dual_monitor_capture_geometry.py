"""Compute a dual-monitor capture rectangle and mark edge pixels in a PPM."""
import argparse
import json
from pathlib import Path


def capture(screens, output):
    """Translate display-local markers into the enclosing capture raster."""
    if len(screens) != 2 or any(screen["width"] < 1 or screen["height"] < 1 for screen in screens):
        raise ValueError("expected two positive display rectangles")
    left = min(screen["x"] for screen in screens)
    top = min(screen["y"] for screen in screens)
    width = max(s["x"] + s["width"] for s in screens) - left
    height = max(s["y"] + s["height"] for s in screens) - top
    if width * height > 2_000_000:
        raise ValueError("synthetic capture exceeds pixel budget")
    pixels = bytearray(width * height * 3)
    for screen, color in zip(screens, (b"\xff\x00\x00", b"\x00\xff\x00")):
        x, y = screen["marker"]
        if not (0 <= x < screen["width"] and 0 <= y < screen["height"]):
            raise ValueError("marker must be inside the display")
        offset = ((screen["y"] + y - top) * width + screen["x"] + x - left) * 3
        pixels[offset:offset + 3] = color
    with output.open("wb") as stream:
        stream.write(f"P6\n{width} {height}\n255\n".encode() + pixels)
    return {"origin": [left, top], "width": width, "height": height}


def main():
    """Read two configured rectangles and save their synthetic capture."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("layout", type=Path)
    parser.add_argument("capture", type=Path)
    args = parser.parse_args()
    try:
        screens = json.loads(args.layout.read_text(encoding="utf-8"))
        print(json.dumps(capture(screens, args.capture)))
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.exit(2, f"{error}\n")
    return 0
