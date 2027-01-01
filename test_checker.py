import unittest

import checker
from collections import Counter
from checker import DOC_TYPES, count_chars, concrete_signals, repeat_stats, template_hits, verdict

AI_PADDED = (
    "在這次的學習經驗中，讓我深刻體會到團隊合作的重要性，也培養了我的能力。"
    "透過持續的學習與累積，我提升了自己的能力，開拓了我的視野，受益良多。"
    "這段經驗讓我學到，只要持續精進，就能奠定堅實的基礎。"
    "未來我也會持續學習，累積更多經驗，培養更強的能力，深刻體會學習的重要性，讓我成長為更好的人。"
)

GROUNDED = "高二那年我帶 6 人小組做專題，3 週內訪談了 42 位使用者，把結案時間從 8 週壓到 5 週。"

# 2026-12-28 驗證真實 AI 生成文後新增的句型：不僅句型、排比、逐漸/更加
AI_STYLE_V2 = (
    "這段經歷不僅拓展了我的專業視野，更讓我重新思考專業的意義，"
    "也培養了我的耐心。我逐漸認識到，唯有以科學為基礎、以關懷為核心，"
    "才能更加理解這份工作的價值。每一次的觀察、每一次的反思，"
    "都讓我深刻地認識到成長的重要。"
)


class TestChecker(unittest.TestCase):
    def test_count_chars_ignores_whitespace(self):
        self.assertEqual(count_chars("自 傳\n測 試"), 4)

    def test_template_hits_on_ai_padded_text(self):
        self.assertEqual(sum(template_hits(AI_PADDED).values()), 9)

    def test_template_hits_on_ai_style_v2(self):
        # 不僅句型、排比、逐漸/更加句型都要抓到，總數須達警告門檻
        self.assertGreaterEqual(sum(template_hits(AI_STYLE_V2).values()), 8)

    def test_no_template_hits_on_grounded_text(self):
        self.assertEqual(sum(template_hits(GROUNDED).values()), 0)

    def test_concrete_signals(self):
        signals, per_k = concrete_signals(AI_PADDED)
        self.assertEqual((signals, per_k), (0, 0.0))
        signals, per_k = concrete_signals(GROUNDED)
        self.assertGreaterEqual(signals, 4)
        self.assertGreater(per_k, 3)

    def test_repeat_stats(self):
        self.assertEqual(repeat_stats(AI_PADDED)["能力"], 3)

    def test_verdict_flags_over_limit(self):
        notes = verdict(3000, 1000, {}, {}, 5.0)
        self.assertTrue(any("3.0 倍" in n for n in notes))

    def test_verdict_no_limit_uses_recommended_range(self):
        # 無簡章限制：1,000–1,200 建議範圍，超太多一樣警告
        self.assertTrue(any("建議的 1000–1200 字內" in n
                            for n in verdict(1100, 0, {}, {}, 5.0, has_limit=False)))
        self.assertTrue(any("兩倍以上" in n
                            for n in verdict(3006, 0, {}, {}, 5.0, has_limit=False)))
        self.assertTrue(any("明顯超過" in n
                            for n in verdict(1800, 0, {}, {}, 5.0, has_limit=False)))

    def test_doc_type_presets(self):
        # 多元表現綜整心得：一般大學至多 800 字；自傳建議 1,000–1,200
        self.assertEqual(DOC_TYPES["diverse-summary"][1], 800)
        self.assertEqual(DOC_TYPES["autobiography"][:2], (1000, 1200))
        lo, hi, _, _ = DOC_TYPES["diverse-summary"]
        self.assertTrue(any("兩倍以上" in n for n in
                            verdict(1700, 0, {}, {}, 5.0, has_limit=False, rec_low=lo, rec_high=hi)))


if __name__ == "__main__":
    unittest.main()


class EvidenceCoverageTest(unittest.TestCase):
    def test_coverage_counts_supported_claims(self):
        rows = [("主導英語話劇", "照片", True),
                ("物理競賽得獎", "證書", False),
                ("", "照片", True)]
        supported, total, unsupported = checker.evidence_coverage(rows)
        self.assertEqual((supported, total), (1, 2))
        self.assertEqual(unsupported, ["物理競賽得獎"])

    def test_diverse_summary_skips_signal_check(self):
        notes = checker.verdict(700, 800, {}, checker.Counter(), 0,
                                has_limit=True, check_signals=False)
        self.assertFalse(any("具體訊號少" in n for n in notes))
        self.assertTrue(any("指向證據" in n for n in notes))


class RiskAssessmentTest(unittest.TestCase):
    def test_padded_is_red_grounded_is_green(self):
        band, total, _ = checker.risk_assessment(141, 1000, {"能力": 9}, Counter({"x": 9}), 0)
        self.assertEqual(band, "紅")
        band, total, breakdown = checker.risk_assessment(1100, 1000, {"讓我": 1}, Counter(), 24, has_limit=False)
        self.assertEqual((band, total), ("綠", 0))

    def test_triple_limit_is_red_alone(self):
        band, _, _ = checker.risk_assessment(3006, 1000, {}, Counter(), 5)
        self.assertEqual(band, "紅")

    def test_evidence_unfilled_not_penalized(self):
        base = checker.risk_assessment(1100, 1000, {}, Counter(), 24, has_limit=False)
        filled = checker.risk_assessment(1100, 1000, {}, Counter(), 24, has_limit=False, evidence=(1, 4))
        self.assertEqual(base[1], 0)
        self.assertEqual(filled[1], 20)


class ClaimSufficiencyTest(unittest.TestCase):
    def test_gold_medal_is_not_champion(self):
        ok, reasons = checker.claim_sufficiency("生物奧林匹亞冠軍", "2025 全國生物奧林匹亞決賽金獎")
        self.assertFalse(ok)
        self.assertIn("金獎不等於冠軍", reasons[0])

    def test_exact_award_wording_passes(self):
        ok, _ = checker.claim_sufficiency("生物奧林匹亞金獎", "2025 全國生物奧林匹亞決賽金獎，全國 300 人參賽")
        self.assertTrue(ok)

    def test_vague_description_insufficient(self):
        ok, _ = checker.claim_sufficiency("參加競賽得獎", "得獎")
        self.assertFalse(ok)
