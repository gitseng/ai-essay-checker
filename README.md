# AI Essay Checker（AI 備審檢查工具）

A privacy-first checker for the written parts of a university application
dossier — autobiography, learning-portfolio self-statement （學習歷程自述）,
diverse-performance summary （多元表現綜整心得）, and other review documents —
written with AI assistance. It flags the signals of AI padding — length far over the stated
limit, repeated filler words, template reflection sentences that would work
with any name substituted, and claims with no evidence behind them.

**Live demo:** https://gitseng.github.io/ai-essay-checker/

**Privacy by design:** the web version is a single static page. All analysis
runs in the browser; essay text is never uploaded to any server. That matters
because application essays are personal — students will only paste real text
into a tool they trust.

## Why this exists

AI can polish an essay; it should not ghostwrite one. When a student hands AI
a one-line instruction with no context and no grounding material, the output
is fluent, generic, and three times the word limit. This tool turns years of
admissions-coaching judgment into checks a student can run before submitting:

- **Length vs. limit, by document type** — each document type carries its
  own default: autobiography recommended 1,000–1,200 characters;
  diverse-performance summary capped at 800 characters in general
  university admissions; learning-portfolio self-statement has no unified
  limit and follows each department's rules. When the guidelines set no
  limit, the tool still checks against the recommended range — no limit
  does not mean unlimited.
  Writing 3,000 against a 1,000 limit is not richness; the point is not yet
  clear.
- **Repeated words** — 能力 / 經驗 / 讓我 ("ability / experience / let me")
  appearing again and again is the fingerprint of AI filler.
- **Template reflection patterns** — 讓我學到 / 培養了我的能力 / 深刻體會
  ("I learned / cultivated my ability / deeply realized") and similar
  sentences that survive a name swap.
- **Concrete signals** — numbers per 1,000 characters in the text layer.
  This is not evidence density (see below); it only checks whether claims
  sit next to concrete who/when/where detail. Skipped for the
  diverse-performance summary, whose job is to synthesize and point at
  evidence, not to contain it.
- **Evidence mapping** — a checklist where the student lists each claim
  and the attachment evidence behind it (photo, certificate, third-party
  proof, work sample, transcript). No file upload; the tool inventories
  the claim-to-evidence mapping.

## Architecture

Design judgment process — the decisions behind the tool, in order:

```mermaid
flowchart TD
    Start([開始：發現問題]) --> Problem[學生備審 AI 灌水<br/>限制 1,000 字寫到 3,000 字]
    Problem --> Standards[盤點真實案例，定標準<br/>依文件類型：自傳 / 自述 / 綜整心得]
    Standards --> Cost{誤判 / 漏抓<br/>哪個代價大？}
    Cost --> Conservative[誤傷真人寫法代價較大<br/>門檻保守，判讀只提示檢查，不下定罪]
    Conservative --> Ruleable{判斷能規則化？}
    Ruleable -->|否：精神與深度| Human[留給人工判斷，不打分]
    Ruleable -->|是| Rules[定義檢查規則與門檻<br/>重複 ≥6 · 模板 ≥5 · 具體訊號 &lt;3]
    Rules --> EvidenceLayer{證據密度在哪一層？}
    EvidenceLayer -->|附件：照片 / 證書 / 證明| Mapping[文字層查具體訊號<br/>整份資料查主張—證據對照]
    Mapping --> Weight[灌水風險權重<br/>綠黃紅 + 明細，不是品質分數]
    Weight --> Cause[紅燈動作跟著主因<br/>太 AI / 字數 / 證據不足]
    Cause --> LLM{用 LLM 打分？}
    LLM -->|否：黑箱無法反駁| RuleBased[規則式檢查 + 原文標黃]
    RuleBased --> Upload{文字上傳伺服器？}
    Upload -->|否：備審是個人資料| Local[瀏覽器本機運算<br/>網頁版 + CLI 共用同一套規則]
    Local --> UX[使用順序寫在最上面<br/>可略過步驟標明，略過不計分]
    UX --> Build[架構與功能設計（作者）<br/>實作 AI 協作]
    Build --> Validate[作者驗證 + 測試案例集<br/>一致率 / 混淆矩陣 / 誤判漏抓]
    Validate --> OK{判讀符合標準？}
    OK -->|否| Rules
    OK -->|是| Next{學生下一步？}
    Next -->|只刪模板句| Evasion[只是降低 AI 感<br/>導回原始素材]
    Evasion --> Rewrite
    Next -->|回素材重寫| Rewrite[用自己的判斷和具體經歷重寫<br/>證據照證書原文寫，不升級]
    Rewrite --> Publish[/發佈：GitHub + Pages<br/>推版前先告知修改內容/]
```

How a check runs:

