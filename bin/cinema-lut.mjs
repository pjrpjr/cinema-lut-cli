#!/usr/bin/env node
/**
 * Zero-dependency Node CLI to generate 17x17x17 & 33x33x33 .CUBE 3D LUTs
 * for CapCut, DaVinci Resolve, Premiere Pro, Final Cut Pro, and OBS.
 *
 * Implements the exact same 3D color-grading mathematics as cinema_lut.py.
 * Companion browser studio: https://zerobox.fastmesh.dev/app/ai-glow-remix?ref=gh_lut_cli
 */

import fs from "node:fs";
import path from "node:path";
import process from "node:process";

const VERSION = "1.0.0";

const IDENTITY_MATRIX = [
  [1.0, 0.0, 0.0],
  [0.0, 1.0, 0.0],
  [0.0, 0.0, 1.0],
];

const PRESETS = {
  "tokyo-neon": {
    slug: "tokyo-neon",
    title: "Cinema LUT - Tokyo Neon",
    description:
      "Midnight cyberpunk streets: cobalt shadows, electric cyan highlights, neon magenta pop",
    contrast: 0.38,
    blackLift: 0.012,
    highlightRolloff: 0.12,
    temp: -0.18,
    tint: -0.05,
    shadows: [-0.035, -0.01, 0.055],
    midtones: [-0.012, 0.008, 0.025],
    highlights: [-0.015, 0.018, 0.032],
    matrix: [
      [1.03, -0.04, 0.01],
      [-0.02, 1.0, 0.02],
      [0.01, 0.03, 0.96],
    ],
    saturation: 1.14,
    vibrance: 0.22,
    hueBands: [
      [325.0, 38.0, 6.0, 1.32, 0.03],
      [195.0, 42.0, -5.0, 1.28, 0.02],
      [12.0, 28.0, -6.0, 1.18, 0.01],
    ],
  },
  "portra-400": {
    slug: "portra-400",
    title: "Cinema LUT - Portra 400",
    description:
      "Warm analog portrait film: matte blacks, creamy peach skin tones, olive-sage greens",
    contrast: 0.12,
    blackLift: 0.026,
    highlightRolloff: 0.24,
    temp: 0.12,
    tint: 0.03,
    shadows: [0.012, 0.01, -0.008],
    midtones: [0.024, 0.01, -0.018],
    highlights: [0.02, 0.012, -0.014],
    matrix: [
      [1.02, 0.01, -0.03],
      [0.01, 0.98, 0.01],
      [-0.02, 0.03, 0.99],
    ],
    saturation: 0.94,
    vibrance: 0.1,
    hueBands: [
      [24.0, 26.0, 3.0, 0.96, 0.025],
      [118.0, 42.0, -14.0, 0.78, -0.015],
      [210.0, 38.0, -8.0, 0.86, 0.015],
    ],
  },
  "golden-silk": {
    slug: "golden-silk",
    title: "Cinema LUT - Golden Silk",
    description:
      "Golden-hour portrait glow: honeyed midtones, sunlit champagne highlights, silky roll-off",
    contrast: 0.06,
    blackLift: 0.022,
    highlightRolloff: 0.28,
    temp: 0.26,
    tint: -0.02,
    shadows: [0.022, 0.008, -0.02],
    midtones: [0.038, 0.016, -0.032],
    highlights: [0.042, 0.024, -0.028],
    matrix: [
      [1.04, 0.02, -0.06],
      [0.02, 0.99, -0.01],
      [-0.03, 0.02, 1.01],
    ],
    saturation: 1.04,
    vibrance: 0.16,
    hueBands: [
      [35.0, 35.0, -4.0, 1.14, 0.035],
      [215.0, 45.0, -10.0, 0.82, 0.01],
    ],
  },
  "teal-orange": {
    slug: "teal-orange",
    title: "Cinema LUT - Teal & Orange",
    description:
      "Blockbuster Hollywood split-tone: deep teal shadows, warm copper skin & amber highlights",
    contrast: 0.34,
    blackLift: 0.015,
    highlightRolloff: 0.18,
    temp: 0.04,
    tint: 0.01,
    shadows: [-0.042, 0.016, 0.034],
    midtones: [0.018, 0.002, -0.018],
    highlights: [0.036, 0.012, -0.03],
    matrix: [
      [1.05, -0.02, -0.03],
      [-0.02, 1.01, 0.01],
      [-0.04, 0.05, 0.99],
    ],
    saturation: 1.08,
    vibrance: 0.15,
    hueBands: [
      [38.0, 40.0, -12.0, 1.16, 0.02],
      [205.0, 50.0, -18.0, 1.2, -0.01],
      [125.0, 38.0, 22.0, 0.8, -0.02],
    ],
  },
  "velvet-noir": {
    slug: "velvet-noir",
    title: "Cinema LUT - Velvet Noir",
    description:
      "High-fashion moody cinema noir: velvety matte blacks, sculpted silver contrast, whisper of crimson",
    contrast: 0.46,
    blackLift: 0.03,
    highlightRolloff: 0.22,
    temp: -0.04,
    tint: 0.0,
    shadows: [-0.018, -0.01, 0.016],
    midtones: [-0.006, -0.006, -0.004],
    highlights: [0.014, 0.01, 0.002],
    matrix: IDENTITY_MATRIX,
    saturation: 0.26,
    vibrance: -0.08,
    hueBands: [
      [24.0, 28.0, 0.0, 1.15, 0.025],
      [355.0, 24.0, 0.0, 1.35, 0.0],
    ],
  },
  "seoul-glass": {
    slug: "seoul-glass",
    title: "Cinema LUT - Seoul Glass",
    description:
      "Clean K-drama glass-skin grade: airy lifted shadows, porcelain rose midtones, pearlescent highlights",
    contrast: -0.06,
    blackLift: 0.038,
    highlightRolloff: 0.14,
    temp: -0.08,
    tint: -0.04,
    shadows: [0.008, 0.014, 0.032],
    midtones: [0.018, 0.012, 0.016],
    highlights: [0.014, 0.02, 0.028],
    matrix: [
      [0.99, 0.01, 0.0],
      [-0.01, 1.0, 0.01],
      [0.01, 0.01, 0.98],
    ],
    saturation: 0.95,
    vibrance: 0.18,
    hueBands: [
      [18.0, 28.0, -5.0, 0.92, 0.04],
      [55.0, 30.0, -8.0, 0.82, 0.02],
      [200.0, 42.0, -4.0, 1.08, 0.025],
    ],
  },
};

