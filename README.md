# content-calendar-planner

Plan a creator content calendar end to end: keep a topic library, turn a
per-platform publishing rhythm into dated slots, stay ahead of holidays and
marketing moments, find the gaps in your plan, and export weekly or monthly
plans as Markdown or CSV. Zero dependencies, Python 3.11+.

## Who this is for

- Solo creators and small teams publishing on several platforms (blog, video,
  social) who plan weeks ahead and keep running out of ready topics.
- Content operators who must hit seasonal moments (618, 11.11, Mother's Day,
  Black Friday) with content prepared weeks in advance.
- Anyone who wants the plan as data: slots, gaps and exports are plain
  Python objects and text, ready to feed a spreadsheet, a static site, or a
  content-production pipeline.

## Features

- **Topic library** (`topics.py`): topics with category, tags, platform and a
  guarded `idea -> draft -> scheduled -> published` lifecycle; add, remove,
  filter by status/category/tag/platform, and count coverage.
- **Cadence planning** (`planner.py`): declare a rhythm per platform, either
  explicit weekdays (`PlatformCadence("video", (5,))` for Saturdays) or a
  weekly count (`PlatformCadence.per_week_count("blog", 3)` for Mon/Wed/Fri),
  generate dated slots for any range, and auto-assign topics honoring each
  topic's platform and pinned scheduled date. Assigned topics are marked
  scheduled in the library.
- **Holiday calendar** (`holidays.py`): 20 built-in holidays and marketing
  moments - 15 fixed dates plus 5 rule-based ones (Mother's Day, Father's
  Day, US Thanksgiving, Black Friday, Cyber Monday). Query upcoming holidays,
  the next holiday, and which holidays are inside their content-prep window
  right now (each entry carries a suggested lead time in days).
- **Gap analysis** (`gaps.py`): for a planning period, report total/filled/
  empty slots and fill rate, cadence dates left empty, calendar dates with
  no slot at all, the longest silent streak, per-category and per-platform
  coverage, expected categories with zero content, and categories whose
  share falls below half of an even split.
- **Export** (`export.py`): weekly and monthly plans as Markdown (with the
  week's or month's holidays appended), slots as CSV, and the gap report as
  Markdown.

## Installation

No third-party packages are required. Clone the repository and either install
it or put `src` on your path:

```bash
pip install .
# or, without installing:
PYTHONPATH=src python3 examples/demo.py
```

Requires Python 3.11 or newer.

## Quick start

```python
from datetime import date
from content_calendar_planner import PlatformCadence, TopicLibrary, analyze, plan, upcoming

lib = TopicLibrary()
lib.create("py-async", "Async Python in 10 minutes", "tutorial", tags=("python",), platform="blog")
lib.create("desk-tour", "My desk setup tour", "story", platform="video")

cadences = [PlatformCadence.per_week_count("blog", 3), PlatformCadence("video", (5,))]
slots = plan(cadences, lib, date(2026, 6, 1), weeks=4)

print(upcoming(date(2026, 6, 1), within_days=45))
report = analyze(slots, date(2026, 6, 1), date(2026, 6, 28),
                 expected_categories=["tutorial", "story", "news"])
print(report.fill_rate, report.missing_categories)
```

## Example: full demo output

`python3 examples/demo.py` builds a 9-topic library across blog, video and
social, plans 4 weeks from 2026-06-01, analyzes the gaps, and exports plans.
Its complete output:

