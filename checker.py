#!/usr/bin/env python3
"""AI 備審檢查工具：字數、重複詞、模板句型、證據密度。"""
import argparse
import re
import sys
from collections import Counter

REPEAT_WORDS = ["能力", "經驗", "學習", "讓我", "累積", "培養", "持續", "精進", "重要性", "體會"]
TEMPLATE_PATTERNS = [
    r"讓我(學到|體會|了解|認識|成長)",
    # 提升/培養/拓展了我的……（換名詞也抓得到，2026-12-28 驗證後泛化）
    r"(提升|培養|拓展|開拓|增強|深化)了(我的|自己的)",
    r"深刻地?(體會|認識|理解|感受到|了解到)",
    r"受益良多",
    r"獲益匪淺",
    r"奠定了?(堅實的?)?基礎",
    # 以下為驗證真實 AI 生成文後新增：不僅句型、排比、逐漸/更加句型
    r"不僅[^。]{0,40}?(更|也)",
    r"以[^，。]{2,6}為(基礎|核心|動力|橋梁|目標)",
    r"每一次的",
    r"(逐漸|更加)(認識|理解|體會|意識|明白)",
]

def count_chars(text):
    return len(re.sub(r"\s", "", text))

def repeat_stats(text):
    return {w: text.count(w) for w in REPEAT_WORDS}

def template_hits(text):
    hits = []
    for pat in TEMPLATE_PATTERNS:
        for m in re.finditer(pat, text):
            hits.append(m.group(0))
    return Counter(hits)

def evidence_density(text):
    """數字、年份、百分比等具體證據訊號，每千字出現次數。"""
    signals = re.findall(r"\d+(?:\.\d+)?\s*(?:%|小時|次|名|屆|年|月|分|公分|公斤|元)?", text)
    chars = count_chars(text)
    per_k = len(signals) / chars * 1000 if chars else 0
    return len(signals), round(per_k, 1)

def verdict(chars, limit, repeats, templates, density_per_k):
    notes = []
    ratio = chars / limit if limit else 0
    if ratio > 2:
        notes.append(f"字數 {chars}，是限制 {limit} 的 {ratio:.1f} 倍——重點還沒想清楚，先砍到限制內")
    elif ratio > 1.3:
        notes.append(f"字數 {chars}，超過限制 {limit} 三成以上，需要刪減")
    elif ratio > 1:
        notes.append(f"字數 {chars}，略超限制 {limit}，小幅刪減即可")
    else:
        notes.append(f"字數 {chars}，在限制 {limit} 內")
    heavy = {w: c for w, c in repeats.items() if c >= 6}
    if heavy:
        notes.append("重複詞過多：" + "、".join(f"{w} {c} 次" for w, c in heavy.items()) + "——同一句型反覆收尾的訊號")
    total_t = sum(templates.values())
    if total_t >= 5:
        notes.append(f"模板反思句型 {total_t} 處——換個名字也能用的句子，刪掉重寫")
    if density_per_k < 3:
        notes.append(f"證據密度低（每千字 {density_per_k} 個具體數字）——句子後面沒有站著證據")
    return notes

def main():
    ap = argparse.ArgumentParser(description="AI 備審檢查工具")
    ap.add_argument("file", help="要檢查的文字檔 (.txt/.md)")
    ap.add_argument("--limit", type=int, default=1000, help="簡章字數限制，預設 1000")
    args = ap.parse_args()
    with open(args.file, encoding="utf-8") as f:
        text = f.read()
    chars = count_chars(text)
    repeats = repeat_stats(text)
    templates = template_hits(text)
    sig, per_k = evidence_density(text)
    print(f"字數（不含空白）：{chars} / 限制 {args.limit}")
    print("\n重複詞：")
    for w, c in sorted(repeats.items(), key=lambda x: -x[1]):
        print(f"  {w}：{c} 次")
    print(f"\n模板反思句型：{sum(templates.values())} 處")
    for s, c in templates.most_common():
        print(f"  「{s}」{c} 次")
    print(f"\n證據訊號：{sig} 個，每千字 {per_k} 個")
    print("\n判讀：")
    for n in verdict(chars, args.limit, repeats, templates, per_k):
        print(f"  - {n}")

if __name__ == "__main__":
    main()
