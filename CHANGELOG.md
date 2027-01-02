# Changelog

All notable changes to this project are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/);
versions follow semantic versioning.

## [0.7.9] - 2027-01-02

### Changed
- Document type comes first and routes the page: autobiography shows
  only the text check; self-statement and diverse summary show the
  inventory (collapsed, skippable) and claim mapping. Hints shortened.

## [0.7.8] - 2027-01-01

### Added
- Privacy note up front: no file upload because personal data is not
  collected; describe attachments honestly, the tool checks mapping only.
- Attachment count limits: course outcomes over 3 and diverse
  performance over 10 are flagged, since reviewers never see the excess.

## [0.7.7] - 2027-01-01

### Fixed
- Claim picking restored to usefulness: up to 8 claims, bare internship
  mentions without specifics no longer crowd out awards, hours, and roles.
- Evidence rows record which dossier attachment holds the evidence
  (diverse-performance, course-outcome, other supporting material),
  because learning-portfolio evidence is presented as attachments.
- Usage order reordered: inventory attachments first, then paste text,
  then claim-to-attachment mapping; skipping the inventory is allowed
  and unscored, with the verdict stating evidence is unverified.
- Attachment inventory: students list their learning-outcome and
  diverse-performance attachments (name, category, pages, whether a
  note/reflection is attached) — no file upload — and the tool checks
  unmentioned attachments, missing notes, and duplicates across
  categories.
- Evidence mapping applies only where it belongs: the self-statement
  maps to learning-outcome attachments and the diverse-performance
  summary to diverse-performance attachments; the autobiography is a
  standalone document and gets no evidence step.

## [0.7.6] - 2027-01-01

### Changed
- Design-judgment and runtime flowcharts redrawn for the current
  architecture: evidence layer, weighted risk bands with dominant-cause
  actions, usage order, skippable evidence mapping, claim extraction
  exclusions, sufficiency judging, confirm/final summary, privacy export,
  and the test-case validation loop.

## [0.7.5] - 2027-01-01

### Fixed
- Evidence description label and example follow the selected type:
  certificate wording only for certificates, photo captions for work
  and group photos, and so on.
- Export opt-in wording states plainly that unchecked means the original
  learning-portfolio text is left out for privacy.
- Claim extraction splits clauses first, so fact-plus-reflection and
  future-plus-past sentences keep their factual half; negation,
  hypothetical, quoted, other-person, and institutional sentences are
  excluded (team claims kept); claims are centered on the keyword.

## [0.7.4] - 2027-01-01

### Fixed
- Evidence type is chosen by content, not file form: certificate photos
  select certificate; photos split into work photos and group photos,
  each option labeled with what belongs there.

## [0.7.3] - 2027-01-01

### Fixed
- Claim extraction also excludes future-plan sentences (before enrollment
  I will..., goals, after graduation): plans need no evidence either.

## [0.7.2] - 2027-01-01

### Fixed
- Claim extraction only lists factual claims (awards, hours, roles).
  Reflection sentences such as "I deeply realized the meaning of
  teaching and learning together" need no evidence and are excluded.

## [0.7.1] - 2027-01-01

### Fixed
- Evidence mapping now ends with a confirm button and a final summary
  (band, breakdown, evidence coverage, next step) in place, instead of
  live-updating a risk score that is off-screen with no next step.

## [0.7.0] - 2027-01-01

### Added
- Evidence rows now take a user description of what the evidence actually
  says, and sufficiency is judged: vague descriptions, missing year or
  numbers, and upgraded award wording are flagged — a gold medal is not
  a championship, write the certificate's exact wording. Insufficient
  descriptions do not count as supported in coverage or risk.

## [0.6.3] - 2026-12-31

### Fixed
- A literal newline inside a regex broke the whole page script, so every
  button (including load-sample) did nothing. Fixed and syntax-checked.

## [0.6.2] - 2026-12-29

### Fixed
- Usage order stated up front (paste, check, evidence mapping), and the
  evidence step is explicitly skippable: skipped means not inventoried
  and not scored, instead of prefilled claims counting as unsupported.

## [0.6.1] - 2026-12-29

### Fixed
- Evidence mapping moved directly under the verdict in the result, so it
  is visible without scrolling past repeats, templates, and preview.

## [0.6.0] - 2026-12-29

### Added
- Test-case dataset (`tests/cases.jsonl`) and evaluator (`evaluate.py`):
  agreement rate, green/yellow/red confusion matrix, mismatches labeled
  false-positive vs. miss. Public cases are synthetic; real text stays
  de-identified and out of the repo.
- Web export of a check result as JSON for testers to send back —
  metrics by default, original text only on opt-in, no server involved.

## [0.5.1] - 2026-12-29

### Fixed
- Red-band action now follows the dominant cause: template-heavy text is
  "too AI, rewrite from source material with your own judgment", not
  "add evidence" — evidence was not the problem.
- Evidence mapping integrated into the check result instead of a separate
  decoupled section: claim candidates are extracted from the checked
  text, and toggling evidence updates the risk band live.

## [0.5.0] - 2026-12-28

### Added
- Weighted padding-risk bands (green / yellow / red) with itemized
  breakdown: template density weighs most, length ratio next (over twice
  the limit is red alone), repeated words discounted, concrete signals
  least, evidence coverage counted only when inventoried. Summary essays
  weight templates heavier and signals not at all. Risk, not quality —
  no 0-100 score to optimize.

## [0.4.0] - 2026-12-28

### Added
- "How the rules were formulated" in README: the observed cases behind
  each rule, why thresholds sit where they do, and the name-swap test for
  template patterns.
- Evidence-mapping checklist (web): list each claim against its attachment
  evidence (photo / certificate / third-party proof / work / transcript)
  and count coverage. No file upload — the tool inventories the mapping,
  it cannot see the attachments.
- Depth definition in README: no through-line, no choice with a cost, no
  change in judgment; template sentences are the detectable surface.

### Fixed
- "Evidence density" was mislabeled: numbers per 1,000 characters in an
  essay are concrete signals in the text layer, not evidence density,
  which lives in the dossier attachments. Renamed, and the
  diverse-performance summary now skips the signal check — a summary
  synthesizes and points at evidence, it does not contain it.

## [0.3.0] - 2026-12-28

### Added
- Document types for the whole application dossier, each with its own
  defaults: autobiography (recommended 1,000–1,200 characters),
  learning-portfolio self-statement (recommended 800–1,200, no unified
  limit), diverse-performance summary (800-character cap in general
  university admissions), and other review documents.
- "No guideline limit" option: length is then judged against the document
  type's recommended range instead of passing silently — no limit does not
  mean unlimited.

### Changed
- Autobiography recommendation set to 1,000–1,200 characters.
- Template warning now directs the student back to source material to add
  evidence, instead of telling them to delete sentences — deleting template
  phrases only lowers the AI look; adding evidence fixes the writing.
- README diagrams redrawn as orthodox flowcharts: the design-judgment
  process (including false-positive vs. false-negative cost, and
  delete-vs.-add-evidence) and the runtime check flow.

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
