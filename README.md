# cinema-lut-cli

Zero-dependency **Python & Node.js CLI** that generates standard `17x17x17` and `33x33x33` `.CUBE` 3D LUTs for **CapCut**, **DaVinci Resolve**, **Adobe Premiere Pro**, **Final Cut Pro**, **Lightroom**, and **OBS Studio**.

No FFmpeg, no NumPy, no GPU, and no paid packs — just pure mathematical 3D color-grading science (`TITLE`, `DOMAIN_MIN`, `DOMAIN_MAX`, `LUT_3D_SIZE`, exact `N³` RGB triplets in Adobe Cube LUT 1.0 order).

> **Want to preview looks on your own portraits live in the browser?**
> Try the companion studio [**AI Glow Studio**](https://zerobox.fastmesh.dev/app/ai-glow-remix?ref=gh_lut_cli) (browser remix + portrait cinema lighting) or the [**Hugging Face Space**](https://huggingface.co/spaces/1111dw/ai-glow-portrait-studio).

---

## Quick Start (Zero Install)

### With Python (`uvx`)

```bash
uvx --from git+https://github.com/pjrpjr/cinema-lut-cli cinema-lut --preset portra-400 -o portra400.cube
```

### With Node.js (`npx`)

```bash
npx github:pjrpjr/cinema-lut-cli --preset tokyo-neon -o tokyo.cube
```

### Generate all 6 cinema `.CUBE` LUTs at once

```bash
# 33x33x33 cinema standard (DaVinci Resolve, Premiere Pro, Final Cut Pro)
uvx --from git+https://github.com/pjrpjr/cinema-lut-cli cinema-lut --all --size 33 --out-dir ./luts

# 17x17x17 lightweight cube (CapCut mobile, OBS, real-time shaders)
npx github:pjrpjr/cinema-lut-cli --all --size 17 --out-dir ./luts-17
```

---

## Built-In Cinema Presets

| Preset | Mood & Color Science |
| --- | --- |
| `tokyo-neon` | Midnight cyberpunk streets — cobalt shadows, electric cyan highlights, neon magenta accent pop |
| `portra-400` | Warm analog portrait film — matte blacks, creamy peach skin tones, soft pastel roll-off, olive-sage greens |
| `golden-silk` | Golden-hour portrait glow — honeyed midtones, sunlit champagne highlights, silky low-harshness contrast |
| `teal-orange` | Blockbuster cinema split-tone — deep teal shadows, warm copper skin tones, punchy filmic contrast |
| `velvet-noir` | High-fashion moody noir — velvety matte charcoal blacks, sculpted silver contrast, whisper of crimson |
| `seoul-glass` | Clean K-drama glass-skin grade — airy lifted shadows, porcelain rose midtones, pearlescent highlights |

### CLI Options

```text
-p, --preset PRESET     tokyo-neon | portra-400 | golden-silk | teal-orange | velvet-noir | seoul-glass
-o, --output PATH       Output .cube file path (use '-' for stdout)
-s, --size N            3D cube grid size: 17 (4,913 rows) or 33 (35,937 rows; default: 33)
-i, --intensity 0..1    Blend strength from 0.0 (identity) to 1.0 (full look; default: 1.0)
--all                   Export all 6 presets into --out-dir
--out-dir DIR           Directory for --all (default: .)
--list                  List available presets
```

Dial in subtle portrait strength directly at generation time:

```bash
cinema-lut --preset portra-400 --size 33 --intensity 0.75 -o portra400-75pct.cube
```

---

## How to Import `.CUBE` LUTs

### CapCut (Desktop & Mobile)

1. Open your project and go to **Adjustment → LUT → Import**.
2. Select your generated `.cube` file (e.g., `portra400.cube` or `tokyo.cube`).
3. Drag the imported LUT onto your clip or an Adjustment Layer and tune the **Strength** slider.
4. Tip: `--size 17` keeps mobile import ultra-fast; `--size 33` gives maximum precision on CapCut Desktop.

### DaVinci Resolve

1. Open **Project Settings** (gear icon) → **Color Management → Lookup Tables → Open LUT Folder**.
2. Copy your `.cube` files into that folder (or a subfolder like `Cinema-LUT-CLI/`).
3. Click **Update Lists** and **Save**.
4. In the **Color** page, open the **LUTs** browser, hover to preview live, and drag onto a node.

### Adobe Premiere Pro

1. Open the **Lumetri Color** panel (`Window → Lumetri Color`).
2. Expand **Creative → Look** (or **Basic Correction → Input LUT**).
3. Click **Browse...** and choose your `.cube` file.
4. Adjust the **Intensity** slider to taste (or pre-bake intensity with `--intensity 0.7`).

### FFmpeg Quick Check

```bash
ffmpeg -i input.mp4 -vf "lut3d=portra400.cube" -c:a copy graded.mp4
```

---

## Development & Tests

```bash
python3 -m unittest -v test_cinema_lut.py
```

The test suite verifies Adobe `.CUBE` headers (`TITLE`, `LUT_3D_SIZE`, `DOMAIN_MIN`, `DOMAIN_MAX`), exact row counts (`17³ = 4,913` and `33³ = 35,937`), `[0.0, 1.0]` RGB bounds, Red-fastest loop order, preset uniqueness, and numerical parity between the Python and Node.js CLIs.

---

## Companion Browser Studio

Want interactive before/after portrait previews, AI portrait cinema lighting, and instant visual LUT remixes without touching the terminal?

- **Browser Studio:** [AI Glow Studio](https://zerobox.fastmesh.dev/app/ai-glow-remix?ref=gh_lut_cli)
- **Hugging Face Space:** [1111dw/ai-glow-portrait-studio](https://huggingface.co/spaces/1111dw/ai-glow-portrait-studio)

## License

MIT — see [LICENSE](LICENSE).
