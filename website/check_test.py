import os
from pathlib import Path
import subprocess
import sys
import unittest


ROOT = Path(__file__).resolve().parent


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


if __name__ == "__main__":
    unittest.main()
