"""Tests for SVG asset generation and README integrity."""

from __future__ import annotations

import re
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch

from scripts.generate_assets import (
    GitHubMetrics,
    fetch_github_metrics,
    generate_all_assets,
)

REPO_ROOT = Path(__file__).resolve().parent.parent


class GenerateAssetsTests(unittest.TestCase):
    """Verify generated SVGs are well-formed, GitHub-CSP-safe, and complete."""

    def test_generate_all_assets_produces_valid_csp_safe_svgs(self) -> None:
        metrics = GitHubMetrics(
            username="HamidKiamozafari",
            member_since="2020",
            public_repos=59,
            public_gists=5,
            followers=18,
            updated_date="2026-12-02",
        )
        with tempfile.TemporaryDirectory() as tmp_dir:
            out = Path(tmp_dir)
            paths = generate_all_assets(out, metrics)
            self.assertEqual(len(paths), 6)

            for svg_path in paths:
                content = svg_path.read_text(encoding="utf-8")
                root = ET.fromstring(content)
                self.assertTrue(root.tag.endswith("svg"), f"{svg_path.name} root must be <svg>")
                lowered = content.lower()
                self.assertNotIn("<script", lowered)
                self.assertNotIn("<foreignobject", lowered)
                # Strip xmlns attribute before checking for external URLs
                without_xmlns = re.sub(r'xmlns="[^"]+"', "", content)
                self.assertNotIn("http://", without_xmlns)
                self.assertNotIn("https://", without_xmlns)
                self.assertNotIn("senior", lowered)
                self.assertNotIn("mashhad", lowered)
            self.assertIn("iPadOS", (out / "banner-dark.svg").read_text(encoding="utf-8"))
            self.assertIn("iPadOS", (out / "pillars-dark.svg").read_text(encoding="utf-8"))

    def test_snapshot_escapes_dynamic_values(self) -> None:
        metrics = GitHubMetrics(
            username="Hamid&<Test>",
            member_since="2020",
            public_repos=10,
            public_gists=2,
            followers=5,
            updated_date="2026-12-02",
        )
        with tempfile.TemporaryDirectory() as tmp_dir:
            out = Path(tmp_dir)
            generate_all_assets(out, metrics)
            snapshot = (out / "snapshot-dark.svg").read_text(encoding="utf-8")
            root = ET.fromstring(snapshot)
            self.assertTrue(root.tag.endswith("svg"))
            self.assertIn("Hamid&amp;&lt;Test&gt;", snapshot)

    def test_fetch_github_metrics_falls_back_on_error(self) -> None:
        with patch("scripts.generate_assets.urlopen", side_effect=OSError("offline")):
            metrics = fetch_github_metrics("HamidKiamozafari")
        self.assertEqual(metrics.username, "HamidKiamozafari")
        self.assertEqual(metrics.member_since, "2020")
        self.assertGreater(metrics.public_repos, 0)

    def test_readme_references_existing_assets_and_both_themes(self) -> None:
        readme_path = REPO_ROOT / "README.md"
        if not readme_path.exists():
            self.skipTest("README.md not yet created")

        readme = readme_path.read_text(encoding="utf-8")
        self.assertIn("prefers-color-scheme: dark", readme)
        self.assertIn("prefers-color-scheme: light", readme)
        self.assertIn("mailto:hamid.kiamozafari@gmail.com", readme)
        self.assertNotIn("senior", readme.lower())
        self.assertIn("iPadOS", readme)

        referenced_assets = re.findall(r"assets/[a-zA-Z0-9._-]+\.svg", readme)
        self.assertGreaterEqual(len(referenced_assets), 6)
        for rel_path in referenced_assets:
            self.assertTrue((REPO_ROOT / rel_path).is_file(), f"Missing asset: {rel_path}")


if __name__ == "__main__":
    unittest.main()
