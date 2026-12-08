# Changelog

## 0.1.0 - 2026-12-09

Initial release.

- Topic library with categories, tags and an idea/draft/scheduled/published
  lifecycle with guarded transitions.
- Publishing cadence planning: per-platform weekday rhythms or "N posts per
  week" spreads turned into dated slots, with topic assignment honoring
  platform and pinned dates.
- Built-in holiday and marketing calendar: 15 fixed dates plus 5 rule-based
  dates (Mother's Day, Father's Day, US Thanksgiving, Black Friday, Cyber
  Monday), upcoming-holiday queries and content-prep windows.
- Content gap analysis: empty cadence dates, silent dates, longest silent
  streak, per-category/platform coverage, missing and imbalanced categories.
- Weekly and monthly plan export to Markdown and CSV, plus a Markdown gap
  report.
- Test suite including randomized cross-checks of slot generation, nth-weekday
  math and gap analysis against brute-force references.
