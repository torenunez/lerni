"""v4.19.2: what's new pops once in Games, and its spot wears ✨ NEW for a few days."""

from datetime import date, timedelta

from lerni.student import news
from lerni.student.points import PointsStore

TODAY = date(2026, 12, 1)


def test_the_newest_news_pops_until_dismissed_and_its_spot_is_marked_for_a_few_days(tmp_path):
    points = PointsStore(tmp_path)
    item = news.unseen(points.get("sam").news.get("seen", ""))
    assert item is not None and item is news.NEWS[-1]  # a new player sees the newest
    points.news_shown("sam", item.version, TODAY)
    points.news_shown("sam", item.version, TODAY + timedelta(days=2))  # its first day stays
    state = points.get("sam").news
    assert news.marked(item.place, state, TODAY + timedelta(days=news.MARK_DAYS - 1))
    assert not news.marked(item.place, state, TODAY + timedelta(days=news.MARK_DAYS))
    points.news_seen("sam", item.version)  # Got it
    assert news.unseen(points.get("sam").news["seen"]) is None  # never again
    assert news.unseen("4.9") is item  # versions compare as numbers: 4.19 is after 4.9
