"""End-to-end demo: build a topic library, plan 4 weeks, find gaps, export.

Run from the repository root:  python3 examples/demo.py
"""

import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from content_calendar_planner import (
    PlatformCadence,
    TopicLibrary,
    analyze,
    gap_report_markdown,
    holidays_needing_prep,
    month_plan_markdown,
    plan,
    slots_to_csv,
    upcoming,
    week_plan_markdown,
)

START = date(2026, 6, 1)  # a Monday


def build_library() -> TopicLibrary:
    lib = TopicLibrary()
    lib.create("py-async", "Async Python in 10 minutes", "tutorial",
               tags=("python", "async"), platform="blog")
    lib.create("py-typing", "Type hints that pay off", "tutorial",
               tags=("python",), platform="blog", status="draft")
    lib.create("tool-review", "Five note apps compared", "review",
               tags=("tools",), platform="blog")
    lib.create("kids-day", "Children's Day gift guide", "marketing",
               tags=("holiday",), platform="blog", status="scheduled",
               scheduled_date=date(2026, 6, 1))
    lib.create("desk-tour", "My desk setup tour", "story",
               tags=("behind-the-scenes",), platform="video")
    lib.create("edit-tips", "Edit a video in an hour", "tutorial",
               tags=("video", "editing"), platform="video", status="draft")
    lib.create("father-gift", "Father's Day gift picks", "marketing",
               tags=("holiday", "gifts"), platform="video")
    lib.create("daily-tip", "One keyboard shortcut a day", "tutorial",
               tags=("shorts",), platform="social")
    lib.create("poll-1", "Poll: tabs or spaces?", "story",
               tags=("engagement",), platform="social")
    return lib


def main() -> None:
    lib = build_library()
    print("=== Topic library ===")
    print(f"Topics: {len(lib)}  categories: {', '.join(lib.categories())}")
    print(f"By status: {lib.counts_by_status()}")

    print()
    print("=== Upcoming holidays (from 2026-06-01, 45 days) ===")
    for holiday in upcoming(START, within_days=45):
        print(f"{holiday.date.isoformat()}  {holiday.name} ({holiday.category}, "
              f"lead {holiday.lead_days}d, in {holiday.days_until(START)}d)")
    prep = holidays_needing_prep(START)
    print(f"Needing prep now: {', '.join(h.name for h in prep) or 'none'}")

    cadences = [
        PlatformCadence.per_week_count("blog", 3),    # Mon/Wed/Fri
        PlatformCadence("video", (5,)),               # Saturday
        PlatformCadence.per_week_count("social", 2),  # Mon/Thu
    ]
    slots = plan(cadences, lib, START, weeks=4)
    filled = [s for s in slots if s.filled]

    print()
    print("=== 4-week plan ===")
    print(f"Slots: {len(slots)} total, {len(filled)} filled, {len(slots) - len(filled)} empty")
    for slot in slots:
        label = f"{slot.topic_id} - {slot.title}" if slot.filled else "(empty)"
        print(f"{slot.date.isoformat()}  {slot.platform:<7} {label}")
    print(f"Library status after planning: {lib.counts_by_status()}")

    report = analyze(slots, START, date(2026, 6, 28),
                     expected_categories=["tutorial", "review", "marketing", "story", "news"])
    print()
    print(gap_report_markdown(report), end="")

    print()
    print("=== Week plan (Markdown) ===")
    print(week_plan_markdown(slots, START), end="")

    print()
    print("=== Month plan June 2026 (Markdown, first 12 lines) ===")
    month_text = month_plan_markdown(slots, 2026, 6)
    for line in month_text.splitlines()[:12]:
        print(line)

    print()
    print("=== CSV export (first 6 lines) ===")
    for line in slots_to_csv(slots).splitlines()[:6]:
        print(line)


if __name__ == "__main__":
    main()