function clamp01(value) {
  if (value <= 0.0) return 0.0;
  if (value >= 1.0) return 1.0;
  return value;
}

function posMod(a, n) {
  return ((a % n) + n) % n;
}

function smoothstep(edge0, edge1, x) {
  if (edge1 === edge0) return x < edge0 ? 0.0 : 1.0;
  const t = clamp01((x - edge0) / (edge1 - edge0));
  return t * t * (3.0 - 2.0 * t);
}

function applySCurve(x, strength) {
  const c = clamp01(x);
  const s = c * c * (3.0 - 2.0 * c);
  return clamp01(c + strength * (s - c));
}

function applyFilmicToeShoulder(x, blackLift, highlightRolloff) {
  let v = blackLift + clamp01(x) * (1.0 - blackLift);
  const shoulderStart = 0.72;
  if (highlightRolloff > 0.0 && v > shoulderStart) {
    const span = 1.0 - shoulderStart;
    const t = (v - shoulderStart) / span;
    const tOut = t * (1.0 - highlightRolloff * 0.25 * t);
    v = shoulderStart + span * tOut;
  }
  return clamp01(v);
}

function rgbToHsl(r, g, b) {
  const maxC = Math.max(r, g, b);
  const minC = Math.min(r, g, b);
  const luma = 0.5 * (maxC + minC);
  const delta = maxC - minC;
  if (delta < 1e-7) return [0.0, 0.0, luma];
  const denom = 1.0 - Math.abs(2.0 * luma - 1.0);
  const sat = denom > 1e-7 ? delta / denom : 0.0;
  let hue;
  if (maxC === r) {
    hue = 60.0 * posMod((g - b) / delta, 6.0);
  } else if (maxC === g) {
    hue = 60.0 * ((b - r) / delta + 2.0);
  } else {
    hue = 60.0 * ((r - g) / delta + 4.0);
  }
  if (hue < 0.0) hue += 360.0;
  return [hue, clamp01(sat), clamp01(luma)];
}

