"""Tests for SVG asset generation and README integrity."""

from __future__ import annotations

import re
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from scripts.generate_assets import generate_all_assets

REPO_ROOT = Path(__file__).resolve().parent.parent


class GenerateAssetsTests(unittest.TestCase):
    """Verify generated SVGs are well-formed, GitHub-CSP-safe, and complete."""

    def test_generate_all_assets_produces_valid_csp_safe_svgs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            out = Path(tmp_dir)
            paths = generate_all_assets(out)
            self.assertEqual(len(paths), 4)

            for svg_path in paths:
                content = svg_path.read_text(encoding="utf-8")
                root = ET.fromstring(content)
                self.assertTrue(root.tag.endswith("svg"), f"{svg_path.name} root must be <svg>")
                lowered = content.lower()
                self.assertNotIn("<script", lowered)
                self.assertNotIn("<foreignobject", lowered)
                without_xmlns = re.sub(r'xmlns="[^"]+"', "", content)
                self.assertNotIn("http://", without_xmlns)
                self.assertNotIn("https://", without_xmlns)
                self.assertNotIn("senior", lowered)
                self.assertNotIn("mashhad", lowered)
            self.assertIn("iPadOS", (out / "banner-dark.svg").read_text(encoding="utf-8"))
            self.assertIn("macOS", (out / "banner-dark.svg").read_text(encoding="utf-8"))
            self.assertIn("iPadOS", (out / "pillars-dark.svg").read_text(encoding="utf-8"))
            self.assertIn("macOS", (out / "pillars-dark.svg").read_text(encoding="utf-8"))

    def test_readme_references_existing_assets_and_expected_sections(self) -> None:
        readme_path = REPO_ROOT / "README.md"
        readme = readme_path.read_text(encoding="utf-8")
        self.assertIn("prefers-color-scheme: dark", readme)
        self.assertIn("prefers-color-scheme: light", readme)
        self.assertIn("mailto:hamid.kiamozafari@gmail.com", readme)
        self.assertIn("iPadOS", readme)
        self.assertIn("macOS", readme)
        self.assertNotIn("senior", readme.lower())
        self.assertNotIn("Top Public Repositories", readme)
        self.assertNotIn("GitHub Snapshot", readme)

        referenced_assets = re.findall(r"assets/[a-zA-Z0-9._-]+\.svg", readme)
        self.assertEqual(len(referenced_assets), 6)
        for rel_path in referenced_assets:
            self.assertTrue((REPO_ROOT / rel_path).is_file(), f"Missing asset: {rel_path}")


if __name__ == "__main__":
    unittest.main()
