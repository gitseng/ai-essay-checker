# AI Essay Checker（AI 備審檢查工具）

A privacy-first checker for university application essays written with AI
assistance. It flags the signals of AI padding — length far over the stated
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

- **Length vs. limit** — an autobiography is normally 1,000–1,300 characters.
  Writing 3,000 against a 1,000 limit is not richness; the point is not yet
  clear.
- **Repeated words** — 能力 / 經驗 / 讓我 ("ability / experience / let me")
  appearing again and again is the fingerprint of AI filler.
- **Template reflection patterns** — 讓我學到 / 培養了我的能力 / 深刻體會
  ("I learned / cultivated my ability / deeply realized") and similar
  sentences that survive a name swap.
- **Evidence density** — concrete numbers per 1,000 characters. Every claim
  should have evidence standing behind it: a scene, a number, a case.

## Architecture

```mermaid
flowchart TD
    User["學生 / 使用者"]
    subgraph Device["使用者裝置 — 文字不離開這裡"]
        Web["網頁版 index.html<br/>瀏覽器內執行"]
        CLI["命令列版 checker.py"]
        Rules["檢查規則<br/>字數 · 重複詞 · 模板句型 · 證據密度"]
        Verdict["判讀 + 原文標黃"]
        Web --> Rules
        CLI --> Rules
        Rules --> Verdict
    end
    User -->|"貼上備審文字"| Web
    User -->|"文字檔"| CLI
    Verdict --> User
    Pages["GitHub Pages<br/>只送靜態頁面"] -.->|"首次載入"| Web
```

No server ever sees the essay: GitHub Pages only delivers the static page,
and every check runs locally. The web and CLI versions share the same rule
set, so a rule change is validated once and applies to both.

Validation loop — how the rules evolve:

```mermaid
flowchart LR
    Cases["真實案例<br/>AI 灌水 / 真人寫法 / 超字數"] --> Validate["作者驗證判讀"]
    Validate -->|"漏抓或誤判"| Generalize["泛化規則"]
    Generalize --> Tests["回歸測試"]
    Tests --> Release["發佈新版<br/>CHANGELOG 記錄"]
    Release --> Cases
```

## Usage

Web version (no install): open `index.html`, paste the essay, set the word
limit from the admission guidelines, run the check. Template sentences are
highlighted in the original text.

Command line:

```bash
python3 checker.py your_essay.txt
python3 checker.py your_essay.txt --limit 1000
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
