"""content-calendar-planner: plan a creator content calendar end to end.

Topic library -> cadence slots -> holiday awareness -> gap analysis ->
Markdown/CSV weekly and monthly plans. Zero dependencies.
"""

from .export import gap_report_markdown, month_plan_markdown, slots_to_csv, week_plan_markdown
from .gaps import GapReport, analyze, category_shares
from .holidays import (
    Holiday,
    holidays_between,
    holidays_for_year,
    holidays_needing_prep,
    next_holiday,
    nth_weekday_of_month,
    prep_window,
    upcoming,
)
from .planner import (
    PlatformCadence,
    Slot,
    assign_topics,
    generate_slots,
    plan,
    slots_for_month,
    slots_for_week,
)
from .topics import Topic, TopicLibrary, TopicStatus

__version__ = "0.1.0"

__all__ = [
    "GapReport",
    "Holiday",
    "PlatformCadence",
    "Slot",
    "Topic",
    "TopicLibrary",
    "TopicStatus",
    "analyze",
    "assign_topics",
    "category_shares",
    "gap_report_markdown",
    "generate_slots",
    "holidays_between",
    "holidays_for_year",
    "holidays_needing_prep",
    "month_plan_markdown",
    "next_holiday",
    "nth_weekday_of_month",
    "plan",
    "prep_window",
    "slots_for_month",
    "slots_for_week",
    "slots_to_csv",
    "upcoming",
    "week_plan_markdown",
]
