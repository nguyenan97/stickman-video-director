"""Drawing jobs follow the project's drawing_family.anchor, with the Midas anchor as fallback."""
import importlib.util
import pathlib
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("b8_workflow", ROOT / "scripts/b8_workflow.py")
wf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wf)


def plan(anchor):
    family = {"references": ["ref.png"]}
    if anchor is not None:
        family["anchor"] = anchor
    return {"width": 1280, "height": 720, "drawing_family": family,
            "characters": [{"id": "a", "identity": {"head": "white"}, "regions": {}}],
            "shots": [{"id": 1, "characters": ["a"], "drawing_states": ["standing"]}]}


class AnchorTest(unittest.TestCase):
    def jobs(self, anchor):
        with tempfile.TemporaryDirectory() as tmp:
            (pathlib.Path(tmp) / "ref.png").write_bytes(b"x")
            return wf.prompts(plan(anchor), tmp)["jobs"]

    def test_custom_anchor_used_for_every_job(self):
        jobs = self.jobs("Simple stick figure, round white head.")
        self.assertTrue(jobs)
        for job in jobs:
            self.assertTrue(job["prompt"].startswith("Simple stick figure, round white head."))
            self.assertNotIn("dark-brown contours", job["prompt"])

    def test_missing_or_blank_anchor_falls_back_to_default(self):
        for anchor in (None, "", "   "):
            for job in self.jobs(anchor):
                self.assertTrue(job["prompt"].startswith(wf.ANCHOR))


if __name__ == "__main__":
    unittest.main()