function hslToRgb(h, s, luma) {
  const hh = posMod(h, 360.0);
  const ss = clamp01(s);
  const ll = clamp01(luma);
  const c = (1.0 - Math.abs(2.0 * ll - 1.0)) * ss;
  const x = c * (1.0 - Math.abs(posMod(hh / 60.0, 2.0) - 1.0));
  const m = ll - 0.5 * c;
  let rp, gp, bp;
  if (hh < 60.0) [rp, gp, bp] = [c, x, 0.0];
  else if (hh < 120.0) [rp, gp, bp] = [x, c, 0.0];
  else if (hh < 180.0) [rp, gp, bp] = [0.0, c, x];
  else if (hh < 240.0) [rp, gp, bp] = [0.0, x, c];
  else if (hh < 300.0) [rp, gp, bp] = [x, 0.0, c];
  else [rp, gp, bp] = [c, 0.0, x];
  return [clamp01(rp + m), clamp01(gp + m), clamp01(bp + m)];
}

function transformRgb(rIn, gIn, bIn, preset, intensity = 1.0) {
  let r = clamp01(rIn * (1.0 + preset.temp * 0.14));
  let g = clamp01(gIn * (1.0 + preset.tint * 0.08));
  let b = clamp01(bIn * (1.0 - preset.temp * 0.14));

  const [m0, m1, m2] = preset.matrix;
  const mr = clamp01(m0[0] * r + m0[1] * g + m0[2] * b);
  const mg = clamp01(m1[0] * r + m1[1] * g + m1[2] * b);
  const mb = clamp01(m2[0] * r + m2[1] * g + m2[2] * b);

  r = applyFilmicToeShoulder(
    applySCurve(mr, preset.contrast),
    preset.blackLift,
    preset.highlightRolloff
  );
  g = applyFilmicToeShoulder(
    applySCurve(mg, preset.contrast),
    preset.blackLift,
    preset.highlightRolloff
  );
  b = applyFilmicToeShoulder(
    applySCurve(mb, preset.contrast),
    preset.blackLift,
    preset.highlightRolloff
  );

  const y = 0.2126 * r + 0.7152 * g + 0.0722 * b;
  const wSh = Math.pow(1.0 - smoothstep(0.0, 0.55, y), 1.5);
  const wHi = Math.pow(smoothstep(0.42, 1.0, y), 1.5);
  const wMid = Math.max(0.0, 1.0 - wSh - wHi);

  r = clamp01(
    r +
      wSh * preset.shadows[0] +
      wMid * preset.midtones[0] +
      wHi * preset.highlights[0]
  );
  g = clamp01(
    g +
      wSh * preset.shadows[1] +
      wMid * preset.midtones[1] +
      wHi * preset.highlights[1]
  );
  b = clamp01(
    b +
      wSh * preset.shadows[2] +
      wMid * preset.midtones[2] +
      wHi * preset.highlights[2]
  );

  let [h, s, luma] = rgbToHsl(r, g, b);
  let sAdj = s * preset.saturation + preset.vibrance * s * (1.0 - s);

  const chromaGate = smoothstep(0.03, 0.18, s);
  if (chromaGate > 0.0 && preset.hueBands.length > 0) {
    let dh = 0.0;
    let dsMul = 1.0;
    let dl = 0.0;
    for (const [center, width, hueShift, satScale, lumaShift] of preset.hueBands) {
      const diff = posMod(h - center + 180.0, 360.0) - 180.0;
      const weight =
        Math.exp(-(diff * diff) / (2.0 * width * width)) * chromaGate;
      dh += weight * hueShift;
      dsMul *= 1.0 + weight * (satScale - 1.0);
      dl += weight * lumaShift;
    }
    h = posMod(h + dh, 360.0);
    sAdj *= dsMul;
    luma = clamp01(luma + dl * (1.0 - Math.abs(2.0 * luma - 1.0) * 0.5));
  }

  const [gr, gg, gb] = hslToRgb(h, clamp01(sAdj), luma);
  const k = clamp01(intensity);
  const invK = 1.0 - k;
  return [
    clamp01(rIn * invK + gr * k),
    clamp01(gIn * invK + gg * k),
    clamp01(bIn * invK + gb * k),
  ];
}

