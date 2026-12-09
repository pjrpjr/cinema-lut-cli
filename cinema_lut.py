#!/usr/bin/env python3
"""Zero-dependency CLI to generate 17x17x17 & 33x33x33 .CUBE 3D LUTs
for CapCut, DaVinci Resolve, Premiere Pro, Final Cut Pro, and OBS.

Companion browser preview & AI portrait lighting studio:
https://zerobox.fastmesh.dev/app/ai-glow-remix?ref=gh_lut_cli
"""

from __future__ import annotations

import argparse
import math
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Sequence, Tuple

__version__ = "1.0.0"

RGB = Tuple[float, float, float]
Matrix3x3 = Tuple[RGB, RGB, RGB]


@dataclass(frozen=True)
class HueBand:
    """Smooth circular Gaussian selective color adjustment in HSL space."""

    center_deg: float
    width_deg: float
    hue_shift_deg: float
    sat_scale: float
    luma_shift: float


@dataclass(frozen=True)
class PresetSpec:
    """Mathematical 3D color-grading recipe for a cinema LUT preset."""

    slug: str
    title: str
    description: str
    contrast: float
    black_lift: float
    highlight_rolloff: float
    temp: float
    tint: float
    shadows: RGB
    midtones: RGB
    highlights: RGB
    matrix: Matrix3x3
    saturation: float
    vibrance: float
    hue_bands: Tuple[HueBand, ...]


IDENTITY_MATRIX: Matrix3x3 = (
    (1.0, 0.0, 0.0),
    (0.0, 1.0, 0.0),
    (0.0, 0.0, 1.0),
)


PRESETS: Dict[str, PresetSpec] = {
    "tokyo-neon": PresetSpec(
        slug="tokyo-neon",
        title="Cinema LUT - Tokyo Neon",
        description="Midnight cyberpunk streets: cobalt shadows, electric cyan highlights, neon magenta pop",
        contrast=0.38,
        black_lift=0.012,
        highlight_rolloff=0.12,
        temp=-0.18,
        tint=-0.05,
        shadows=(-0.035, -0.010, 0.055),
        midtones=(-0.012, 0.008, 0.025),
        highlights=(-0.015, 0.018, 0.032),
        matrix=(
            (1.03, -0.04, 0.01),
            (-0.02, 1.00, 0.02),
            (0.01, 0.03, 0.96),
        ),
        saturation=1.14,
        vibrance=0.22,
        hue_bands=(
            HueBand(325.0, 38.0, 6.0, 1.32, 0.030),
            HueBand(195.0, 42.0, -5.0, 1.28, 0.020),
            HueBand(12.0, 28.0, -6.0, 1.18, 0.010),
        ),
    ),
    "portra-400": PresetSpec(
        slug="portra-400",
        title="Cinema LUT - Portra 400",
        description="Warm analog portrait film: matte blacks, creamy peach skin tones, olive-sage greens",
        contrast=0.12,
        black_lift=0.026,
        highlight_rolloff=0.24,
        temp=0.12,
        tint=0.03,
        shadows=(0.012, 0.010, -0.008),
        midtones=(0.024, 0.010, -0.018),
        highlights=(0.020, 0.012, -0.014),
        matrix=(
            (1.02, 0.01, -0.03),
            (0.01, 0.98, 0.01),
            (-0.02, 0.03, 0.99),
        ),
        saturation=0.94,
        vibrance=0.10,
        hue_bands=(
            HueBand(24.0, 26.0, 3.0, 0.96, 0.025),
            HueBand(118.0, 42.0, -14.0, 0.78, -0.015),
            HueBand(210.0, 38.0, -8.0, 0.86, 0.015),
        ),
    ),
    "golden-silk": PresetSpec(
        slug="golden-silk",
        title="Cinema LUT - Golden Silk",
        description="Golden-hour portrait glow: honeyed midtones, sunlit champagne highlights, silky roll-off",
        contrast=0.06,
        black_lift=0.022,
        highlight_rolloff=0.28,
        temp=0.26,
        tint=-0.02,
        shadows=(0.022, 0.008, -0.020),
        midtones=(0.038, 0.016, -0.032),
        highlights=(0.042, 0.024, -0.028),
        matrix=(
            (1.04, 0.02, -0.06),
            (0.02, 0.99, -0.01),
            (-0.03, 0.02, 1.01),
        ),
        saturation=1.04,
        vibrance=0.16,
        hue_bands=(
            HueBand(35.0, 35.0, -4.0, 1.14, 0.035),
            HueBand(215.0, 45.0, -10.0, 0.82, 0.010),
        ),
    ),
    "teal-orange": PresetSpec(
        slug="teal-orange",
        title="Cinema LUT - Teal & Orange",
        description="Blockbuster Hollywood split-tone: deep teal shadows, warm copper skin & amber highlights",
        contrast=0.34,
        black_lift=0.015,
        highlight_rolloff=0.18,
        temp=0.04,
        tint=0.01,
        shadows=(-0.042, 0.016, 0.034),
        midtones=(0.018, 0.002, -0.018),
        highlights=(0.036, 0.012, -0.030),
        matrix=(
            (1.05, -0.02, -0.03),
            (-0.02, 1.01, 0.01),
            (-0.04, 0.05, 0.99),
        ),
        saturation=1.08,
        vibrance=0.15,
        hue_bands=(
            HueBand(38.0, 40.0, -12.0, 1.16, 0.020),
            HueBand(205.0, 50.0, -18.0, 1.20, -0.010),
            HueBand(125.0, 38.0, 22.0, 0.80, -0.020),
        ),
    ),
    "velvet-noir": PresetSpec(
        slug="velvet-noir",
        title="Cinema LUT - Velvet Noir",
        description="High-fashion moody cinema noir: velvety matte blacks, sculpted silver contrast, whisper of crimson",
        contrast=0.46,
        black_lift=0.030,
        highlight_rolloff=0.22,
        temp=-0.04,
        tint=0.0,
        shadows=(-0.018, -0.010, 0.016),
        midtones=(-0.006, -0.006, -0.004),
        highlights=(0.014, 0.010, 0.002),
        matrix=IDENTITY_MATRIX,
        saturation=0.26,
        vibrance=-0.08,
        hue_bands=(
            HueBand(24.0, 28.0, 0.0, 1.15, 0.025),
            HueBand(355.0, 24.0, 0.0, 1.35, 0.0),
        ),
    ),
    "seoul-glass": PresetSpec(
        slug="seoul-glass",
        title="Cinema LUT - Seoul Glass",
        description="Clean K-drama glass-skin grade: airy lifted shadows, porcelain rose midtones, pearlescent highlights",
        contrast=-0.06,
        black_lift=0.038,
        highlight_rolloff=0.14,
        temp=-0.08,
        tint=-0.04,
        shadows=(0.008, 0.014, 0.032),
        midtones=(0.018, 0.012, 0.016),
        highlights=(0.014, 0.020, 0.028),
        matrix=(
            (0.99, 0.01, 0.00),
            (-0.01, 1.00, 0.01),
            (0.01, 0.01, 0.98),
        ),
        saturation=0.95,
        vibrance=0.18,
        hue_bands=(
            HueBand(18.0, 28.0, -5.0, 0.92, 0.040),
            HueBand(55.0, 30.0, -8.0, 0.82, 0.020),
            HueBand(200.0, 42.0, -4.0, 1.08, 0.025),
        ),
    ),
}


