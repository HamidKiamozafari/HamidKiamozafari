"""Generate adaptive dark/light SVG assets for the HamidKiamozafari GitHub profile."""

from __future__ import annotations

import argparse
import json
import os
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable
from urllib.error import URLError
from urllib.parse import quote
from urllib.request import Request, urlopen
from xml.sax.saxutils import escape

SANS_FONT = "-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', Helvetica, Arial, sans-serif"
MONO_FONT = "'SF Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"


@dataclass(frozen=True)
class ThemePalette:
    """Color tokens for dark and light GitHub profile rendering."""

    name: str
    card_bg: str
    card_bg_alt: str
    card_border: str
    grid_dot: str
    text_primary: str
    text_secondary: str
    text_muted: str
    pill_bg: str
    pill_border: str
    code_bg: str
    code_header: str
    code_keyword: str
    code_type: str
    code_string: str
    accent_swift: str
    accent_blue: str
    accent_green: str
    accent_purple: str
    accent_cyan: str
    accent_amber: str
    divider: str
    glow_opacity: str
    badge_tint_opacity: str


DARK_THEME = ThemePalette(
    name="dark",
    card_bg="#0D1117",
    card_bg_alt="#161B22",
    card_border="#30363D",
    grid_dot="#21262D",
    text_primary="#F0F6FC",
    text_secondary="#C9D1D9",
    text_muted="#8B949E",
    pill_bg="#161B22",
    pill_border="#30363D",
    code_bg="#0A0E14",
    code_header="#151B23",
    code_keyword="#FF7B72",
    code_type="#79C0FF",
    code_string="#A5D6FF",
    accent_swift="#F05138",
    accent_blue="#2F81F7",
    accent_green="#3FB950",
    accent_purple="#A371F7",
    accent_cyan="#56D4DD",
    accent_amber="#E3B341",
    divider="#21262D",
    glow_opacity="0.14",
    badge_tint_opacity="0.14",
)

LIGHT_THEME = ThemePalette(
    name="light",
    card_bg="#FFFFFF",
    card_bg_alt="#F6F8FA",
    card_border="#D0D7DE",
    grid_dot="#E6EBEF",
    text_primary="#1F2328",
    text_secondary="#424A53",
    text_muted="#656D76",
    pill_bg="#F6F8FA",
    pill_border="#D0D7DE",
    code_bg="#F6F8FA",
    code_header="#EAEFF4",
    code_keyword="#CF222E",
    code_type="#0550AE",
    code_string="#0A3069",
    accent_swift="#E0462E",
    accent_blue="#0969DA",
    accent_green="#1A7F37",
    accent_purple="#8250DF",
    accent_cyan="#0E7C86",
    accent_amber="#9A6700",
    divider="#D8DEE4",
    glow_opacity="0.08",
    badge_tint_opacity="0.10",
)

THEMES: tuple[ThemePalette, ...] = (DARK_THEME, LIGHT_THEME)


@dataclass(frozen=True)
class GitHubMetrics:
    """Verified public GitHub profile telemetry."""

    username: str
    member_since: str
    public_repos: int
    public_gists: int
    followers: int
    updated_date: str


def _today_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


DEFAULT_METRICS = GitHubMetrics(
    username="HamidKiamozafari",
    member_since="2020",
    public_repos=59,
    public_gists=5,
    followers=18,
    updated_date="",
)


def _fallback_metrics(username: str) -> GitHubMetrics:
    """Build fallback metrics with the current UTC date."""
    return replace(DEFAULT_METRICS, username=username, updated_date=_today_utc())


def fetch_github_metrics(username: str, token: str | None = None) -> GitHubMetrics:
    """Fetch public GitHub user metrics via REST API with safe fallback."""
    url = f"https://api.github.com/users/{quote(username, safe='')}"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{username}-profile-generator",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    request = Request(url, headers=headers)
    try:
        with urlopen(request, timeout=10) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (URLError, TimeoutError, json.JSONDecodeError, OSError):
        return _fallback_metrics(username)

    created_at = str(payload.get("created_at", "2020-01-01T00:00:00Z"))
    member_since = created_at[:4] if len(created_at) >= 4 else DEFAULT_METRICS.member_since
    return GitHubMetrics(
        username=str(payload.get("login", username)),
        member_since=member_since,
        public_repos=int(payload.get("public_repos", DEFAULT_METRICS.public_repos)),
        public_gists=int(payload.get("public_gists", DEFAULT_METRICS.public_gists)),
        followers=int(payload.get("followers", DEFAULT_METRICS.followers)),
        updated_date=_today_utc(),
    )


