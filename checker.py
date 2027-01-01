#!/usr/bin/env python3
"""AI 備審檢查工具：字數、重複詞、模板句型、具體訊號、證據對照。"""
import argparse
import re
import sys
from collections import Counter

# 文件類型預設：(建議下限, 建議上限, 預設是否有簡章限制, 預設限制)
# 自傳建議 1,000–1,200（作者標準）；多元表現綜整心得一般大學至多 800 字；
# 學習歷程自述無統一字數規定，建議範圍待作者驗證調整。
DOC_TYPES = {
    "autobiography": (1000, 1200, False, 1000),
    "self-statement": (800, 1200, False, 1000),
    "diverse-summary": (600, 800, True, 800),
    "other": (800, 1200, False, 1000),
}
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

def concrete_signals(text):
    """數字、年份、百分比等具體訊號，每千字出現次數。

    注意：這不是證據密度。證據密度是整份審查資料的概念——主張與附件
    （照片、證書、第三方證明）的對應關係，見 evidence_coverage()。
    具體訊號只檢查文字層：主張旁邊有沒有具體的人事時地物。
    多元表現綜整心得不適用（心得負責綜整與指向證據）。"""
    signals = re.findall(r"\d+(?:\.\d+)?\s*(?:%|小時|次|名|屆|年|月|分|公分|公斤|元)?", text)
    chars = count_chars(text)
    per_k = len(signals) / chars * 1000 if chars else 0
    return len(signals), round(per_k, 1)

def verdict(chars, limit, repeats, templates, density_per_k, has_limit=True, rec_low=1000, rec_high=1200, check_signals=True):
    notes = []
    if not has_limit:
        # 無簡章限制：用該文件類型的建議字數當參考，超太多一樣要處理
        if chars > rec_high * 2:
            notes.append(f"字數 {chars}，是建議上限 {rec_high} 的兩倍以上——沒有限制也不該寫這麼長，重點先砍出來")
        elif chars > rec_high * 1.25:
            notes.append(f"字數 {chars}，明顯超過建議的 {rec_low}–{rec_high} 字——檢查冗字，重點可能散了")
        elif chars > rec_high:
            notes.append(f"字數 {chars}，略超過建議的 {rec_low}–{rec_high} 字，小幅刪減即可")
        elif chars >= rec_low:
            notes.append(f"字數 {chars}，在建議的 {rec_low}–{rec_high} 字內")
        elif chars >= rec_low * 0.8:
            notes.append(f"字數 {chars}，略低於建議的 {rec_low}–{rec_high} 字，確認證據是否足夠")
        else:
            notes.append(f"字數 {chars}，低於建議的 {rec_low}–{rec_high} 字不少——內容或證據可能不足")
    ratio = chars / limit if (has_limit and limit) else 0
    if has_limit and ratio > 2:
        notes.append(f"字數 {chars}，是限制 {limit} 的 {ratio:.1f} 倍——重點還沒想清楚，先砍到限制內")
    elif has_limit and ratio > 1.3:
        notes.append(f"字數 {chars}，超過限制 {limit} 三成以上，需要刪減")
    elif has_limit and ratio > 1:
        notes.append(f"字數 {chars}，略超限制 {limit}，小幅刪減即可")
    elif has_limit:
        notes.append(f"字數 {chars}，在限制 {limit} 內")
    heavy = {w: c for w, c in repeats.items() if c >= 6}
    if heavy:
        notes.append("重複詞過多：" + "、".join(f"{w} {c} 次" for w, c in heavy.items()) + "——同一句型反覆收尾的訊號")
    total_t = sum(templates.values())
    if total_t >= 5:
        notes.append(f"模板反思句型 {total_t} 處——換個名字也能用的句子——問題是太 AI，不是證據不足；回到原始素材，用你自己的判斷和具體經歷重寫")
    if check_signals and density_per_k < 3:
        notes.append(f"具體訊號少（每千字 {density_per_k} 個數字）——主張旁邊缺具體的人事時地物，確認審查資料裡有對應證據")
    if not check_signals:
        notes.append("綜整心得負責綜整與指向證據，不查具體訊號——確認每段經歷在多元表現附件裡都有對應的照片、證書或證明")
    return notes

# 主張敘述的證據性判斷：證書上寫什麼就寫什麼，獎項等級不能自己升級。
SUPERLATIVES = ["冠軍", "第一名", "全國第一", "最佳", "最優秀"]
AWARD_LEVELS = ["金獎", "銀獎", "銅獎", "一等獎", "二等獎", "三等獎", "優等", "佳作", "入圍", "決賽", "複賽", "初賽"]

def claim_sufficiency(claim, description):
    """回傳 (是否足夠, 原因列表)。description 是使用者敘述證據內容。"""
    reasons = []
    desc = (description or "").strip()
    if len(desc) < 8:
        reasons.append("敘述太簡略：寫出證據上實際的名稱、等級與年份，例「2025 全國生物奧林匹亞決賽金獎」")
        return False, reasons
    for word in SUPERLATIVES:
        if word in claim and word not in desc:
            level = next((lv for lv in AWARD_LEVELS if lv in desc), None)
            if level:
                reasons.append(f"主張寫「{word}」但證據是「{level}」：{level}不等於{word}，照證書原文寫清楚")
            else:
                reasons.append(f"主張寫「{word}」但敘述沒寫名次或等級：照證書原文寫清楚")
    if not any(ch.isdigit() for ch in desc):
        reasons.append("敘述沒有年份或數字：補上年份、名次或人數，例「2025 年、全國 300 人參賽」")
    return not reasons, reasons