def clamp01(value: float) -> float:
    if value <= 0.0:
        return 0.0
    if value >= 1.0:
        return 1.0
    return value


def smoothstep(edge0: float, edge1: float, x: float) -> float:
    if edge1 == edge0:
        return 0.0 if x < edge0 else 1.0
    t = clamp01((x - edge0) / (edge1 - edge0))
    return t * t * (3.0 - 2.0 * t)


def apply_s_curve(x: float, strength: float) -> float:
    """Strictly monotonic C-infinity smoothstep contrast curve on [0, 1]."""
    x = clamp01(x)
    s = x * x * (3.0 - 2.0 * x)
    return clamp01(x + strength * (s - x))


def apply_filmic_toe_shoulder(
    x: float, black_lift: float, highlight_rolloff: float
) -> float:
    """Apply subtle analog matte black lift and C1-smooth highlight roll-off."""
    x = black_lift + clamp01(x) * (1.0 - black_lift)
    shoulder_start = 0.72
    if highlight_rolloff > 0.0 and x > shoulder_start:
        span = 1.0 - shoulder_start
        t = (x - shoulder_start) / span
        t_out = t * (1.0 - highlight_rolloff * 0.25 * t)
        x = shoulder_start + span * t_out
    return clamp01(x)


def rgb_to_hsl(r: float, g: float, b: float) -> Tuple[float, float, float]:
    max_c = max(r, g, b)
    min_c = min(r, g, b)
    luma = 0.5 * (max_c + min_c)
    delta = max_c - min_c
    if delta < 1e-7:
        return (0.0, 0.0, luma)
    denom = 1.0 - abs(2.0 * luma - 1.0)
    sat = delta / denom if denom > 1e-7 else 0.0
    if max_c == r:
        hue = 60.0 * (((g - b) / delta) % 6.0)
    elif max_c == g:
        hue = 60.0 * (((b - r) / delta) + 2.0)
    else:
        hue = 60.0 * (((r - g) / delta) + 4.0)
    if hue < 0.0:
        hue += 360.0
    return (hue, clamp01(sat), clamp01(luma))