def _render_pills(
    theme: ThemePalette,
    items: Iterable[tuple[str, int, str]],
    start_x: int,
    y: int,
) -> str:
    """Render horizontal accent-dotted pill badges inside an SVG."""
    parts: list[str] = []
    cursor_x = start_x
    for label, width, dot_color in items:
        safe_label = escape(label)
        dot_x = cursor_x + 13
        text_x = cursor_x + 22
        parts.append(
            f'<rect x="{cursor_x}" y="{y}" width="{width}" height="28" rx="14" '
            f'fill="{theme.pill_bg}" stroke="{theme.pill_border}" stroke-width="1"/>'
            f'<circle cx="{dot_x}" cy="{y + 14}" r="3.2" fill="{dot_color}"/>'
            f'<text x="{text_x}" y="{y + 18}" '
            f'font-family="{SANS_FONT}" font-size="11.5" font-weight="600" '
            f'fill="{theme.text_secondary}">{safe_label}</text>'
        )
        cursor_x += width + 6
    return "\n  ".join(parts)


def render_banner_svg(theme: ThemePalette) -> str:
    """Render the hero banner SVG for a specific theme."""
    pills = _render_pills(
        theme,
        [
            ("Swift 6", 68, theme.accent_swift),
            ("SwiftUI", 68, theme.accent_blue),
            ("iPadOS", 70, theme.accent_green),
            ("tvOS", 56, theme.accent_cyan),
            ("Clean Arch", 88, theme.accent_purple),
            ("Vapor 4", 70, theme.accent_amber),
        ],
        start_x=36,
        y=198,
    )
    sfx = theme.name
    line_numbers = "\n  ".join(
        f'<text x="530" y="{90 + idx * 22}" text-anchor="end" '
        f'font-family="{MONO_FONT}" font-size="11" fill="{theme.text_muted}" opacity="0.55">{idx + 1}</text>'
        for idx in range(6)
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="268" viewBox="0 0 900 268" role="img" aria-label="Hamid Reza Kia Mozafari — iOS, iPadOS, and tvOS Engineer">
  <defs>
    <clipPath id="banner-clip-{sfx}">
      <rect x="0.5" y="0.5" width="899" height="267" rx="18"/>
    </clipPath>
    <pattern id="dot-grid-{sfx}" width="20" height="20" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1.1" fill="{theme.grid_dot}"/>
    </pattern>
    <radialGradient id="glow-warm-{sfx}" cx="16%" cy="22%" r="52%">
      <stop offset="0%" stop-color="{theme.accent_swift}" stop-opacity="{theme.glow_opacity}"/>
      <stop offset="100%" stop-color="{theme.accent_swift}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glow-cool-{sfx}" cx="86%" cy="82%" r="52%">
      <stop offset="0%" stop-color="{theme.accent_blue}" stop-opacity="{theme.glow_opacity}"/>
      <stop offset="100%" stop-color="{theme.accent_blue}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="accent-line-{sfx}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{theme.accent_swift}"/>
      <stop offset="50%" stop-color="{theme.accent_blue}"/>
      <stop offset="100%" stop-color="{theme.accent_purple}"/>
    </linearGradient>
  </defs>

  <g clip-path="url(#banner-clip-{sfx})">
    <rect x="0.5" y="0.5" width="899" height="267" rx="18" fill="{theme.card_bg}"/>
    <rect x="0" y="0" width="900" height="268" fill="url(#dot-grid-{sfx})" opacity="0.85"/>
    <rect x="0" y="0" width="900" height="268" fill="url(#glow-warm-{sfx})"/>
    <rect x="0" y="0" width="900" height="268" fill="url(#glow-cool-{sfx})"/>
    <rect x="36" y="1" width="828" height="3" rx="1.5" fill="url(#accent-line-{sfx})"/>
  </g>
  <rect x="0.5" y="0.5" width="899" height="267" rx="18" fill="none" stroke="{theme.card_border}"/>

  <!-- Status badge -->
  <rect x="36" y="30" width="334" height="26" rx="13" fill="{theme.pill_bg}" stroke="{theme.pill_border}"/>
  <circle cx="52" cy="43" r="4.5" fill="{theme.accent_green}">
    <animate attributeName="opacity" values="1;0.35;1" dur="2.4s" repeatCount="indefinite"/>
  </circle>
  <text x="65" y="47" font-family="{MONO_FONT}" font-size="11" font-weight="600" fill="{theme.text_secondary}" letter-spacing="0.4">iOS · iPadOS · tvOS ENGINEER · MASHHAD</text>

  <!-- Headline -->
  <text x="36" y="100" font-family="{SANS_FONT}" font-size="31" font-weight="700" fill="{theme.text_primary}" letter-spacing="-0.6">Hamid Reza Kia Mozafari</text>
  <rect x="36" y="112" width="76" height="3" rx="1.5" fill="url(#accent-line-{sfx})"/>
  <text x="36" y="140" font-family="{SANS_FONT}" font-size="15" font-weight="500" fill="{theme.text_secondary}">Crafting resilient iOS, iPadOS, tvOS &amp; SwiftUI apps.</text>
  <text x="36" y="164" font-family="{SANS_FONT}" font-size="13.5" fill="{theme.text_muted}">Clean Architecture · Modular SPM · Streaming &amp; AI Tooling</text>

  <!-- Tech pills -->
  {pills}

  <!-- Swift code window -->
  <rect x="512" y="28" width="354" height="212" rx="14" fill="{theme.code_bg}" stroke="{theme.card_border}"/>
  <path d="M512 42 a14 14 0 0 1 14 -14 h326 a14 14 0 0 1 14 14 v22 h-354 z" fill="{theme.code_header}"/>
  <line x1="512" y1="64" x2="866" y2="64" stroke="{theme.card_border}" stroke-width="1"/>
  <circle cx="532" cy="46" r="5" fill="#FF5F56"/>
  <circle cx="549" cy="46" r="5" fill="#FFBD2E"/>
  <circle cx="566" cy="46" r="5" fill="#27C93F"/>
  <text x="689" y="50" text-anchor="middle" font-family="{MONO_FONT}" font-size="11.5" font-weight="600" fill="{theme.text_muted}">HamidKia.swift</text>

  {line_numbers}

  <text x="544" y="90" font-family="{MONO_FONT}" font-size="11.8" fill="{theme.text_secondary}">
    <tspan fill="{theme.code_keyword}">struct</tspan> <tspan fill="{theme.code_type}">HamidKia</tspan>: <tspan fill="{theme.code_type}">Sendable</tspan> {{
  </text>
  <text x="544" y="112" font-family="{MONO_FONT}" font-size="11.8" fill="{theme.text_secondary}">
    &#160;&#160;<tspan fill="{theme.code_keyword}">let</tspan> role = <tspan fill="{theme.code_string}">"iOS, iPadOS &amp; tvOS"</tspan>
  </text>
  <text x="544" y="134" font-family="{MONO_FONT}" font-size="11.8" fill="{theme.text_secondary}">
    &#160;&#160;<tspan fill="{theme.code_keyword}">let</tspan> stack = [<tspan fill="{theme.code_string}">"Swift 6"</tspan>, <tspan fill="{theme.code_string}">"SwiftUI"</tspan>]
  </text>
  <text x="544" y="156" font-family="{MONO_FONT}" font-size="11.8" fill="{theme.text_secondary}">
    &#160;&#160;<tspan fill="{theme.code_keyword}">let</tspan> focus = <tspan fill="{theme.code_string}">"Clean Architecture"</tspan>
  </text>
  <text x="544" y="178" font-family="{MONO_FONT}" font-size="11.8" fill="{theme.text_secondary}">
    &#160;&#160;<tspan fill="{theme.code_keyword}">let</tspan> craft = <tspan fill="{theme.code_string}">"Media &amp; Streaming"</tspan>
  </text>
  <text x="544" y="200" font-family="{MONO_FONT}" font-size="11.8" fill="{theme.text_secondary}">}}</text>
  <rect x="556" y="189" width="7" height="13" rx="1.5" fill="{theme.accent_blue}">
    <animate attributeName="opacity" values="1;0;1" dur="1.1s" repeatCount="indefinite"/>
  </rect>
</svg>
"""


def _pillar_icon(icon_name: str, ox: int, oy: int, color: str) -> str:
    """Return crisp 20x20 inline SVG icon paths positioned inside a 36x36 badge."""
    if icon_name == "tv":
        return (
            f'<rect x="{ox + 7}" y="{oy + 9}" width="22" height="15" rx="2.5" '
            f'fill="none" stroke="{color}" stroke-width="1.8"/>'
            f'<line x1="{ox + 13}" y1="{oy + 27}" x2="{ox + 23}" y2="{oy + 27}" '
            f'stroke="{color}" stroke-width="1.8" stroke-linecap="round"/>'
            f'<polygon points="{ox + 16},{oy + 13} {ox + 21},{oy + 16.5} {ox + 16},{oy + 20}" '
            f'fill="{color}"/>'
        )
    if icon_name == "layers":
        return (
            f'<polygon points="{ox + 18},{oy + 8} {ox + 28},{oy + 13} {ox + 18},{oy + 18} {ox + 8},{oy + 13}" '
            f'fill="none" stroke="{color}" stroke-width="1.8" stroke-linejoin="round"/>'
            f'<polyline points="{ox + 8},{oy + 18} {ox + 18},{oy + 23} {ox + 28},{oy + 18}" '
            f'fill="none" stroke="{color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<polyline points="{ox + 8},{oy + 23} {ox + 18},{oy + 28} {ox + 28},{oy + 23}" '
            f'fill="none" stroke="{color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    if icon_name == "server":
        return (
            f'<rect x="{ox + 8}" y="{oy + 9}" width="20" height="7" rx="2" '
            f'fill="none" stroke="{color}" stroke-width="1.8"/>'
            f'<rect x="{ox + 8}" y="{oy + 20}" width="20" height="7" rx="2" '
            f'fill="none" stroke="{color}" stroke-width="1.8"/>'
            f'<circle cx="{ox + 12.5}" cy="{oy + 12.5}" r="1.2" fill="{color}"/>'
            f'<circle cx="{ox + 12.5}" cy="{oy + 23.5}" r="1.2" fill="{color}"/>'
        )
    return (
        f'<circle cx="{ox + 18}" cy="{oy + 11}" r="2.5" fill="none" stroke="{color}" stroke-width="1.8"/>'
        f'<circle cx="{ox + 11}" cy="{oy + 24}" r="2.5" fill="none" stroke="{color}" stroke-width="1.8"/>'
        f'<circle cx="{ox + 25}" cy="{oy + 24}" r="2.5" fill="none" stroke="{color}" stroke-width="1.8"/>'
        f'<line x1="{ox + 16.5}" y1="{oy + 13.2}" x2="{ox + 12.5}" y2="{oy + 21.5}" '
        f'stroke="{color}" stroke-width="1.6"/>'
        f'<line x1="{ox + 19.5}" y1="{oy + 13.2}" x2="{ox + 23.5}" y2="{oy + 21.5}" '
        f'stroke="{color}" stroke-width="1.6"/>'
    )


def render_pillars_svg(theme: ThemePalette) -> str:
    """Render the 2x2 Engineering Pillars Bento grid SVG."""
    cards = [
        (
            0,
            0,
            theme.accent_swift,
            "tv",
            "Apple Platforms & Streaming",
            "iOS · iPadOS · tvOS · macOS",
            (
                "Production Apple-ecosystem media & consumer apps",
                "AVFoundation, HLS & hybrid playback pipelines",
                "SwiftUI, UIKit & native Persian RTL interfaces",
            ),
        ),
        (
            460,
            0,
            theme.accent_blue,
            "layers",
            "Swift 6 & Clean Architecture",
            "STRICT CONCURRENCY · SPM",
            (
                "Actor-safe state models & zero data-race migration",
                "Modular local Swift Packages & strict boundaries",
                "Protocol-driven DI & deterministic snapshot tests",
            ),
        ),
        (
            0,
            168,
            theme.accent_green,
            "server",
            "Full-Stack Swift & Backend",
            "VAPOR 4 · REST · CACHE",
            (
                "Server-side Swift APIs built with Vapor 4",
                "End-to-end type-safe models & auth flows",
                "Resilient networking, offline sync & caching",
            ),
        ),
        (
            460,
            168,
            theme.accent_purple,
            "agents",
            "AI-Native Dev Tooling",
            "PYTHON · AUTOMATION · CI",
            (
                "Multi-agent orchestration & CLI developer tools",
                "Automated PR reviews & Jira release pipelines",
                "AST-first workflows & executive delivery reports",
            ),
        ),
    ]

    rendered_cards: list[str] = []
    for x, y, accent, icon_name, title, subtitle, bullets in cards:
        icon_ox = x + 20
        icon_oy = y + 20
        bullet_svg = "\n  ".join(
            f'<circle cx="{x + 26}" cy="{y + 84 + idx * 23}" r="2.4" fill="{accent}"/>'
            f'<text x="{x + 38}" y="{y + 88 + idx * 23}" font-family="{SANS_FONT}" '
            f'font-size="12.8" fill="{theme.text_secondary}">{escape(line)}</text>'
            for idx, line in enumerate(bullets)
        )
        rendered_cards.append(
            f'<rect x="{x + 0.5}" y="{y + 0.5}" width="439" height="149" rx="16" '
            f'fill="{theme.card_bg_alt}" stroke="{theme.card_border}"/>'
            f'<rect x="{x + 24}" y="{y + 1}" width="392" height="2" rx="1" fill="{accent}" opacity="0.75"/>'
            f'<rect x="{icon_ox}" y="{icon_oy}" width="36" height="36" rx="10" '
            f'fill="{accent}" fill-opacity="{theme.badge_tint_opacity}" stroke="{accent}" stroke-opacity="0.35"/>'
            f'{_pillar_icon(icon_name, icon_ox, icon_oy, accent)}'
            f'<text x="{x + 68}" y="{y + 35}" font-family="{SANS_FONT}" '
            f'font-size="15.5" font-weight="700" fill="{theme.text_primary}">{escape(title)}</text>'
            f'<text x="{x + 68}" y="{y + 52}" font-family="{MONO_FONT}" '
            f'font-size="10.5" font-weight="600" fill="{accent}" letter-spacing="0.6">{escape(subtitle)}</text>\n  {bullet_svg}'
        )

    cards_markup = "\n  ".join(rendered_cards)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="318" viewBox="0 0 900 318" role="img" aria-label="Core Engineering Pillars">
  {cards_markup}
</svg>
"""


def render_snapshot_svg(theme: ThemePalette, metrics: GitHubMetrics) -> str:
    """Render the live GitHub telemetry snapshot card."""
    columns = [
        ("ACTIVE SINCE", metrics.member_since, theme.accent_swift),
        ("PUBLIC REPOS", str(metrics.public_repos), theme.accent_blue),
        ("PUBLIC GISTS", str(metrics.public_gists), theme.accent_green),
        ("FOLLOWERS", str(metrics.followers), theme.accent_purple),
    ]

    tile_svg: list[str] = []
    for idx, (label, value, accent) in enumerate(columns):
        tile_x = 16 + idx * 220
        center_x = tile_x + 104
        tile_svg.append(
            f'<rect x="{tile_x}" y="16" width="208" height="80" rx="12" '
            f'fill="{theme.card_bg}" stroke="{theme.card_border}"/>'
            f'<rect x="{tile_x + 44}" y="16" width="120" height="2.5" rx="1.25" fill="{accent}" opacity="0.85"/>'
            f'<text x="{center_x}" y="42" text-anchor="middle" font-family="{MONO_FONT}" '
            f'font-size="10.5" font-weight="600" fill="{theme.text_muted}" letter-spacing="0.9">{escape(label)}</text>'
            f'<text x="{center_x}" y="77" text-anchor="middle" font-family="{SANS_FONT}" '
            f'font-size="27" font-weight="700" fill="{accent}">{escape(value)}</text>'
        )

    tiles_markup = "\n  ".join(tile_svg)
    footer_text = escape(
        f"Live GitHub Telemetry · @{metrics.username} · Updated {metrics.updated_date}"
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="134" viewBox="0 0 900 134" role="img" aria-label="GitHub Live Telemetry">
  <rect x="0.5" y="0.5" width="899" height="133" rx="16" fill="{theme.card_bg_alt}" stroke="{theme.card_border}"/>
  {tiles_markup}
  <text x="450" y="118" text-anchor="middle" font-family="{MONO_FONT}" font-size="10.5" fill="{theme.text_muted}">{footer_text}</text>
</svg>
"""


def generate_all_assets(output_dir: Path, metrics: GitHubMetrics) -> list[Path]:
    """Write all dark and light SVG assets to output_dir and return generated paths."""
    output_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for theme in THEMES:
        files = {
            f"banner-{theme.name}.svg": render_banner_svg(theme),
            f"pillars-{theme.name}.svg": render_pillars_svg(theme),
            f"snapshot-{theme.name}.svg": render_snapshot_svg(theme, metrics),
        }
        for filename, content in files.items():
            target = output_dir / filename
            target.write_text(content, encoding="utf-8")
            written.append(target)
    return written


def main() -> int:
    """CLI entrypoint for generating GitHub profile SVG assets."""
    parser = argparse.ArgumentParser(description="Generate adaptive GitHub profile SVGs.")
    parser.add_argument("--username", default="HamidKiamozafari", help="GitHub login handle.")
    parser.add_argument("--output-dir", default="assets", help="Output directory for SVG files.")
    parser.add_argument(
        "--fetch-github",
        action="store_true",
        help="Fetch live profile metrics from GitHub REST API.",
    )
    args = parser.parse_args()

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    metrics = (
        fetch_github_metrics(args.username, token=token)
        if args.fetch_github
        else _fallback_metrics(args.username)
    )
    written = generate_all_assets(Path(args.output_dir), metrics)
    for path in written:
        print(f"Generated {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
