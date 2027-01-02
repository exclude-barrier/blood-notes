import os
from html.parser import HTMLParser
from pathlib import Path
import subprocess
import sys
import unittest


ROOT = Path(__file__).resolve().parent


class HeadTags(HTMLParser):
    def __init__(self):
        super().__init__()
        self.alternates = {}
        self.social = {}

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "link" and attrs.get("rel") == "alternate":
            self.alternates[attrs.get("hreflang")] = attrs.get("href")
        if tag == "meta" and attrs.get("property", "").startswith("og:"):
            self.social[attrs["property"]] = attrs.get("content")


class CheckTest(unittest.TestCase):
    def test_missing_blood_is_counted_as_a_failure(self):
        env = os.environ.copy()
        env["BLOOD_BIN"] = r"C:\nonexistent\blood.exe"
        result = subprocess.run(
            [sys.executable, str(ROOT / "check.py")],
            cwd=ROOT.parent,
            env=env,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertRegex(result.stdout, r"failures=[1-9]\d*")

    def test_canvas_adapter_is_inside_the_website_workspace(self):
        source = (ROOT / "site" / "main.blood").read_text(encoding="utf-8")
        self.assertIn('"site/blood-canvas2d.min.js"', source)
        self.assertTrue((ROOT / "site" / "blood-canvas2d.min.js").is_file())

    def test_site_build_emits_language_and_social_metadata(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "check.py")],
            cwd=ROOT.parent,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("failures=0", result.stdout)
        expected = {
            "index.html": (
                {
                    "en": "https://bloodnotes.app/",
                    "de": "https://bloodnotes.app/de/",
                    "x-default": "https://bloodnotes.app/",
                },
                {
                    "og:title": "Blood Notes",
                    "og:description": "A local notes app for Windows and Linux, written in Blood.",
                    "og:url": "https://bloodnotes.app/",
                },
            ),
            "de/index.html": (
                {
                    "en": "https://bloodnotes.app/",
                    "de": "https://bloodnotes.app/de/",
                    "x-default": "https://bloodnotes.app/",
                },
                {
                    "og:title": "Blood Notes",
                    "og:description": "Eine lokale Notizen-App für Windows und Linux, geschrieben in Blood.",
                    "og:url": "https://bloodnotes.app/de/",
                },
            ),
        }
        for relative, (alternates, social) in expected.items():
            parser = HeadTags()
            parser.feed((ROOT / "target" / "dist" / relative).read_text(encoding="utf-8"))
            self.assertEqual(parser.alternates, alternates, relative)
            self.assertEqual(parser.social, social, relative)


if __name__ == "__main__":
    unittest.main()
