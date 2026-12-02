"""Generate adaptive dark/light SVG assets for the HamidKiamozafari GitHub profile."""

from __future__ import annotations

import argparse
import json
import os
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable
from urllib.error import URLError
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
    divider: str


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
    code_bg="#0B0F14",
    code_header="#161B22",
    code_keyword="#FF7B72",
    code_type="#79C0FF",
    code_string="#A5D6FF",
    accent_swift="#F05138",
    accent_blue="#2F81F7",
    accent_green="#3FB950",
    accent_purple="#A371F7",
    divider="#21262D",
)

LIGHT_THEME = ThemePalette(
    name="light",
    card_bg="#FFFFFF",
    card_bg_alt="#F6F8FA",
    card_border="#D0D7DE",
    grid_dot="#EAEEEF",
    text_primary="#1F2328",
    text_secondary="#424A53",
    text_muted="#656D76",
    pill_bg="#F6F8FA",
    pill_border="#D0D7DE",
    code_bg="#F6F8FA",
    code_header="#EAEEEF",
    code_keyword="#CF222E",
    code_type="#0550AE",
    code_string="#0A3069",
    accent_swift="#F05138",
    accent_blue="#0969DA",
    accent_green="#1A7F37",
    accent_purple="#8250DF",
    divider="#D8DEE4",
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


DEFAULT_METRICS = GitHubMetrics(
    username="HamidKiamozafari",
    member_since="2020",
    public_repos=59,
    public_gists=5,
    followers=18,
    updated_date=datetime.now(timezone.utc).strftime("%Y-%m-%d"),
)


def fetch_github_metrics(username: str, token: str | None = None) -> GitHubMetrics:
    """Fetch public GitHub user metrics via REST API with safe fallback."""
    url = f"https://api.github.com/users/{username}"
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
        return GitHubMetrics(
            username=username,
            member_since=DEFAULT_METRICS.member_since,
            public_repos=DEFAULT_METRICS.public_repos,
            public_gists=DEFAULT_METRICS.public_gists,
            followers=DEFAULT_METRICS.followers,
            updated_date=datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        )

    created_at = str(payload.get("created_at", "2020-01-01T00:00:00Z"))
    member_since = created_at[:4] if len(created_at) >= 4 else DEFAULT_METRICS.member_since
    return GitHubMetrics(
        username=str(payload.get("login", username)),
        member_since=member_since,
        public_repos=int(payload.get("public_repos", DEFAULT_METRICS.public_repos)),
        public_gists=int(payload.get("public_gists", DEFAULT_METRICS.public_gists)),
        followers=int(payload.get("followers", DEFAULT_METRICS.followers)),
        updated_date=datetime.now(timezone.utc).strftime("%Y-%m-%d"),
    )


def _render_pills(theme: ThemePalette, labels: Iterable[tuple[str, int]], start_x: int, y: int) -> str:
    """Render horizontal pill badges inside an SVG."""
    parts: list[str] = []
    cursor_x = start_x
    for label, width in labels:
        safe_label = escape(label)
        text_x = cursor_x + width / 2
        parts.append(
            f'<rect x="{cursor_x}" y="{y}" width="{width}" height="26" rx="13" '
            f'fill="{theme.pill_bg}" stroke="{theme.pill_border}" stroke-width="1"/>'
            f'<text x="{text_x:.1f}" y="{y + 17}" text-anchor="middle" '
            f'font-family="{SANS_FONT}" font-size="11.5" font-weight="600" '
            f'fill="{theme.text_secondary}">{safe_label}</text>'
        )
        cursor_x += width + 8
    return "\n  ".join(parts)


def render_banner_svg(theme: ThemePalette) -> str:
    """Render the hero banner SVG for a specific theme."""
    pills = _render_pills(
        theme,
        [
            ("Swift 6", 66),
            ("SwiftUI", 68),
            ("tvOS", 54),
            ("Clean Arch", 88),
            ("Vapor 4", 70),
            ("Python", 66),
        ],
        start_x=36,
        y=184,
    )
    pattern_id = f"dot-grid-{theme.name}"
    accent_grad_id = f"accent-line-{theme.name}"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="250" viewBox="0 0 900 250" role="img" aria-label="Hamid Reza Kia Mozafari — Senior iOS and tvOS Engineer">
  <defs>
    <pattern id="{pattern_id}" width="20" height="20" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1.1" fill="{theme.grid_dot}"/>
    </pattern>
    <linearGradient id="{accent_grad_id}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{theme.accent_swift}"/>
      <stop offset="50%" stop-color="{theme.accent_blue}"/>
      <stop offset="100%" stop-color="{theme.accent_purple}"/>
    </linearGradient>
  </defs>

  <rect x="0.5" y="0.5" width="899" height="249" rx="16" fill="{theme.card_bg}" stroke="{theme.card_border}"/>
  <rect x="1" y="1" width="898" height="248" rx="15" fill="url(#{pattern_id})" opacity="0.85"/>
  <rect x="36" y="1" width="828" height="3" rx="1.5" fill="url(#{accent_grad_id})"/>

  <!-- Status badge -->
  <rect x="36" y="30" width="328" height="26" rx="13" fill="{theme.pill_bg}" stroke="{theme.pill_border}"/>
  <circle cx="52" cy="43" r="4.5" fill="{theme.accent_green}">
    <animate attributeName="opacity" values="1;0.35;1" dur="2.4s" repeatCount="indefinite"/>
  </circle>
  <text x="65" y="47" font-family="{MONO_FONT}" font-size="11" font-weight="600" fill="{theme.text_secondary}" letter-spacing="0.4">SENIOR iOS &amp; tvOS ENGINEER · MASHHAD</text>

  <!-- Headline -->
  <text x="36" y="96" font-family="{SANS_FONT}" font-size="30" font-weight="700" fill="{theme.text_primary}" letter-spacing="-0.5">Hamid Reza Kia Mozafari</text>
  <text x="36" y="128" font-family="{SANS_FONT}" font-size="15" font-weight="500" fill="{theme.text_secondary}">Architecting resilient Swift 6, SwiftUI &amp; tvOS products.</text>
  <text x="36" y="152" font-family="{SANS_FONT}" font-size="13.5" fill="{theme.text_muted}">Clean Architecture · Modular SPM · Streaming &amp; AI Tooling</text>

  <!-- Tech pills -->
  {pills}

  <!-- Swift code card -->
  <rect x="526" y="28" width="338" height="194" rx="12" fill="{theme.code_bg}" stroke="{theme.card_border}"/>
  <path d="M526 40 a12 12 0 0 1 12 -12 h314 a12 12 0 0 1 12 12 v24 h-338 z" fill="{theme.code_header}"/>
  <line x1="526" y1="64" x2="864" y2="64" stroke="{theme.card_border}" stroke-width="1"/>
  <circle cx="546" cy="46" r="5" fill="#FF5F56"/>
  <circle cx="563" cy="46" r="5" fill="#FFBD2E"/>
  <circle cx="580" cy="46" r="5" fill="#27C93F"/>
  <text x="695" y="50" text-anchor="middle" font-family="{MONO_FONT}" font-size="11.5" font-weight="600" fill="{theme.text_muted}">Engineer.swift</text>

  <text x="544" y="90" font-family="{MONO_FONT}" font-size="12" fill="{theme.text_secondary}">
    <tspan fill="{theme.code_keyword}">struct</tspan> <tspan fill="{theme.code_type}">Engineer</tspan>: <tspan fill="{theme.code_type}">Sendable</tspan> {{
  </text>
  <text x="544" y="112" font-family="{MONO_FONT}" font-size="12" fill="{theme.text_secondary}">
    &#160;&#160;<tspan fill="{theme.code_keyword}">let</tspan> handle = <tspan fill="{theme.code_string}">"@HamidKiamozafari"</tspan>
  </text>
  <text x="544" y="134" font-family="{MONO_FONT}" font-size="12" fill="{theme.text_secondary}">
    &#160;&#160;<tspan fill="{theme.code_keyword}">let</tspan> platforms = [<tspan fill="{theme.code_string}">"iOS"</tspan>, <tspan fill="{theme.code_string}">"tvOS"</tspan>]
  </text>
  <text x="544" y="156" font-family="{MONO_FONT}" font-size="12" fill="{theme.text_secondary}">
    &#160;&#160;<tspan fill="{theme.code_keyword}">let</tspan> swift = <tspan fill="{theme.code_string}">"6.0 (Strict)"</tspan>
  </text>
  <text x="544" y="178" font-family="{MONO_FONT}" font-size="12" fill="{theme.text_secondary}">
    &#160;&#160;<tspan fill="{theme.code_keyword}">let</tspan> craft = <tspan fill="{theme.code_string}">"Clean Architecture"</tspan>
  </text>
  <text x="544" y="200" font-family="{MONO_FONT}" font-size="12" fill="{theme.text_secondary}">}}</text>
  <rect x="556" y="189" width="7" height="13" rx="1.5" fill="{theme.accent_blue}">
    <animate attributeName="opacity" values="1;0;1" dur="1.1s" repeatCount="indefinite"/>
  </rect>
</svg>
"""


def render_pillars_svg(theme: ThemePalette) -> str:
    """Render the 2x2 Engineering Pillars Bento grid SVG."""
    cards = [
        (
            0,
            0,
            theme.accent_swift,
            "Apple Platforms &amp; Streaming",
            (
                "Production iOS, tvOS &amp; macOS applications",
                "AVFoundation, HLS &amp; hybrid playback engines",
                "SwiftUI, UIKit &amp; Persian RTL interfaces",
            ),
        ),
        (
            460,
            0,
            theme.accent_blue,
            "Swift 6 &amp; Clean Architecture",
            (
                "Strict concurrency &amp; actor-safe state models",
                "Modular local Swift Packages &amp; strict layers",
                "Protocol-driven DI &amp; visual snapshot testing",
            ),
        ),
        (
            0,
            156,
            theme.accent_green,
            "Full-Stack Swift &amp; Backend",
            (
                "Server-side Swift APIs built with Vapor 4",
                "End-to-end type-safe models &amp; auth flows",
                "High-reliability networking &amp; caching layers",
            ),
        ),
        (
            460,
            156,
            theme.accent_purple,
            "AI-Native Dev Tooling",
            (
                "Multi-agent orchestration &amp; CLI automation",
                "Automated PR reviews &amp; Jira task pipelines",
                "AST-first workflows &amp; executive reporting",
            ),
        ),
    ]

    rendered_cards: list[str] = []
    for x, y, accent, title, bullets in cards:
        bullet_svg = "\n  ".join(
            f'<circle cx="{x + 26}" cy="{y + 68 + idx * 23}" r="2.5" fill="{accent}"/>'
            f'<text x="{x + 38}" y="{y + 72 + idx * 23}" font-family="{SANS_FONT}" '
            f'font-size="13" fill="{theme.text_secondary}">{line}</text>'
            for idx, line in enumerate(bullets)
        )
        rendered_cards.append(
            f'<rect x="{x + 0.5}" y="{y + 0.5}" width="439" height="139" rx="14" '
            f'fill="{theme.card_bg_alt}" stroke="{theme.card_border}"/>'
            f'<rect x="{x + 20}" y="{y + 22}" width="4" height="20" rx="2" fill="{accent}"/>'
            f'<text x="{x + 34}" y="{y + 38}" font-family="{SANS_FONT}" '
            f'font-size="16" font-weight="700" fill="{theme.text_primary}">{title}</text>\n  {bullet_svg}'
        )

    cards_markup = "\n  ".join(rendered_cards)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="296" viewBox="0 0 900 296" role="img" aria-label="Core Engineering Pillars">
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

    col_svg: list[str] = []
    for idx, (label, value, accent) in enumerate(columns):
        center_x = 112.5 + idx * 225
        if idx > 0:
            div_x = idx * 225
            col_svg.append(
                f'<line x1="{div_x}" y1="22" x2="{div_x}" y2="82" stroke="{theme.divider}" stroke-width="1"/>'
            )
        col_svg.append(
            f'<text x="{center_x:.1f}" y="38" text-anchor="middle" font-family="{MONO_FONT}" '
            f'font-size="11" font-weight="600" fill="{theme.text_muted}" letter-spacing="0.8">{escape(label)}</text>'
            f'<text x="{center_x:.1f}" y="72" text-anchor="middle" font-family="{SANS_FONT}" '
            f'font-size="26" font-weight="700" fill="{accent}">{escape(value)}</text>'
        )

    columns_markup = "\n  ".join(col_svg)
    footer_text = escape(
        f"Live GitHub Telemetry · @{metrics.username} · Updated {metrics.updated_date}"
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="124" viewBox="0 0 900 124" role="img" aria-label="GitHub Live Telemetry">
  <rect x="0.5" y="0.5" width="899" height="123" rx="14" fill="{theme.card_bg_alt}" stroke="{theme.card_border}"/>
  {columns_markup}
  <line x1="24" y1="92" x2="876" y2="92" stroke="{theme.divider}" stroke-width="1"/>
  <text x="450" y="111" text-anchor="middle" font-family="{MONO_FONT}" font-size="10.5" fill="{theme.text_muted}">{footer_text}</text>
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
        else GitHubMetrics(
            username=args.username,
            member_since=DEFAULT_METRICS.member_since,
            public_repos=DEFAULT_METRICS.public_repos,
            public_gists=DEFAULT_METRICS.public_gists,
            followers=DEFAULT_METRICS.followers,
            updated_date=datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        )
    )
    written = generate_all_assets(Path(args.output_dir), metrics)
    for path in written:
        print(f"Generated {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
