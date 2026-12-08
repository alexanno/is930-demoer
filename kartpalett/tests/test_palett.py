import json, re, subprocess, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "plugins/kartpalett/skills/fargeskalaer"
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")


def run(*a):
    return subprocess.run([sys.executable, str(SKILL / "scripts/palett.py"), *a], capture_output=True, text=True)


class Data(unittest.TestCase):
    def test_all_scales_valid(self):
        d = json.loads((SKILL / "data/skalaer.json").read_text())
        self.assertEqual(len(d["scales"]), 75)
        for s in d["scales"]:
            for n, cols in s["classes"].items():
                self.assertEqual(len(cols), int(n), s["name"])
                self.assertTrue(all(HEX.match(c) for c in cols), s["name"])

    def test_manifests_parse(self):
        for p in [".claude-plugin/marketplace.json", "plugins/kartpalett/.claude-plugin/plugin.json"]:
            json.loads((ROOT / p).read_text())

    def test_skill_frontmatter(self):
        t = (SKILL / "SKILL.md").read_text()
        self.assertTrue(t.startswith("---\nname: fargeskalaer\n"))
        for f in re.findall(r"\]\((references/[^)]+)\)", t):
            self.assertTrue((SKILL / f).exists(), f)


class Cli(unittest.TestCase):
    def test_get(self):
        r = run("get", "Blues", "-n", "3")
        self.assertEqual(r.stdout.strip(), "#deebf7, #9ecae1, #3182bd")

    def test_viridis_continuous(self):
        self.assertEqual(run("get", "viridis", "-n", "5", "--format", "json").stdout.strip(),
                         '["#440154", "#3b528c", "#21908d", "#5cc963", "#fde725"]')

    def test_reverse_and_alias(self):
        self.assertEqual(run("get", "okabe_ito", "-n", "2", "--reverse", "--format", "json").returncode, 0)

    def test_bad_n(self):
        self.assertNotEqual(run("get", "Blues", "-n", "12").returncode, 0)

    def test_recommend_and_list(self):
        self.assertIn("Okabe-Ito", run("recommend", "--type", "qual", "-n", "8", "--cvd-safe").stdout)
        self.assertIn("| RdBu |", run("list", "--type", "div", "--cvd-safe").stdout)

    def test_cvd(self):
        self.assertEqual(run("get", "Blues", "-n", "3", "--cvd", "deutan").returncode, 0)


if __name__ == "__main__":
    unittest.main()
