"""Names that belong to LineageOS' own downloads must keep their spelling.

Renaming LineageOS to YiuOS in this copy also changed some of these, and the
build then looked for folders and parts that do not exist.
"""

import pathlib
import re
import subprocess
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
WRONG = [
    r"prebuilts/tools-yiuos",
    r"framework_compatibility_matrix\.yiuos",
    r"\byiuos\.intent\.action",
    r"yiuosVarsPlugin",
    r"api/yiuos_current",
    r"snippets/yiuos\.xml",
    r"YiuOS/mirror",
    r"ro\.yiuoslegal",
]


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


class NamesTest(unittest.TestCase):
    def test_names_of_lineageos_downloads_are_kept(self):
        files = subprocess.run(["git", "-C", ROOT, "grep", "-nIE", "|".join(WRONG).replace(r"\b", ""),
                                "--", ".", ":!docs", ":!tests"], capture_output=True, text=True)
        self.assertEqual(files.stdout, "")

    def test_settings_can_read_the_version(self):
        # LineageOS' Settings and TV settings read these by name.
        for name in ("version", "display.version", "build.version"):
            self.assertRegex(read("config/version.mk"), rf"ro\.lineage\.{re.escape(name)}=")

    def test_every_own_package_is_defined_here(self):
        files = subprocess.run(["git", "-C", ROOT, "ls-files", "*.mk", "*.bp", ":!legacy"],
                               capture_output=True, text=True, check=True).stdout.split()
        text = {f: read(f) for f in files}
        defined = set()
        for name, content in text.items():
            defined.update(re.findall(r'\bname:\s*"([^"]+)"', content))
        wanted = set()
        for content in text.values():
            for line in re.findall(r"PRODUCT_PACKAGES\w*\s*\+?=(.*)", content.replace("\\\n", " ")):
                wanted.update(w for w in line.split() if "yiuos" in w.lower())
        self.assertTrue(wanted)
        self.assertEqual(wanted - defined, set())

    def test_no_google_account_as_place_for_contacts(self):
        overlay = read("overlay/rro_packages/LineageFrameworksOverlay/res/values/config.xml")
        self.assertIn("at.bitfire.davdroid", overlay)
        self.assertNotIn("com.google", overlay)

    def test_the_base_is_written_down(self):
        self.assertRegex(read("LINEAGE_BASE"), r"^[0-9a-f]{40}\n$")


if __name__ == "__main__":
    unittest.main()
