# AI-For-Vietnam (AIFV)

**Công cụ và hạ tầng mở cho quản trị AI trong giáo dục và nghiên cứu khoa học ở Việt Nam.**
Open tools and infrastructure for AI governance in Vietnamese education and research.

Vietnam's AI Law (134/2025) and the Ministry of Education's 2026 guidance ask schools and universities to set AI-use rules, screen AI tools and check AI systems used in assessment. Many of those rules assume measuring tools that nobody has tested on Vietnamese. AIFV builds small, open, testable tools for that gap.

## Projects

| Project | What it does | Status |
|---|---|---|
| [**ViFalseFlag**](vifalseflag/) | Benchmark and audit kit: how often do "AI %" detectors wrongly flag Vietnamese academic writing at the caps universities are writing into their rules? | **v0.1** pilot, frozen Dec 2026 (results published; no further development planned) |

Ideas under consideration (not started): a scored Vietnamese answer set to test AI grading systems; behaviour-based screening of AI tools used in schools; a shared Vietnamese AI-use declaration format.

## Principles

- **Measure in the rule's own unit.** Report what a policy would actually do to people, not only model accuracy.
- **Pre-register, then test.** Pass/fail criteria are written down before any data is scored.
- **Open and reproducible.** Code is MIT. We publish ids, links and scores, never third-party text.
- **Independent.** AIFV is a research initiative, not an official government tool.

## Licence

MIT, see [LICENSE](LICENSE). Each project may add data terms in its own README.