```mermaid
flowchart TD
    Start([開始]) --> Step1[/第一步：貼文字，選文件類型與字數限制/]
    Step1 --> Empty{文字為空？}
    Empty -->|是：提示貼上| Step1
    Empty -->|否| HasLimit{有簡章字數限制？}
    HasLimit -->|是| ByLimit[照簡章限制判讀]
    HasLimit -->|否| ByRange[照該文件類型建議字數判讀<br/>沒有限制不代表無限寫]
    ByLimit --> Calc[第二步：計算指標<br/>字數 · 重複詞 · 模板密度 · 具體訊號]
    ByRange --> Calc
    Calc --> Risk[加權灌水風險：綠 / 黃 / 紅<br/>每一分列明細]
    Risk --> Cause{最大扣分項？}
    Cause -->|模板| TooAI[紅：太 AI，回素材用自己的判斷重寫]
    Cause -->|字數| TooLong[紅：字數先砍到限制內]
    Cause -->|證據| NoEvidence[紅：主張缺附件證據]
    TooAI --> Step3
    TooLong --> Step3
    NoEvidence --> Step3
    Cause -->|無| Step3{第三步：證據對照<br/>可略過？}
    Step3 -->|略過| Final
    Step3 -->|盤點| Claims[抓事實主張<br/>反思句 / 未來計畫 / 否定 / 他人成就排除]
    Claims --> Describe[填證據敘述 + 類型 + 已附上<br/>類型照內容選：證書 / 工作照 / 合照]
    Describe --> Sufficient{敘述證據性足夠？<br/>金獎不等於冠軍}
    Sufficient -->|否| FixWording[照證書原文改寫主張]
    FixWording --> Describe
    Sufficient -->|是| Confirm[按確認，看最終結果]
    Confirm --> Final[/最終結果：級別 + 明細 + 證據覆蓋率 + 下一步/]
    Final --> Export{匯出 JSON？}
    Export -->|未勾選原文| MetricsOnly[只匯出指標，原文因隱私不放入]
    Export -->|否| Again{修改後重查？}
    MetricsOnly --> Again
    Again -->|是| Step1
    Again -->|否| End([結束])
```

No server ever sees the text: GitHub Pages only delivers the static page,
and every check runs on the user's device. The web and CLI versions share
the same rule set, so a rule change is validated once and applies to both.
Diagrams and attached evidence are out of scope — figures do not count
toward the word count.

## Usage

Web version (no install): open `index.html`, paste the essay, set the word
limit from the admission guidelines, run the check. Template sentences are
highlighted in the original text.

Command line:

```bash
python3 checker.py your_essay.txt
python3 checker.py your_essay.txt --limit 1000
python3 checker.py your_essay.txt --no-limit   # no guideline limit: use the 1,000–1,200 recommendation
```

Tests:

```bash
python3 -m unittest test_checker.py
```

## Design decisions

- **Rules, not an LLM call.** The checks are deterministic and explainable:
  every flag points at the exact words that triggered it. A student can argue
  with a rule; they cannot argue with a black-box score.
- **No upload, no account, no tracking.** A static page plus a Python script
  with zero dependencies. Nothing to breach, nothing to maintain.
- **Judgment stays human.** The tool does inventory and filtering; it does
  not score depth or spirit. That part still belongs to the writer and the
  reviewer.

## How the rules were formulated

The rules were not invented from theory; each one came from a pattern
observed in real application writing, then set conservatively so genuine
writing is not flagged (a false positive costs more than a miss — see the
design judgment flow above).

**Length.** A real submission arrived at roughly 3,000 characters against a
1,000-character limit, with about 1,000 characters of filler. Length is
therefore judged as a ratio to the stated limit (slightly over / 30% over /
double), and when guidelines set no limit, against a recommended range per
document type instead of passing silently.

**Repeated words.** In one real case, 能力 ("ability") appeared 27 times,
經驗 ("experience") 23 times, and 讓我 ("let me…") 15 times in a single
autobiography, while a strong grounded autobiography used 讓我 and 體會
once each. The watch list （能力 / 經驗 / 學習 / 讓我 / 累積 / 培養 / 持續 /
精進 / 重要性 / 體會） comes from that contrast. The warning threshold is
6 occurrences of one word — high enough that normal writing stays clear.

**Template reflection patterns.** The test is name-swappability: a sentence
that still works with another student's name substituted carries no
evidence about this student. Pattern families: 讓我學到/體會/認識…,
（提升/培養/拓展/開拓/增強/深化）了我的…, 深刻（地）體會/認識/理解…,
不僅……更/也 constructions, 以……為基礎/核心/動力/橋梁 parallelism,
逐漸/更加 + 認識/理解/明白 phrasing, 每一次的 repetition, and stock
closers （受益良多 / 獲益匪淺 / 奠定堅實的基礎）. Warning at 5 or more.
The first version only matched fixed collocations like 培養了我的能力；
validation against a freshly AI-generated essay showed verb swaps
（拓展了我的專業視野， 培養了我的耐心） slipping through, so the patterns
were generalized (that essay went from 3 hits to 26; grounded writing
stayed at 0).

