"""Generate adaptive dark/light Aurora hero SVGs for the HamidKiamozafari GitHub profile."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path

SANS_FONT = "-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Inter', 'Segoe UI', Helvetica, Arial, sans-serif"
MONO_FONT = "'SF Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"


@dataclass(frozen=True)
class ThemePalette:
    """Color tokens for dark and light hero rendering."""

    name: str
    bg_start: str
    bg_end: str
    border: str
    eyebrow: str
    title: str
    subtitle: str
    muted: str
    wave_1_start: str
    wave_1_end: str
    wave_2_start: str
    wave_2_end: str
    wave_opacity_1: str
    wave_opacity_2: str
    glow_opacity: str


DARK_THEME = ThemePalette(
    name="dark",
    bg_start="#090D16",
    bg_end="#111827",
    border="#263042",
    eyebrow="#60A5FA",
    title="#F8FAFC",
    subtitle="#E2E8F0",
    muted="#94A3B8",
    wave_1_start="#F05138",
    wave_1_end="#3B82F6",
    wave_2_start="#3B82F6",
    wave_2_end="#A855F7",
    wave_opacity_1="0.24",
    wave_opacity_2="0.18",
    glow_opacity="0.18",
)

LIGHT_THEME = ThemePalette(
    name="light",
    bg_start="#FFFFFF",
    bg_end="#F1F5F9",
    border="#CBD5E1",
    eyebrow="#0969DA",
    title="#0F172A",
    subtitle="#334155",
    muted="#64748B",
    wave_1_start="#F05138",
    wave_1_end="#2563EB",
    wave_2_start="#2563EB",
    wave_2_end="#7C3AED",
    wave_opacity_1="0.16",
    wave_opacity_2="0.12",
    glow_opacity="0.10",
)

THEMES: tuple[ThemePalette, ...] = (DARK_THEME, LIGHT_THEME)


def render_hero_svg(theme: ThemePalette) -> str:
    """Render a centered, pill-free Aurora hero banner SVG."""
    sfx = theme.name
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="300" viewBox="0 0 1200 300" role="img" aria-label="Hamid Reza Kia Mozafari — Apple Platforms Engineer">
  <defs>
    <clipPath id="hero-clip-{sfx}">
      <rect x="0.5" y="0.5" width="1199" height="299" rx="20"/>
    </clipPath>
    <linearGradient id="bg-grad-{sfx}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{theme.bg_start}"/>
      <stop offset="100%" stop-color="{theme.bg_end}"/>
    </linearGradient>
    <radialGradient id="top-glow-{sfx}" cx="50%" cy="10%" r="60%">
      <stop offset="0%" stop-color="{theme.wave_2_start}" stop-opacity="{theme.glow_opacity}"/>
      <stop offset="100%" stop-color="{theme.wave_2_start}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="accent-bar-{sfx}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{theme.wave_1_start}"/>
      <stop offset="50%" stop-color="{theme.wave_1_end}"/>
      <stop offset="100%" stop-color="{theme.wave_2_end}"/>
    </linearGradient>
    <linearGradient id="wave-grad-1-{sfx}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{theme.wave_1_start}" stop-opacity="{theme.wave_opacity_1}"/>
      <stop offset="100%" stop-color="{theme.wave_1_end}" stop-opacity="{theme.wave_opacity_1}"/>
    </linearGradient>
    <linearGradient id="wave-grad-2-{sfx}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{theme.wave_2_start}" stop-opacity="{theme.wave_opacity_2}"/>
      <stop offset="100%" stop-color="{theme.wave_2_end}" stop-opacity="{theme.wave_opacity_2}"/>
    </linearGradient>
  </defs>

  <g clip-path="url(#hero-clip-{sfx})">
    <rect x="0" y="0" width="1200" height="300" fill="url(#bg-grad-{sfx})"/>
    <rect x="0" y="0" width="1200" height="300" fill="url(#top-glow-{sfx})"/>

    <!-- Layered Aurora waves -->
    <path d="M-40,248 C220,192 430,295 700,236 C940,184 1090,256 1240,224 L1240,320 L-40,320 Z" fill="url(#wave-grad-1-{sfx})">
      <animateTransform attributeName="transform" type="translate" values="0,0; -18,4; 0,0" dur="10s" repeatCount="indefinite"/>
    </path>
    <path d="M-40,266 C260,298 480,204 760,256 C980,296 1110,222 1240,246 L1240,320 L-40,320 Z" fill="url(#wave-grad-2-{sfx})">
      <animateTransform attributeName="transform" type="translate" values="0,0; 16,-4; 0,0" dur="12s" repeatCount="indefinite"/>
    </path>
  </g>

  <rect x="0.5" y="0.5" width="1199" height="299" rx="20" fill="none" stroke="{theme.border}"/>

  <!-- Centered editorial typography -->
  <text x="600" y="76" text-anchor="middle" font-family="{MONO_FONT}" font-size="13" font-weight="600" fill="{theme.eyebrow}" letter-spacing="4.2">APPLE PLATFORMS ENGINEER</text>
  <text x="600" y="134" text-anchor="middle" font-family="{SANS_FONT}" font-size="46" font-weight="800" fill="{theme.title}" letter-spacing="-0.8">Hamid Reza Kia Mozafari</text>
  <rect x="536" y="152" width="128" height="3.5" rx="1.75" fill="url(#accent-bar-{sfx})"/>
  <text x="600" y="190" text-anchor="middle" font-family="{SANS_FONT}" font-size="20" font-weight="600" fill="{theme.subtitle}" letter-spacing="0.4">iOS  ·  iPadOS  ·  macOS  ·  tvOS</text>
  <text x="600" y="224" text-anchor="middle" font-family="{MONO_FONT}" font-size="13.5" fill="{theme.muted}" letter-spacing="0.4">Swift 6  ·  SwiftUI  ·  Clean Architecture  ·  Vapor 4  ·  AI Tooling</text>
</svg>
"""


def generate_all_assets(output_dir: Path) -> list[Path]:
    """Write dark and light hero SVG assets to output_dir and return paths."""
    output_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for theme in THEMES:
        target = output_dir / f"hero-{theme.name}.svg"
        target.write_text(render_hero_svg(theme), encoding="utf-8")
        written.append(target)
    return written


def main() -> int:
    """CLI entrypoint for generating GitHub profile hero SVGs."""
    parser = argparse.ArgumentParser(description="Generate adaptive GitHub profile hero SVGs.")
    parser.add_argument("--output-dir", default="assets", help="Output directory for SVG files.")
    args = parser.parse_args()

    for path in generate_all_assets(Path(args.output_dir)):
        print(f"Generated {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
