# Changelog

All notable changes to this project are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/);
versions follow semantic versioning.

## [0.2.1] - 2026-12-28

### Added
- Architecture diagram in README (Mermaid): data flow, privacy boundary
  (essay text never leaves the user's device), shared rule set between web
  and CLI versions, and the validation loop behind rule changes.

## [0.2.0] - 2026-12-28

### Changed
- Template-pattern rules generalized after validation against a freshly
  AI-generated reflection essay (1,443 characters, zero concrete numbers)
  that the first rule set under-flagged (3 hits, below the warning
  threshold):
  - Verb swaps now caught: 提升/培養/拓展/開拓/增強/深化了我的……
  - Added 不僅……更/也 constructions
  - Added 以……為基礎/核心/動力/橋梁/目標 parallelism
  - Added 逐漸/更加 + 認識/理解/體會/意識/明白 phrasing
  - Added 每一次的 repetition
- That essay now flags 26 template hits; grounded writing still flags zero.

### Added
- Regression test for the new pattern families (7 tests total).
- Validation log in README.

## [0.1.0] - 2026-12-28

### Added
- Web version (`index.html`): single static page, all analysis in the
  browser, essay text never uploaded. Live via GitHub Pages.
- Command-line version (`checker.py`), zero dependencies.
- Checks: length vs. stated limit, repeated filler words, template
  reflection patterns, evidence density (concrete numbers per 1,000
  characters), with a plain-language verdict.
- Validated before release against three cases: AI-padded text, grounded
  writing with scene detail, and 3,006 characters against a 1,000 limit.
