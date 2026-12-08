"""Export weekly / monthly plans as Markdown or CSV text."""

from __future__ import annotations

import csv
import io
from datetime import date, timedelta

from .gaps import GapReport
from .holidays import holidays_between
from .planner import Slot, slots_for_month, slots_for_week

_WEEKDAY_NAMES = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")


def _sorted(slots: list[Slot]) -> list[Slot]:
    return sorted(slots, key=lambda s: (s.date, s.platform, s.topic_id or ""))


def slots_to_csv(slots: list[Slot]) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["date", "weekday", "platform", "topic_id", "title", "category", "status"])
    for slot in _sorted(slots):
        writer.writerow([
            slot.date.isoformat(),
            _WEEKDAY_NAMES[slot.date.weekday()],
            slot.platform,
            slot.topic_id or "",
            slot.title,
            slot.category,
            "scheduled" if slot.filled else "empty",
        ])
    return buffer.getvalue()


def _markdown_table(slots: list[Slot]) -> list[str]:
    lines = ["| Date | Day | Platform | Title | Category |",
             "| --- | --- | --- | --- | --- |"]
    for slot in _sorted(slots):
        title = slot.title.replace("|", "\\|") if slot.filled else "(empty)"
        category = slot.category if slot.filled else "-"
        lines.append(f"| {slot.date.isoformat()} | {_WEEKDAY_NAMES[slot.date.weekday()]} "
                     f"| {slot.platform} | {title} | {category} |")
    return lines


def week_plan_markdown(slots: list[Slot], any_day: date, include_holidays: bool = True) -> str:
    monday = any_day - timedelta(days=any_day.weekday())
    sunday = monday + timedelta(days=6)
    week_slots = slots_for_week(slots, any_day)
    lines = [f"# Week plan {monday.isoformat()} to {sunday.isoformat()}", ""]
    lines.extend(_markdown_table(week_slots))
    filled = sum(1 for s in week_slots if s.filled)
    lines.extend(["", f"Slots: {len(week_slots)} total, {filled} filled, "
                      f"{len(week_slots) - filled} empty."])
    if include_holidays:
        found = holidays_between(monday, sunday)
        if found:
            lines.extend(["", "## Holidays this week", ""])
            for holiday in found:
                lines.append(f"- {holiday.date.isoformat()} {holiday.name} ({holiday.category})")
    return "\n".join(lines) + "\n"


def month_plan_markdown(slots: list[Slot], year: int, month: int,
                        include_holidays: bool = True) -> str:
    month_slots = slots_for_month(slots, year, month)
    lines = [f"# Month plan {year:04d}-{month:02d}", ""]
    lines.extend(_markdown_table(month_slots))
    filled = sum(1 for s in month_slots if s.filled)
    lines.extend(["", f"Slots: {len(month_slots)} total, {filled} filled, "
                      f"{len(month_slots) - filled} empty."])
    by_platform: dict[str, int] = {}
    for slot in month_slots:
        if slot.filled:
            by_platform[slot.platform] = by_platform.get(slot.platform, 0) + 1
    if by_platform:
        lines.extend(["", "## Filled by platform", ""])
        for platform in sorted(by_platform):
            lines.append(f"- {platform}: {by_platform[platform]}")
    if include_holidays:
        first = date(year, month, 1)
        nxt = date(year + 1, 1, 1) if month == 12 else date(year, month + 1, 1)
        found = holidays_between(first, nxt - timedelta(days=1))
        if found:
            lines.extend(["", "## Holidays this month", ""])
            for holiday in found:
                lines.append(f"- {holiday.date.isoformat()} {holiday.name} ({holiday.category})")
    return "\n".join(lines) + "\n"


def gap_report_markdown(report: GapReport) -> str:
    lines = [f"# Gap report {report.start.isoformat()} to {report.end.isoformat()}", ""]
    lines.append(f"- Days: {report.total_days}")
    lines.append(f"- Slots: {report.total_slots} total, {report.filled_slots} filled, "
                 f"{report.empty_slots} empty (fill rate {report.fill_rate:.0%})")
    lines.append(f"- Longest silent streak: {report.longest_silent_streak} day(s)")
    lines.append(f"- Empty cadence dates: {len(report.empty_dates)}")
    lines.append(f"- Dates with no slot: {len(report.silent_dates)}")
    if report.by_category:
        lines.extend(["", "## By category", ""])
        for category, count in report.by_category.items():
            lines.append(f"- {category}: {count}")
    if report.by_platform:
        lines.extend(["", "## By platform", ""])
        for platform, count in report.by_platform.items():
            lines.append(f"- {platform}: {count}")
    if report.missing_categories:
        lines.extend(["", "## Missing categories", ""])
        lines.extend(f"- {c}" for c in report.missing_categories)
    if report.imbalanced_categories:
        lines.extend(["", "## Imbalanced categories (below half the fair share)", ""])
        lines.extend(f"- {c}" for c in report.imbalanced_categories)
    return "\n".join(lines) + "\n"
