"""Run: python -m unittest discover tests"""
import sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import variety_check as v

EX = ROOT / "examples"
NEW = EX / "ep17-sounds-getting-closer.md"
OLD = [EX / "ep08-deadly-nature.md", EX / "ep08-refuse-to-die.md"]


def flagged(ep, history):
    return [m for level, m in v.check(ep, history) if level != "OK"]


class VarietyCheck(unittest.TestCase):
    def setUp(self):
        self.new, self.old = v.parse(NEW), [v.parse(p) for p in OLD]

    def test_reads_all_beats_in_both_prompt_formats(self):
        for ep in [self.new, *self.old]:
            self.assertEqual(set(ep["beats"]), set(v.BEATS), ep["path"].name)

    def test_new_example_is_clean(self):
        self.assertEqual(flagged(self.new, self.old), [])

    def test_old_template_is_flagged_as_repetitive(self):
        msgs = " | ".join(flagged(self.old[1], [self.old[0]]))
        self.assertIn("5 of 5 items open", msgs)
        self.assertIn("like past episodes", msgs)
        self.assertIn("[gasp]", msgs)

    def test_shape_rests_for_four_episodes(self):
        def past(n, shape): return {**self.old[0], "n": n, "shape": shape}
        used_recently = [past(16, "suspect"), past(15, "closer")]
        rested = [past(16, "suspect"), past(15, "argument"), past(14, "open-case"), past(13, "false-finish"), past(12, "closer")]
        self.assertTrue(any("let it rest" in m for m in flagged(self.new, used_recently)))
        self.assertFalse(any("let it rest" in m for m in flagged(self.new, rested)))

    def test_unfilled_template_needs_fixing(self):
        ep = v.parse(ROOT / "channel" / "EPISODE_TEMPLATE.md")
        fixes = [m for level, m in v.check(ep, []) if level == "FIX"]
        self.assertTrue(any("SHAPE" in m for m in fixes) and any("MUSIC RIGHTS" in m for m in fixes))

    def test_shapes_match_the_guide(self):
        guide = (ROOT / "channel" / "SUSPENSE.md").read_text(encoding="utf-8")
        for s in v.SHAPES:
            self.assertIn(f"| `{s}` |", guide)


if __name__ == "__main__":
    unittest.main()