function generateCubeText(presetName, size = 33, intensity = 1.0) {
  const preset = PRESETS[presetName];
  if (!preset) {
    const valid = Object.keys(PRESETS).sort().join(", ");
    throw new Error(`Unknown preset '${presetName}'. Choose from: ${valid}`);
  }
  if (!Number.isInteger(size) || size < 2 || size > 65) {
    throw new Error(`LUT size must be an integer between 2 and 65 (got ${size}).`);
  }
  if (Number.isNaN(intensity) || intensity < 0.0 || intensity > 1.0) {
    throw new Error(`Intensity must be between 0.0 and 1.0 (got ${intensity}).`);
  }

  const lines = [
    `# Generated by cinema-lut-cli v${VERSION}`,
    `# Preset: ${preset.slug} (${preset.description})`,
    "# Studio Preview: https://zerobox.fastmesh.dev/app/ai-glow-remix?ref=gh_lut_cli",
    `TITLE "${preset.title}"`,
    "DOMAIN_MIN 0.0 0.0 0.0",
    "DOMAIN_MAX 1.0 1.0 1.0",
    `LUT_3D_SIZE ${size}`,
  ];

  const denom = size - 1;
  for (let bIdx = 0; bIdx < size; bIdx++) {
    const bIn = bIdx / denom;
    for (let gIdx = 0; gIdx < size; gIdx++) {
      const gIn = gIdx / denom;
      for (let rIdx = 0; rIdx < size; rIdx++) {
        const rIn = rIdx / denom;
        const [rOut, gOut, bOut] = transformRgb(rIn, gIn, bIn, preset, intensity);
        lines.push(`${rOut.toFixed(6)} ${gOut.toFixed(6)} ${bOut.toFixed(6)}`);
      }
    }
  }
  return lines.join("\n") + "\n";
}

function printHelp(stream = process.stdout) {
  stream.write(
    `usage: cinema-lut [-h] [-p PRESET] [-o OUTPUT] [-s SIZE] [-i INTENSITY] [--all] [--out-dir DIR] [--list] [-V]\n\n` +
      `Generate 17x17x17 & 33x33x33 .CUBE 3D LUTs for CapCut, DaVinci Resolve, Premiere Pro, Final Cut Pro, and OBS.\n\n` +
      `Options:\n` +
      `  -p, --preset PRESET     Color-grading preset (${Object.keys(PRESETS).sort().join(", ")})\n` +
      `  -o, --output OUTPUT     Output .cube file path (use '-' for stdout; default: <preset>.cube)\n` +
      `  -s, --size SIZE         3D LUT grid size (17 mobile/OBS, 33 cinema standard; default: 33)\n` +
      `  -i, --intensity FLOAT   Grade strength 0.0..1.0 (default: 1.0)\n` +
      `  --all                   Generate all 6 presets into --out-dir\n` +
      `  --out-dir DIR           Output directory for --all (default: .)\n` +
      `  --list                  List built-in presets and exit\n` +
      `  -V, --version           Show version and exit\n` +
      `  -h, --help              Show this help message and exit\n\n` +
      `Examples:\n` +
      `  npx github:pjrpjr/cinema-lut-cli --preset tokyo-neon -o tokyo.cube\n` +
      `  npx github:pjrpjr/cinema-lut-cli --preset portra-400 --size 17 -o portra17.cube\n` +
      `  npx github:pjrpjr/cinema-lut-cli --all --out-dir ./luts\n\n` +
      `Live browser studio: https://zerobox.fastmesh.dev/app/ai-glow-remix?ref=gh_lut_cli\n`
  );
}