def hsl_to_rgb(h: float, s: float, luma: float) -> RGB:
    h = h % 360.0
    s = clamp01(s)
    luma = clamp01(luma)
    c = (1.0 - abs(2.0 * luma - 1.0)) * s
    x = c * (1.0 - abs(((h / 60.0) % 2.0) - 1.0))
    m = luma - 0.5 * c
    if h < 60.0:
        rp, gp, bp = c, x, 0.0
    elif h < 120.0:
        rp, gp, bp = x, c, 0.0
    elif h < 180.0:
        rp, gp, bp = 0.0, c, x
    elif h < 240.0:
        rp, gp, bp = 0.0, x, c
    elif h < 300.0:
        rp, gp, bp = x, 0.0, c
    else:
        rp, gp, bp = c, 0.0, x
    return (clamp01(rp + m), clamp01(gp + m), clamp01(bp + m))


def transform_rgb(
    r_in: float,
    g_in: float,
    b_in: float,
    preset: PresetSpec,
    intensity: float = 1.0,
) -> RGB:
    """Compute a mathematically continuous 3D color-grading transform."""
    # 1. White balance (temperature & tint)
    r = clamp01(r_in * (1.0 + preset.temp * 0.14))
    g = clamp01(g_in * (1.0 + preset.tint * 0.08))
    b = clamp01(b_in * (1.0 - preset.temp * 0.14))

    # 2. 3x3 film-stock crosstalk matrix
    m0, m1, m2 = preset.matrix
    mr = clamp01(m0[0] * r + m0[1] * g + m0[2] * b)
    mg = clamp01(m1[0] * r + m1[1] * g + m1[2] * b)
    mb = clamp01(m2[0] * r + m2[1] * g + m2[2] * b)

    # 3. Filmic S-curve + analog toe/shoulder shaping
    r = apply_filmic_toe_shoulder(
        apply_s_curve(mr, preset.contrast),
        preset.black_lift,
        preset.highlight_rolloff,
    )
    g = apply_filmic_toe_shoulder(
        apply_s_curve(mg, preset.contrast),
        preset.black_lift,
        preset.highlight_rolloff,
    )
    b = apply_filmic_toe_shoulder(
        apply_s_curve(mb, preset.contrast),
        preset.black_lift,
        preset.highlight_rolloff,
    )

    # 4. 3-way split toning (Rec.709 luminance masks)
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    w_sh = (1.0 - smoothstep(0.0, 0.55, y)) ** 1.5
    w_hi = smoothstep(0.42, 1.0, y) ** 1.5
    w_mid = max(0.0, 1.0 - w_sh - w_hi)

    r = clamp01(
        r
        + w_sh * preset.shadows[0]
        + w_mid * preset.midtones[0]
        + w_hi * preset.highlights[0]
    )
    g = clamp01(
        g
        + w_sh * preset.shadows[1]
        + w_mid * preset.midtones[1]
        + w_hi * preset.highlights[1]
    )
    b = clamp01(
        b
        + w_sh * preset.shadows[2]
        + w_mid * preset.midtones[2]
        + w_hi * preset.highlights[2]
    )

    # 5. Global saturation, vibrance, and smooth Gaussian selective HSL bands
    h, s, luma = rgb_to_hsl(r, g, b)
    s_adj = s * preset.saturation + preset.vibrance * s * (1.0 - s)

    chroma_gate = smoothstep(0.03, 0.18, s)
    if chroma_gate > 0.0 and preset.hue_bands:
        dh = 0.0
        ds_mul = 1.0
        dl = 0.0
        for band in preset.hue_bands:
            diff = ((h - band.center_deg + 180.0) % 360.0) - 180.0
            weight = (
                math.exp(-(diff * diff) / (2.0 * band.width_deg * band.width_deg))
                * chroma_gate
            )
            dh += weight * band.hue_shift_deg
            ds_mul *= 1.0 + weight * (band.sat_scale - 1.0)
            dl += weight * band.luma_shift
        h = (h + dh) % 360.0
        s_adj = s_adj * ds_mul
        luma = clamp01(luma + dl * (1.0 - abs(2.0 * luma - 1.0) * 0.5))

    gr, gg, gb = hsl_to_rgb(h, clamp01(s_adj), luma)

    # 6. Blend with identity by intensity
    k = clamp01(intensity)
    inv_k = 1.0 - k
    return (
        clamp01(r_in * inv_k + gr * k),
        clamp01(g_in * inv_k + gg * k),
        clamp01(b_in * inv_k + gb * k),
    )


