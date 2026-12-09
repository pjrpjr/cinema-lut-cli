"""Unit tests for cinema_lut.py and Node CLI parity."""

from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path

import cinema_lut


def parse_cube_file(text: str):
    headers = {}
    triplets = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("TITLE "):
            headers["TITLE"] = line[len("TITLE ") :].strip()
        elif line.startswith("LUT_3D_SIZE "):
            headers["LUT_3D_SIZE"] = int(line.split()[1])
        elif line.startswith("DOMAIN_MIN "):
            headers["DOMAIN_MIN"] = [float(v) for v in line.split()[1:]]
        elif line.startswith("DOMAIN_MAX "):
            headers["DOMAIN_MAX"] = [float(v) for v in line.split()[1:]]
        else:
            parts = line.split()
            if len(parts) != 3:
                raise AssertionError(f"Invalid LUT triplet line: {line!r}")
            triplets.append(tuple(float(v) for v in parts))
    return headers, triplets


class TestCinemaLut(unittest.TestCase):
    EXPECTED_PRESETS = {
        "tokyo-neon",
        "portra-400",
        "golden-silk",
        "teal-orange",
        "velvet-noir",
        "seoul-glass",
    }

    def test_all_six_presets_registered(self):
        self.assertEqual(set(cinema_lut.PRESETS.keys()), self.EXPECTED_PRESETS)

    def test_size_17_headers_line_counts_and_bounds(self):
        for slug in sorted(self.EXPECTED_PRESETS):
            with self.subTest(preset=slug):
                text = cinema_lut.generate_cube_text(slug, size=17)
                headers, triplets = parse_cube_file(text)
                self.assertIn("TITLE", headers)
                self.assertTrue(headers["TITLE"].startswith('"'))
                self.assertTrue(headers["TITLE"].endswith('"'))
                self.assertEqual(headers["LUT_3D_SIZE"], 17)
                self.assertEqual(headers["DOMAIN_MIN"], [0.0, 0.0, 0.0])
                self.assertEqual(headers["DOMAIN_MAX"], [1.0, 1.0, 1.0])
                self.assertEqual(len(triplets), 17**3)
                self.assertEqual(len(triplets), 4913)
                for r, g, b in triplets:
                    self.assertGreaterEqual(r, 0.0)
                    self.assertLessEqual(r, 1.0)
                    self.assertGreaterEqual(g, 0.0)
                    self.assertLessEqual(g, 1.0)
                    self.assertGreaterEqual(b, 0.0)
                    self.assertLessEqual(b, 1.0)

    def test_size_33_cube_count(self):
        text = cinema_lut.generate_cube_text("portra-400", size=33)
        headers, triplets = parse_cube_file(text)
        self.assertEqual(headers["LUT_3D_SIZE"], 33)
        self.assertEqual(len(triplets), 33**3)
        self.assertEqual(len(triplets), 35937)

    def test_intensity_zero_is_identity_and_red_fastest_order(self):
        text = cinema_lut.generate_cube_text("tokyo-neon", size=5, intensity=0.0)
        headers, triplets = parse_cube_file(text)
        self.assertEqual(headers["LUT_3D_SIZE"], 5)
        self.assertEqual(len(triplets), 125)
        # Index 0 -> (0, 0, 0), Index 1 -> (0.25, 0, 0), Index 4 -> (1, 0, 0), Index 5 -> (0, 0.25, 0)
        self.assertEqual(triplets[0], (0.0, 0.0, 0.0))
        self.assertEqual(triplets[1], (0.25, 0.0, 0.0))
        self.assertEqual(triplets[4], (1.0, 0.0, 0.0))
        self.assertEqual(triplets[5], (0.0, 0.25, 0.0))
        self.assertEqual(triplets[-1], (1.0, 1.0, 1.0))

    def test_presets_produce_distinct_color_grades(self):
        mid = (0.5, 0.4, 0.35)
        outputs = {}
        for slug, spec in cinema_lut.PRESETS.items():
            out = cinema_lut.transform_rgb(*mid, spec)
            self.assertNotEqual(out, mid)
            outputs[slug] = tuple(round(c, 4) for c in out)
        self.assertEqual(len(set(outputs.values())), len(self.EXPECTED_PRESETS))

    def test_cli_writes_file_and_all_mode(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_path = Path(tmp) / "portra400.cube"
            rc = cinema_lut.main(
                ["--preset", "portra-400", "--size", "17", "-o", str(out_path)]
            )
            self.assertEqual(rc, 0)
            self.assertTrue(out_path.exists())
            headers, triplets = parse_cube_file(out_path.read_text(encoding="utf-8"))
            self.assertEqual(headers["LUT_3D_SIZE"], 17)
            self.assertEqual(len(triplets), 4913)

            all_dir = Path(tmp) / "all_luts"
            rc_all = cinema_lut.main(["--all", "--size", "17", "--out-dir", str(all_dir)])
            self.assertEqual(rc_all, 0)
            written = sorted(p.name for p in all_dir.glob("*.cube"))
            self.assertEqual(len(written), 6)

    def test_python_and_node_cli_parity(self):
        node_bin = Path(__file__).resolve().parent / "bin" / "cinema-lut.mjs"
        if not node_bin.exists():
            self.skipTest("Node CLI binary not present")
        with tempfile.TemporaryDirectory() as tmp:
            py_out = Path(tmp) / "py_tokyo.cube"
            js_out = Path(tmp) / "js_tokyo.cube"
            cinema_lut.write_cube_file("tokyo-neon", py_out, size=17)
            proc = subprocess.run(
                ["node", str(node_bin), "--preset", "tokyo-neon", "--size", "17", "-o", str(js_out)],
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertIn("4913 entries", proc.stdout)
            py_headers, py_triplets = parse_cube_file(py_out.read_text(encoding="utf-8"))
            js_headers, js_triplets = parse_cube_file(js_out.read_text(encoding="utf-8"))
            self.assertEqual(py_headers, js_headers)
            self.assertEqual(len(py_triplets), len(js_triplets))
            for a, b in zip(py_triplets, js_triplets):
                for ca, cb in zip(a, b):
                    self.assertAlmostEqual(ca, cb, places=5)


if __name__ == "__main__":
    unittest.main()