function parseArgs(argv) {
  const opts = {
    preset: null,
    output: null,
    size: 33,
    intensity: 1.0,
    all: false,
    outDir: ".",
    list: false,
    help: false,
    version: false,
  };

  for (let i = 0; i < argv.length; i++) {
    const arg = argv[i];
    if (arg === "-h" || arg === "--help") {
      opts.help = true;
    } else if (arg === "-V" || arg === "--version") {
      opts.version = true;
    } else if (arg === "--list") {
      opts.list = true;
    } else if (arg === "--all") {
      opts.all = true;
    } else if (arg === "-p" || arg === "--preset") {
      opts.preset = argv[++i];
    } else if (arg.startsWith("--preset=")) {
      opts.preset = arg.slice("--preset=".length);
    } else if (arg === "-o" || arg === "--output") {
      opts.output = argv[++i];
    } else if (arg.startsWith("--output=")) {
      opts.output = arg.slice("--output=".length);
    } else if (arg === "-s" || arg === "--size") {
      opts.size = Number.parseInt(argv[++i], 10);
    } else if (arg.startsWith("--size=")) {
      opts.size = Number.parseInt(arg.slice("--size=".length), 10);
    } else if (arg === "-i" || arg === "--intensity") {
      opts.intensity = Number.parseFloat(argv[++i]);
    } else if (arg.startsWith("--intensity=")) {
      opts.intensity = Number.parseFloat(arg.slice("--intensity=".length));
    } else if (arg === "--out-dir") {
      opts.outDir = argv[++i];
    } else if (arg.startsWith("--out-dir=")) {
      opts.outDir = arg.slice("--out-dir=".length);
    } else {
      throw new Error(`Unknown argument: ${arg}`);
    }
  }
  return opts;
}

function main() {
  let opts;
  try {
    opts = parseArgs(process.argv.slice(2));
  } catch (err) {
    process.stderr.write(`Error: ${err.message}\n`);
    process.exit(2);
  }

  if (opts.help) {
    printHelp(process.stdout);
    process.exit(0);
  }
  if (opts.version) {
    process.stdout.write(`cinema-lut ${VERSION}\n`);
    process.exit(0);
  }
  if (opts.list) {
    for (const slug of Object.keys(PRESETS).sort()) {
      const spec = PRESETS[slug];
      process.stdout.write(`${slug.padEnd(14, " ")}  ${spec.description}\n`);
    }
    process.exit(0);
  }
  if (!opts.all && !opts.preset) {
    printHelp(process.stderr);
    process.exit(2);
  }

  try {
    if (opts.all) {
      fs.mkdirSync(opts.outDir, { recursive: true });
      for (const slug of Object.keys(PRESETS).sort()) {
        const target = path.join(opts.outDir, `${slug}-${opts.size}.cube`);
        const text = generateCubeText(slug, opts.size, opts.intensity);
        fs.writeFileSync(target, text, "utf8");
        process.stdout.write(
          `Wrote ${target} (${opts.size}x${opts.size}x${opts.size} = ${opts.size ** 3} entries)\n`
        );
      }
      process.exit(0);
    }

    const text = generateCubeText(opts.preset, opts.size, opts.intensity);
    if (opts.output === "-") {
      process.stdout.write(text);
      process.exit(0);
    }

    const target = opts.output || `${opts.preset}.cube`;
    const parent = path.dirname(target);
    if (parent && parent !== ".") {
      fs.mkdirSync(parent, { recursive: true });
    }
    fs.writeFileSync(target, text, "utf8");
    process.stdout.write(
      `Wrote ${target} (${opts.preset}, ${opts.size}x${opts.size}x${opts.size} = ${opts.size ** 3} entries)\n`
    );
  } catch (err) {
    process.stderr.write(`Error: ${err.message}\n`);
    process.exit(2);
  }
}

main();