def generate_cube_lines(
    preset_name: str,
    size: int = 33,
    intensity: float = 1.0,
) -> List[str]:
    """Generate Adobe/Resolve-compliant .CUBE 3D LUT lines.

    Follows Adobe Cube LUT Specification 1.0:
    Red increments fastest, then Green, then Blue (exact N^3 RGB rows).
    """
    if preset_name not in PRESETS:
        valid = ", ".join(sorted(PRESETS.keys()))
        raise ValueError(f"Unknown preset '{preset_name}'. Choose from: {valid}")
    if size < 2 or size > 65:
        raise ValueError(f"LUT size must be between 2 and 65 (got {size}).")
    if not (0.0 <= intensity <= 1.0):
        raise ValueError(f"Intensity must be between 0.0 and 1.0 (got {intensity}).")

    preset = PRESETS[preset_name]
    lines: List[str] = [
        "# Generated by cinema-lut-cli v" + __version__,
        f"# Preset: {preset.slug} ({preset.description})",
        f"# Studio Preview: https://zerobox.fastmesh.dev/app/ai-glow-remix?ref=gh_lut_cli",
        f'TITLE "{preset.title}"',
        "DOMAIN_MIN 0.0 0.0 0.0",
        "DOMAIN_MAX 1.0 1.0 1.0",
        f"LUT_3D_SIZE {size}",
    ]

    denom = float(size - 1)
    for b_idx in range(size):
        b_in = b_idx / denom
        for g_idx in range(size):
            g_in = g_idx / denom
            for r_idx in range(size):
                r_in = r_idx / denom
                r_out, g_out, b_out = transform_rgb(
                    r_in, g_in, b_in, preset, intensity=intensity
                )
                lines.append(f"{r_out:.6f} {g_out:.6f} {b_out:.6f}")

    return lines


def generate_cube_text(
    preset_name: str,
    size: int = 33,
    intensity: float = 1.0,
) -> str:
    return "\n".join(generate_cube_lines(preset_name, size=size, intensity=intensity)) + "\n"


def write_cube_file(
    preset_name: str,
    output_path: Path,
    size: int = 33,
    intensity: float = 1.0,
) -> Path:
    text = generate_cube_text(preset_name, size=size, intensity=intensity)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(text, encoding="utf-8", newline="\n")
    return output_path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cinema-lut",
        description=(
            "Generate 17x17x17 & 33x33x33 .CUBE 3D LUTs for CapCut, "
            "DaVinci Resolve, Premiere Pro, Final Cut Pro, and OBS."
        ),
        epilog=(
            "Examples:\n"
            "  cinema-lut --preset portra-400 -o portra400.cube\n"
            "  cinema-lut --preset tokyo-neon --size 17 -o tokyo17.cube\n"
            "  cinema-lut --all --out-dir ./luts\n\n"
            "Live browser studio: https://zerobox.fastmesh.dev/app/ai-glow-remix?ref=gh_lut_cli"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "-p",
        "--preset",
        choices=sorted(PRESETS.keys()),
        help="Color-grading preset to generate",
    )
    parser.add_argument(
        "-o",
        "--output",
        help="Output .cube file path (use '-' for stdout; defaults to <preset>.cube)",
    )
    parser.add_argument(
        "-s",
        "--size",
        type=int,
        default=33,
        help="3D LUT cube grid dimension (17 for lightweight/mobile, 33 for cinema standard; default: 33)",
    )
    parser.add_argument(
        "-i",
        "--intensity",
        type=float,
        default=1.0,
        help="Grade strength from 0.0 (identity) to 1.0 (full look; default: 1.0)",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Generate all 6 cinema presets into --out-dir",
    )
    parser.add_argument(
        "--out-dir",
        default=".",
        help="Output directory when using --all (default: current directory)",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List all built-in cinema LUT presets and exit",
    )
    parser.add_argument(
        "-V",
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.list:
        for slug in sorted(PRESETS.keys()):
            spec = PRESETS[slug]
            print(f"{slug:14s}  {spec.description}")
        return 0

    if not args.all and not args.preset:
        parser.print_help(sys.stderr)
        return 2

    try:
        if args.all:
            out_dir = Path(args.out_dir)
            out_dir.mkdir(parents=True, exist_ok=True)
            for slug in sorted(PRESETS.keys()):
                target = out_dir / f"{slug}-{args.size}.cube"
                write_cube_file(slug, target, size=args.size, intensity=args.intensity)
                print(
                    f"Wrote {target} ({args.size}x{args.size}x{args.size} = {args.size**3} entries)"
                )
            return 0

        if args.output == "-":
            sys.stdout.write(
                generate_cube_text(args.preset, size=args.size, intensity=args.intensity)
            )
            return 0

        target = Path(args.output) if args.output else Path(f"{args.preset}.cube")
        write_cube_file(args.preset, target, size=args.size, intensity=args.intensity)
        print(
            f"Wrote {target} ({args.preset}, {args.size}x{args.size}x{args.size} = {args.size**3} entries)"
        )
        return 0
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
