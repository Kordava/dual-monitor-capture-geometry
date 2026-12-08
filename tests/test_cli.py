"""Verify dual-monitor-capture-geometry through its installed CLI."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path



def command(*args, expected=0, input=None, cwd=None):
    """Run the installed command and require the expected exit status."""
    result = subprocess.run(["dual-monitor-capture-geometry", *args], input=input, text=True, cwd=cwd,
                            capture_output=True, timeout=12)
    if result.returncode != expected:
        raise AssertionError(f"status {result.returncode}: {result.stderr}")
    return result


class CommandTests(unittest.TestCase):
    """Exercise the external command and its resulting state."""


    def test_pixels_at_translated_edges(self):
        """Check two layouts and their independent corner offsets in the PPM."""
        scenes = [
            ([{"x": -3, "y": 0, "width": 3, "height": 2, "marker": [0, 0]},
              {"x": 0, "y": 0, "width": 4, "height": 2, "marker": [3, 1]}], [-3, 0], 7, 2),
            ([{"x": 1, "y": -3, "width": 2, "height": 3, "marker": [0, 0]},
              {"x": 1, "y": 0, "width": 6, "height": 2, "marker": [5, 1]}], [1, -3], 6, 5),
        ]
        with tempfile.TemporaryDirectory() as work:
            layout = Path(work) / "screens.json"
            picture = Path(work) / "capture.ppm"
            for screens, origin, width, height in scenes:
                layout.write_text(json.dumps(screens))
                self.assertEqual(json.loads(command(layout, picture).stdout),
                                 {"origin": origin, "width": width, "height": height})
                header, shape, maximum, data = picture.read_bytes().split(b"\n", 3)
                self.assertEqual((header, shape, maximum), (b"P6", f"{width} {height}".encode(), b"255"))
                self.assertEqual(len(data), width * height * 3)
                self.assertEqual(data[:3], b"\xff\x00\x00")
                self.assertEqual(data[-3:], b"\x00\xff\x00")
        print("Capture origins [-3, 0] and [1, -3] include both corner markers.")


if __name__ == "__main__":
    unittest.main()