def evidence_coverage(rows):
    """證據對照清單：rows 為 (主張, 證據類型, 是否附上) 列表。

    證據密度 = 有附件證據支撐的主張比例。工具看不到附件本身，
    只能幫學生盤點主張與證據的對應關係。回傳 (有證據數, 總主張數, 無證據主張列表)。
    """
    claims = [(c, t, a) for c, t, a in rows if c.strip()]
    supported = [c for c, t, a in claims if a and t.strip()]
    unsupported = [c for c, t, a in claims if not (a and t.strip())]
    return len(supported), len(claims), unsupported

# 灌水風險權重（作者定方向，案例驗證校準）：算的是風險不是品質，
# 每一分都要能拆開解釋。模板密度權重最高，具體訊號只是代理指標權重最低。
def risk_assessment(chars, limit, repeats, templates, density_per_k,
                    has_limit=True, rec_low=1000, rec_high=1200,
                    doc_type="autobiography", evidence=None):
    """回傳 (級別, 總分, 明細列表)。evidence 為 (有證據數, 總主張數) 或 None（未盤點不扣分）。"""
    breakdown = []
    # 模板句型密度（每千字）
    total_t = sum(templates.values())
    t_density = total_t / chars * 1000 if chars else 0
    if t_density >= 10: pts = 40
    elif t_density >= 5: pts = 30
    elif t_density >= 3: pts = 15
    elif t_density >= 1: pts = 5
    else: pts = 0
    if doc_type == "diverse-summary" and pts:
        pts = min(50, round(pts * 1.25))  # 800 字裡的模板句比例上更嚴重
    if pts: breakdown.append((f"模板句型密度（每千字 {t_density:.1f} 處）", pts))
    # 字數倍率
    ratio = chars / limit if (has_limit and limit) else chars / rec_high
    if ratio > 2: pts = 50  # 兩倍以上單項即紅
    elif ratio > 1.3: pts = 20
    elif ratio > 1: pts = 10
    elif not has_limit and chars < rec_low * 0.8: pts = 5
    else: pts = 0
    if pts: breakdown.append((f"字數（{'限制' if has_limit else '建議上限'}的 {ratio:.1f} 倍）" if ratio > 1 else "字數偏低", pts))
    # 重複詞（與模板常共現，打折計）
    heavy = max(repeats.values(), default=0)
    pts = 15 if heavy >= 10 else 10 if heavy >= 6 else 5 if heavy >= 4 else 0
    if pts: breakdown.append((f"重複詞（最高 {heavy} 次）", pts))
    # 具體訊號（綜整心得不查）
    if doc_type != "diverse-summary":
        pts = 15 if density_per_k == 0 else 10 if density_per_k < 3 else 0
        if pts: breakdown.append((f"具體訊號少（每千字 {density_per_k} 個）", pts))
    # 證據對照（有盤點才計）
    if evidence and evidence[1] > 0:
        coverage = evidence[0] / evidence[1]
        pts = 20 if coverage < 0.5 else 10 if coverage < 1 else 0
        if pts: breakdown.append((f"證據對照覆蓋率 {evidence[0]}/{evidence[1]}", pts))
    total = sum(p for _, p in breakdown)
    band = "紅" if total >= 50 else "黃" if total >= 25 else "綠"
    return band, total, breakdown


def main():
    ap = argparse.ArgumentParser(description="AI 備審檢查工具")
    ap.add_argument("file", help="要檢查的文字檔 (.txt/.md)")
    ap.add_argument("--limit", type=int, default=1000, help="簡章字數限制，預設 1000")
    ap.add_argument("--no-limit", action="store_true", help="簡章沒有限制：改用該文件類型的建議字數判讀")
    ap.add_argument("--type", choices=list(DOC_TYPES), default="autobiography",
                    help="文件類型：autobiography 自傳 / self-statement 學習歷程自述 / diverse-summary 多元表現綜整心得 / other 其他備審文件")
    args = ap.parse_args()
    with open(args.file, encoding="utf-8") as f:
        text = f.read()
    rec_low, rec_high, _default_has_limit, _default_limit = DOC_TYPES[args.type]
    chars = count_chars(text)
    repeats = repeat_stats(text)
    templates = template_hits(text)
    sig, per_k = concrete_signals(text)
    print(f"字數（不含空白）：{chars}" + (f"（無簡章限制，建議 {rec_low}–{rec_high}）" if args.no_limit else f" / 限制 {args.limit}"))
    print("\n重複詞：")
    for w, c in sorted(repeats.items(), key=lambda x: -x[1]):
        print(f"  {w}：{c} 次")
    print(f"\n模板反思句型：{sum(templates.values())} 處")
    for s, c in templates.most_common():
        print(f"  「{s}」{c} 次")
    print(f"\n具體訊號：{sig} 個，每千字 {per_k} 個" + ("（綜整心得不查此項）" if args.type == "diverse-summary" else ""))
    band, total, breakdown = risk_assessment(chars, args.limit, repeats, templates, per_k,
                                             has_limit=not args.no_limit, rec_low=rec_low,
                                             rec_high=rec_high, doc_type=args.type)
    print(f"\n灌水風險：{band}（{total} 分）" + ("；" + "、".join(f"{k} +{v}" for k, v in breakdown) if breakdown else ""))
    print("\n判讀：")
    for n in verdict(chars, args.limit, repeats, templates, per_k, has_limit=not args.no_limit, rec_low=rec_low, rec_high=rec_high, check_signals=args.type != "diverse-summary"):
        print(f"  - {n}")

if __name__ == "__main__":
    main()