```text
=== Topic library ===
Topics: 9  categories: marketing, review, story, tutorial
By status: {'idea': 6, 'draft': 2, 'scheduled': 1, 'published': 0}

=== Upcoming holidays (from 2026-06-01, 45 days) ===
2026-06-01  Children's Day (marketing, lead 10d, in 0d)
2026-06-18  618 Shopping Festival (marketing, lead 21d, in 17d)
2026-06-21  Father's Day (marketing, lead 14d, in 20d)
Needing prep now: Children's Day, 618 Shopping Festival

=== 4-week plan ===
Slots: 24 total, 9 filled, 15 empty
2026-06-01  blog    kids-day - Children's Day gift guide
2026-06-01  social  daily-tip - One keyboard shortcut a day
2026-06-03  blog    py-async - Async Python in 10 minutes
2026-06-04  social  poll-1 - Poll: tabs or spaces?
2026-06-05  blog    py-typing - Type hints that pay off
2026-06-06  video   desk-tour - My desk setup tour
2026-06-08  blog    tool-review - Five note apps compared
2026-06-08  social  (empty)
2026-06-10  blog    (empty)
2026-06-11  social  (empty)
2026-06-12  blog    (empty)
2026-06-13  video   edit-tips - Edit a video in an hour
2026-06-15  blog    (empty)
2026-06-15  social  (empty)
2026-06-17  blog    (empty)
2026-06-18  social  (empty)
2026-06-19  blog    (empty)
2026-06-20  video   father-gift - Father's Day gift picks
2026-06-22  blog    (empty)
2026-06-22  social  (empty)
2026-06-24  blog    (empty)
2026-06-25  social  (empty)
2026-06-26  blog    (empty)
2026-06-27  video   (empty)
Library status after planning: {'idea': 0, 'draft': 0, 'scheduled': 9, 'published': 0}

# Gap report 2026-06-01 to 2026-06-28

- Days: 28
- Slots: 24 total, 9 filled, 15 empty (fill rate 38%)
- Longest silent streak: 8 day(s)
- Empty cadence dates: 12
- Dates with no slot: 8

## By category

- marketing: 2
- review: 1
- story: 2
- tutorial: 4

## By platform

- blog: 4
- social: 2
- video: 3

## Missing categories

- news

=== Week plan (Markdown) ===
# Week plan 2026-06-01 to 2026-06-07

| Date | Day | Platform | Title | Category |
| --- | --- | --- | --- | --- |
| 2026-06-01 | Mon | blog | Children's Day gift guide | marketing |
| 2026-06-01 | Mon | social | One keyboard shortcut a day | tutorial |
| 2026-06-03 | Wed | blog | Async Python in 10 minutes | tutorial |
| 2026-06-04 | Thu | social | Poll: tabs or spaces? | story |
| 2026-06-05 | Fri | blog | Type hints that pay off | tutorial |
| 2026-06-06 | Sat | video | My desk setup tour | story |

Slots: 6 total, 6 filled, 0 empty.

## Holidays this week

- 2026-06-01 Children's Day (marketing)

=== Month plan June 2026 (Markdown, first 12 lines) ===
# Month plan 2026-06

| Date | Day | Platform | Title | Category |
| --- | --- | --- | --- | --- |
| 2026-06-01 | Mon | blog | Children's Day gift guide | marketing |
| 2026-06-01 | Mon | social | One keyboard shortcut a day | tutorial |
| 2026-06-03 | Wed | blog | Async Python in 10 minutes | tutorial |
| 2026-06-04 | Thu | social | Poll: tabs or spaces? | story |
| 2026-06-05 | Fri | blog | Type hints that pay off | tutorial |
| 2026-06-06 | Sat | video | My desk setup tour | story |
| 2026-06-08 | Mon | blog | Five note apps compared | review |
| 2026-06-08 | Mon | social | (empty) | - |

=== CSV export (first 6 lines) ===
date,weekday,platform,topic_id,title,category,status
2026-06-01,Mon,blog,kids-day,Children's Day gift guide,marketing,scheduled
2026-06-01,Mon,social,daily-tip,One keyboard shortcut a day,tutorial,scheduled
2026-06-03,Wed,blog,py-async,Async Python in 10 minutes,tutorial,scheduled
2026-06-04,Thu,social,poll-1,Poll: tabs or spaces?,story,scheduled
2026-06-05,Fri,blog,py-typing,Type hints that pay off,tutorial,scheduled
```

Note how the gap report surfaces the real planning problem: the 9 topics only
fill 38% of the 24 slots, the `news` category never appears, and the last
stretch runs 8 days with nothing filled - exactly the signal to commission
more topics before the month starts.

## Running the tests

```bash
python3 -m unittest discover -s tests -v
```

The suite covers topics, holidays, planning, gap analysis and export, plus
randomized cross-checks: nth-weekday math, slot generation and gap analysis
are each recomputed by an independent brute-force reference over hundreds of
seeded random inputs, and topic assignment is checked against its invariants
(each topic used once, platform and pinned-date constraints respected, no
unfilled slot that an unused topic could still take).

## Limitations

- Lunar-calendar festivals (Spring Festival, Mid-Autumn Festival, Qixi) are
  not included: their Gregorian dates move every year and would need a lunar
  conversion table this zero-dependency package does not bundle. Add them as
  dated topics, or extend `holidays.py` with your own table.
- Assignment is greedy and deterministic (earliest slot first, topics in id
  order), not an optimizer: it does not balance categories across weeks or
  respect per-topic deadlines beyond a pinned scheduled date.
- One slot holds one topic; there is no notion of multiple posts per day per
  platform, time-of-day scheduling, or time zones.
- The holiday lead times are editorial heuristics, not platform rules.
- State lives in memory: persistence (JSON files, a database) is left to the
  caller so the package stays dependency-free and easy to embed.

## Using it in a content-production service

This package is the planning layer of a content operation; the production
layer (writing, filming, editing, publishing) plugs in around it:

- **Topic intake**: collect client or audience topic ideas into a
  `TopicLibrary`, tagged by category and platform. `counts_by_status()` is a
  ready-made pipeline dashboard: how many ideas are waiting, how many drafts
  are stuck.
- **Capacity selling**: `generate_slots()` turns "3 posts a week on the blog,
  1 video on Saturdays" into a concrete dated inventory for a month. Empty
  slots after `plan()` are unsold or unstaffed capacity - a direct input to
  quoting and staffing a monthly content package.
- **Seasonal campaigns**: `upcoming()` and `holidays_needing_prep()` drive a
  campaign calendar: when 11.11 or Mother's Day enters its prep window, the
  service can brief writers and reserve production slots before competitors
  do.
- **Quality control**: a monthly `analyze()` run is an auditable coverage
  report for clients - fill rate, silent streaks, missing categories - and
  `gap_report_markdown()` drops straight into a client update.
- **Handoff**: `week_plan_markdown()` and `slots_to_csv()` export the plan to
  the formats editors and clients already read (docs, spreadsheets), and the
  scheduled topics in the library are the work queue for writers.
- **Automation**: because everything is plain data, a cron job can regenerate
  next month's plan, diff it against this month's, and alert when the fill
  rate drops below a threshold - no manual spreadsheet upkeep.

## Roadmap

- JSON save/load for the topic library and plans.
- Category-balancing assignment mode (round-robin across categories).
- Custom holiday sets per market, including a lunar-festival table.
- Recurring topic series (e.g. "weekly roundup" auto-refills its slots).
- iCalendar (.ics) export alongside Markdown and CSV.

## License

MIT. See [LICENSE](LICENSE).
