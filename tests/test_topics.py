import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from content_calendar_planner.topics import Topic, TopicLibrary, TopicStatus


class TopicTests(unittest.TestCase):
    def test_create_and_clean_tags(self):
        topic = Topic(id="t1", title="Hello", category=" Tutorial ", tags=(" Python ", "python", "AI", ""))
        self.assertEqual(topic.category, "Tutorial")
        self.assertEqual(topic.tags, ("python", "ai"))
        self.assertEqual(topic.status, TopicStatus.IDEA)

    def test_empty_fields_rejected(self):
        with self.assertRaises(ValueError):
            Topic(id="", title="x", category="c")
        with self.assertRaises(ValueError):
            Topic(id="t", title=" ", category="c")
        with self.assertRaises(ValueError):
            Topic(id="t", title="x", category="")

    def test_scheduled_requires_date(self):
        with self.assertRaises(ValueError):
            Topic(id="t", title="x", category="c", status=TopicStatus.SCHEDULED)

    def test_transitions(self):
        topic = Topic(id="t", title="x", category="c")
        topic.transition(TopicStatus.DRAFT)
        topic.transition("scheduled", scheduled_date=date(2026, 6, 1))
        self.assertEqual(topic.scheduled_date, date(2026, 6, 1))
        topic.transition(TopicStatus.PUBLISHED)
        with self.assertRaises(ValueError):
            topic.transition(TopicStatus.DRAFT)

    def test_illegal_jump_rejected(self):
        topic = Topic(id="t", title="x", category="c")
        with self.assertRaises(ValueError):
            topic.transition(TopicStatus.PUBLISHED)

    def test_reschedule_same_status_updates_date(self):
        topic = Topic(id="t", title="x", category="c", status="scheduled",
                      scheduled_date=date(2026, 6, 1))
        topic.transition(TopicStatus.SCHEDULED, scheduled_date=date(2026, 6, 8))
        self.assertEqual(topic.scheduled_date, date(2026, 6, 8))

    def test_tag_add_remove(self):
        topic = Topic(id="t", title="x", category="c", tags=("a",))
        topic.add_tag(" B ")
        topic.add_tag("b")
        self.assertEqual(topic.tags, ("a", "b"))
        self.assertTrue(topic.remove_tag("A"))
        self.assertFalse(topic.remove_tag("zzz"))
        self.assertEqual(topic.tags, ("b",))


class LibraryTests(unittest.TestCase):
    def setUp(self):
        self.lib = TopicLibrary()
        self.lib.create("t2", "Second", "review", tags=("ai",), platform="blog")
        self.lib.create("t1", "First", "tutorial", tags=("python", "ai"), platform="blog")
        self.lib.create("t3", "Third", "tutorial", status="draft", platform="video")

    def test_duplicate_id_rejected(self):
        with self.assertRaises(ValueError):
            self.lib.create("t1", "Dup", "x")

    def test_remove_and_missing(self):
        removed = self.lib.remove("t3")
        self.assertEqual(removed.id, "t3")
        self.assertNotIn("t3", self.lib)
        with self.assertRaises(KeyError):
            self.lib.remove("t3")
        with self.assertRaises(KeyError):
            self.lib.get("nope")

    def test_all_sorted_by_id(self):
        self.assertEqual([t.id for t in self.lib.all()], ["t1", "t2", "t3"])

    def test_filters(self):
        self.assertEqual([t.id for t in self.lib.by_category("tutorial")], ["t1", "t3"])
        self.assertEqual([t.id for t in self.lib.by_tag("AI")], ["t1", "t2"])
        self.assertEqual([t.id for t in self.lib.by_platform("video")], ["t3"])
        self.assertEqual([t.id for t in self.lib.by_status("draft")], ["t3"])
        self.assertEqual([t.id for t in self.lib.by_status(TopicStatus.IDEA)], ["t1", "t2"])

    def test_counts(self):
        self.assertEqual(self.lib.counts_by_status(),
                         {"idea": 2, "draft": 1, "scheduled": 0, "published": 0})
        self.assertEqual(self.lib.counts_by_category(), {"review": 1, "tutorial": 2})
        self.assertEqual(self.lib.categories(), ["review", "tutorial"])
        self.assertEqual(self.lib.tags(), ["ai", "python"])
        self.assertEqual(len(self.lib), 3)


if __name__ == "__main__":
    unittest.main()
