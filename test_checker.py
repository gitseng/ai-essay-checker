import unittest

from checker import count_chars, evidence_density, repeat_stats, template_hits, verdict

AI_PADDED = (
    "在這次的學習經驗中，讓我深刻體會到團隊合作的重要性，也培養了我的能力。"
    "透過持續的學習與累積，我提升了自己的能力，開拓了我的視野，受益良多。"
    "這段經驗讓我學到，只要持續精進，就能奠定堅實的基礎。"
    "未來我也會持續學習，累積更多經驗，培養更強的能力，深刻體會學習的重要性，讓我成長為更好的人。"
)

GROUNDED = "高二那年我帶 6 人小組做專題，3 週內訪談了 42 位使用者，把結案時間從 8 週壓到 5 週。"


class TestChecker(unittest.TestCase):
    def test_count_chars_ignores_whitespace(self):
        self.assertEqual(count_chars("自 傳\n測 試"), 4)

    def test_template_hits_on_ai_padded_text(self):
        self.assertEqual(sum(template_hits(AI_PADDED).values()), 9)

    def test_no_template_hits_on_grounded_text(self):
        self.assertEqual(sum(template_hits(GROUNDED).values()), 0)

    def test_evidence_density(self):
        signals, per_k = evidence_density(AI_PADDED)
        self.assertEqual((signals, per_k), (0, 0.0))
        signals, per_k = evidence_density(GROUNDED)
        self.assertGreaterEqual(signals, 4)
        self.assertGreater(per_k, 3)

    def test_repeat_stats(self):
        self.assertEqual(repeat_stats(AI_PADDED)["能力"], 3)

    def test_verdict_flags_over_limit(self):
        notes = verdict(3000, 1000, {}, {}, 5.0)
        self.assertTrue(any("3.0 倍" in n for n in notes))


if __name__ == "__main__":
    unittest.main()
