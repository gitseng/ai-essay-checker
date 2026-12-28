#!/usr/bin/env python3
"""測試資料評估：跑 tests/cases.jsonl，輸出判讀品質報告。

每列一個案例：id / source（synthetic 或 deidentified）/ doc_type /
has_limit / limit / expected_band（作者判斷的綠黃紅）/ judge / notes / text。
真實學生文字必須先去識別化，且不進公開 repo——公開案例只放合成文字。
"""
import json
import sys
from collections import Counter

import checker

def evaluate(path="tests/cases.jsonl"):
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    results = []
    for r in rows:
        text = r["text"]
        rec_low, rec_high, _, _ = checker.DOC_TYPES[r["doc_type"]]
        band, total, breakdown = checker.risk_assessment(
            checker.count_chars(text), r.get("limit", 1000),
            checker.repeat_stats(text), checker.template_hits(text),
            checker.concrete_signals(text)[1],
            has_limit=r.get("has_limit", True), rec_low=rec_low,
            rec_high=rec_high, doc_type=r["doc_type"])
        results.append({**r, "actual_band": band, "score": total,
                        "breakdown": breakdown, "match": band == r["expected_band"]})
    return results

def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "tests/cases.jsonl"
    results = evaluate(path)
    confusion = Counter((r["expected_band"], r["actual_band"]) for r in results)
    matched = sum(r["match"] for r in results)
    print(f"案例 {len(results)} 篇，判讀一致 {matched} 篇（{matched/len(results):.0%}）" if results else "沒有案例")
    print("\n混淆矩陣（預期 → 實際）：")
    for band in ["綠", "黃", "紅"]:
        row = [confusion.get((band, b), 0) for b in ["綠", "黃", "紅"]]
        print(f"  預期{band}：綠 {row[0]} / 黃 {row[1]} / 紅 {row[2]}")
    misses = [r for r in results if not r["match"]]
    if misses:
        print("\n不一致案例（調規則/權重前先看這些）：")
        for r in misses:
            kind = "誤判（真人被抓）" if r["expected_band"] == "綠" else "漏抓或過輕"
            print(f"  {r['id']}：預期{r['expected_band']} 實際{r['actual_band']}（{r['score']} 分）{kind} — {r.get('notes','')}")

if __name__ == "__main__":
    main()