**Concrete signals vs. evidence density.** These are different layers, and
conflating them was a design error caught in review. Evidence density is a
property of the whole dossier: in real application files, the summary
essay (about 1,000 characters) synthesizes a few experiences and points at
them, while the evidence — activity photos, certificates, experiment
records, third-party proof — lives in separate attachment files tens of
pages long. Demanding numbers inside an 800-character summary aims at the
wrong layer. So: the diverse-performance summary skips the signal check
and is prompted to point at attachments instead; autobiography and
self-statement keep a concrete-signals check (numbers per 1,000
characters, warn below 3) as a text-layer proxy for "claims sit next to
specifics", explicitly not as evidence density. Only Arabic numerals
count — Chinese numerals like 一個/一次 are too common to signal
specifics, at the cost of undercounting purely Chinese-written detail.
Actual evidence density is handled by the evidence-mapping checklist:
claims listed against attachment evidence, coverage counted, unsupported
claims flagged. The tool cannot see the attachments themselves — that
boundary is stated, not hidden.

**Depth.** No depth does not mean ugly sentences. It means no through-line,
no choice with a cost, no change in judgment — only adjectives and
conclusions. Template reflection sentences are the detectable surface of
that absence: a sentence that survives a name swap contains no decision
this student made. The tool flags the surface; whether the writing has
spirit and depth remains human judgment, and the tool does not score it.

**Usage order up front.** The page states the sequence before any input:
paste and choose type/limit, run the check, then evidence mapping —
explicitly skippable, and skipped means not scored. A step that only
appears after another action, without being announced first, reads as
missing; optional steps must say so where they are introduced, not where
they happen.

**Risk weighting.** The weighted output is padding risk, not a quality
score, and every point is itemized so the student can see why. Template
density (per 1,000 characters) weighs most, length ratio next (over twice
the limit is red on its own), repeated words are discounted because they
co-occur with templates, concrete signals weigh least as a proxy, and
evidence-mapping coverage counts only when the student fills the
checklist with descriptions that match the claim — award wording cannot
be upgraded (a gold medal is not a championship; write the certificate's
exact name, level, and year), and vague descriptions do not count as
supported; unfilled is "not inventoried", not zero. The summary essay
weights templates heavier (a template sentence in 800 characters is
proportionally worse) and signals not at all. Bands: green (text layer
can ship), yellow (check the highlights), red (back to source material).
No 0–100 quality score: students would optimize the number instead of
adding evidence.

**Validation cases.** Rules are checked against four kinds of text before
release: AI-padded writing, grounded writing with scene detail, text far
over the limit, and freshly AI-generated essays. A rule change must flag
the padded cases without flagging the grounded one, and is recorded in
the CHANGELOG with its reason.

## Testing with real cases

Quality is tracked with a case dataset, not anecdotes. `tests/cases.jsonl`
holds one case per line (document type, limit, the author's expected
band, notes, text); `python3 evaluate.py` runs every case and reports
agreement, a green/yellow/red confusion matrix, and each mismatch labeled
false-positive or miss. Rule or weight changes must not regress the set.
Public cases are synthetic only — real student text is de-identified and
kept out of the public repo. The web version can export a check result as
JSON (metrics and band; original text only if the tester opts in) so
testers can send results back without any server collecting essays.

## Validation log

Full version history: [CHANGELOG.md](CHANGELOG.md)

- 2026-12-28: validated against three cases (AI-padded, grounded, and
  3,006 characters against a 1,000 limit) before first release.
- 2026-12-28: a freshly AI-generated reflection essay (1,443 characters, zero
  concrete numbers) exposed template patterns the first rule set missed —
  不僅……更/也 constructions, 以……為核心 parallelism, 逐漸/更加認識
  phrasing, and verb swaps like 拓展了我的專業視野. Rules generalized;
  grounded writing still scores zero template hits.

## Built with AI assistance

Architecture and functional design are the author's, drawn from
admissions-coaching experience: the checks, the rules, and the product
decisions. The implementation — Python CLI, web page, tests, and this README
draft — was built with an AI coding assistant. The author's role on the code
side is validation: verifying the tool's behavior against real coaching
cases and deciding what ships. Context and grounding first, AI for drafting
and checking, human judgment for the result — the same way this tool itself
prescribes.

架構與功能設計為作者本人，來自升學輔導經驗；程式實作為 AI 協作完成，
作者負責驗證工具行為是否符合真實案例，並決定最終版本。

## 原則

AI 可以潤稿，不是代筆。
context 跟 grounding 先給好：原始素材整理完，再讓 AI 幫忙。
AI 潤稿之後，自己重寫一次。
