"""Topic library: topics, categories, tags and lifecycle status."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from enum import Enum
from typing import Iterable


class TopicStatus(str, Enum):
    IDEA = "idea"
    DRAFT = "draft"
    SCHEDULED = "scheduled"
    PUBLISHED = "published"


# Allowed forward transitions. Published is terminal.
_ALLOWED: dict[TopicStatus, frozenset[TopicStatus]] = {
    TopicStatus.IDEA: frozenset({TopicStatus.DRAFT, TopicStatus.SCHEDULED}),
    TopicStatus.DRAFT: frozenset({TopicStatus.IDEA, TopicStatus.SCHEDULED}),
    TopicStatus.SCHEDULED: frozenset({TopicStatus.DRAFT, TopicStatus.PUBLISHED}),
    TopicStatus.PUBLISHED: frozenset(),
}


def _clean_tags(tags: Iterable[str]) -> tuple[str, ...]:
    seen: list[str] = []
    for raw in tags:
        tag = str(raw).strip().lower()
        if tag and tag not in seen:
            seen.append(tag)
    return tuple(seen)


@dataclass
class Topic:
    id: str
    title: str
    category: str
    tags: tuple[str, ...] = ()
    status: TopicStatus = TopicStatus.IDEA
    platform: str = ""
    scheduled_date: date | None = None
    notes: str = ""

    def __post_init__(self) -> None:
        if not self.id.strip():
            raise ValueError("topic id must not be empty")
        if not self.title.strip():
            raise ValueError("topic title must not be empty")
        if not self.category.strip():
            raise ValueError("topic category must not be empty")
        self.category = self.category.strip()
        self.platform = self.platform.strip()
        self.tags = _clean_tags(self.tags)
        if isinstance(self.status, str):
            self.status = TopicStatus(self.status)
        if self.status is TopicStatus.SCHEDULED and self.scheduled_date is None:
            raise ValueError("scheduled topics require scheduled_date")

    def transition(self, new_status: TopicStatus | str, scheduled_date: date | None = None) -> None:
        target = TopicStatus(new_status) if isinstance(new_status, str) else new_status
        if target is self.status:
            if target is TopicStatus.SCHEDULED and scheduled_date is not None:
                self.scheduled_date = scheduled_date
            return
        if target not in _ALLOWED[self.status]:
            raise ValueError(f"cannot move topic from {self.status.value} to {target.value}")
        if target is TopicStatus.SCHEDULED:
            chosen = scheduled_date or self.scheduled_date
            if chosen is None:
                raise ValueError("scheduled topics require scheduled_date")
            self.scheduled_date = chosen
        self.status = target

    def add_tag(self, tag: str) -> None:
        cleaned = _clean_tags([tag])
        if cleaned and cleaned[0] not in self.tags:
            self.tags = self.tags + cleaned

    def remove_tag(self, tag: str) -> bool:
        cleaned = tag.strip().lower()
        if cleaned not in self.tags:
            return False
        self.tags = tuple(t for t in self.tags if t != cleaned)
        return True


@dataclass
class TopicLibrary:
    _topics: dict[str, Topic] = field(default_factory=dict)

    def add(self, topic: Topic) -> Topic:
        if topic.id in self._topics:
            raise ValueError(f"duplicate topic id: {topic.id}")
        self._topics[topic.id] = topic
        return topic

    def create(self, topic_id: str, title: str, category: str, tags: Iterable[str] = (),
               status: TopicStatus | str = TopicStatus.IDEA, platform: str = "",
               scheduled_date: date | None = None, notes: str = "") -> Topic:
        return self.add(Topic(id=topic_id, title=title, category=category, tags=tuple(tags),
                              status=status, platform=platform,
                              scheduled_date=scheduled_date, notes=notes))

    def remove(self, topic_id: str) -> Topic:
        try:
            return self._topics.pop(topic_id)
        except KeyError:
            raise KeyError(f"unknown topic id: {topic_id}") from None

    def get(self, topic_id: str) -> Topic:
        try:
            return self._topics[topic_id]
        except KeyError:
            raise KeyError(f"unknown topic id: {topic_id}") from None

    def __contains__(self, topic_id: str) -> bool:
        return topic_id in self._topics

    def __len__(self) -> int:
        return len(self._topics)

    def all(self) -> list[Topic]:
        return [self._topics[key] for key in sorted(self._topics)]

    def by_status(self, status: TopicStatus | str) -> list[Topic]:
        wanted = TopicStatus(status) if isinstance(status, str) else status
        return [t for t in self.all() if t.status is wanted]

    def by_category(self, category: str) -> list[Topic]:
        return [t for t in self.all() if t.category == category]

    def by_tag(self, tag: str) -> list[Topic]:
        cleaned = tag.strip().lower()
        return [t for t in self.all() if cleaned in t.tags]

    def by_platform(self, platform: str) -> list[Topic]:
        return [t for t in self.all() if t.platform == platform]

    def categories(self) -> list[str]:
        return sorted({t.category for t in self._topics.values()})

    def tags(self) -> list[str]:
        found: set[str] = set()
        for topic in self._topics.values():
            found.update(topic.tags)
        return sorted(found)

    def counts_by_status(self) -> dict[str, int]:
        counts = {status.value: 0 for status in TopicStatus}
        for topic in self._topics.values():
            counts[topic.status.value] += 1
        return counts

    def counts_by_category(self) -> dict[str, int]:
        counts: dict[str, int] = {}
        for topic in self._topics.values():
            counts[topic.category] = counts.get(topic.category, 0) + 1
        return dict(sorted(counts.items()))
