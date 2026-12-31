"""Tests for the pure helpers in models.py. They need no Home Assistant.

Run: python tests/test_models.py
"""

from __future__ import annotations

import importlib.util
import sys
import unittest
from datetime import UTC, datetime, timedelta
from pathlib import Path

_PATH = Path(__file__).resolve().parents[1] / "custom_components" / "anime_tracker" / "models.py"
_SPEC = importlib.util.spec_from_file_location("mal_models", _PATH)
assert _SPEC is not None and _SPEC.loader is not None
m = importlib.util.module_from_spec(_SPEC)
sys.modules["mal_models"] = m
_SPEC.loader.exec_module(m)

NOW = datetime(2026, 12, 15, 10, 0, tzinfo=UTC)  # a Tuesday, 19:00 in Japan
TODAY = "2026-12-15"


def entry(**kwargs):
    """An AnimeEntry with id 1 and title Test unless given."""
    values = {"id": 1, "title": "Test"}
    values.update(kwargs)
    return m.AnimeEntry(**values)


class ParseTests(unittest.TestCase):
    def test_list_item(self):
        raw = {
            "node": {
                "id": 52991,
                "title": "Sousou no Frieren",
                "main_picture": {
                    "medium": "https://cdn.myanimelist.net/images/anime/1015/138006.jpg",
                    "large": "https://cdn.myanimelist.net/images/anime/1015/138006l.jpg",
                },
                "alternative_titles": {"synonyms": [], "en": "Frieren: Beyond Journey's End", "ja": "x"},
                "media_type": "tv",
                "status": "finished_airing",
                "num_episodes": 28,
                "average_episode_duration": 1475,
                "broadcast": {"day_of_the_week": "friday", "start_time": "23:00"},
                "mean": 9.3,
                "start_season": {"year": 2023, "season": "fall"},
            },
            "list_status": {
                "status": "watching",
                "score": 9,
                "num_episodes_watched": 8,
                "is_rewatching": False,
                "updated_at": "2026-12-10T20:15:00+00:00",
                "start_date": "2026-12-01",
            },
        }
        item = m.parse_list_item(raw)
        self.assertEqual(item.id, 52991)
        self.assertEqual(item.display_title(True), "Frieren: Beyond Journey's End")
        self.assertEqual(item.display_title(False), "Sousou no Frieren")
        self.assertEqual(item.episode_minutes, 25)
        self.assertEqual(item.list_status, "watching")
        self.assertEqual(item.episodes_watched, 8)
        self.assertEqual(item.score, 9)
        self.assertEqual(item.season, "fall 2023")
        self.assertEqual(item.updated_at, datetime(2026, 12, 10, 20, 15, tzinfo=UTC))
        self.assertEqual(item.start_date, "2026-12-01")
        self.assertIsNone(item.finish_date)
        self.assertTrue(item.on_list)
        self.assertEqual(item.picture, raw["node"]["main_picture"]["medium"])
        self.assertEqual(item.total_episodes, 28)

    def test_details_without_list_status(self):
        item = m.parse_list_item({"node": {"id": 5, "title": "X", "num_episodes": 0}})
        self.assertFalse(item.on_list)
        self.assertEqual(item.list_status, "plan_to_watch")
        self.assertIsNone(item.total_episodes)

    def test_details_with_my_list_status(self):
        item = m.parse_list_item(
            {"node": {"id": 5, "title": "X", "my_list_status": {"status": "on_hold", "num_episodes_watched": 3}}}
        )
        self.assertEqual(item.list_status, "on_hold")
        self.assertEqual(item.episodes_watched, 3)

    def test_bad_items(self):
        for raw in ({}, {"node": None}, {"node": {"id": "5"}}, {"node": {"id": True}}, {"node": {"id": 0}}):
            self.assertIsNone(m.parse_list_item(raw))

    def test_user(self):
        user = m.parse_user(
            {
                "id": 7,
                "name": "someone",
                "anime_statistics": {"num_days_watched": 12.4, "num_episodes": 300, "mean_score": 7.8, "bad": "x"},
            }
        )
        self.assertEqual(user.id, 7)
        self.assertEqual(user.statistics["num_episodes"], 300.0)
        self.assertNotIn("bad", user.statistics)
        self.assertEqual(user.profile_url, "https://myanimelist.net/profile/someone")

    def test_apply_list_status(self):
        item = entry(on_list=False)
        m.apply_list_status(
            item,
            {
                "status": "watching",
                "num_episodes_watched": 4,
                "score": 0,
                "is_rewatching": False,
                "updated_at": "2026-12-15T10:00:00+00:00",
            },
        )
        self.assertTrue(item.on_list)
        self.assertEqual(item.list_status, "watching")
        self.assertEqual(item.episodes_watched, 4)
        self.assertEqual(item.updated_at, NOW)


class BroadcastTests(unittest.TestCase):
    def test_weekly_slot(self):
        times = m.broadcast_times("saturday", "23:00", NOW, NOW + timedelta(days=14))
        self.assertEqual(
            times,
            [datetime(2026, 12, 19, 14, 0, tzinfo=UTC), datetime(2026, 12, 26, 14, 0, tzinfo=UTC)],
        )

    def test_slot_earlier_today_moves_a_week(self):
        times = m.broadcast_times("tuesday", "18:00", NOW, NOW + timedelta(days=8))
        self.assertEqual(times, [datetime(2026, 12, 22, 9, 0, tzinfo=UTC)])

    def test_late_night_slot(self):
        # 25:30 on Monday is Tuesday 01:30 in Japan, which is Monday 16:30 UTC.
        times = m.broadcast_times("monday", "25:30", NOW, NOW + timedelta(days=7))
        self.assertEqual(times, [datetime(2026, 12, 21, 16, 30, tzinfo=UTC)])

    def test_slot_later_tonight(self):
        start = datetime(2026, 12, 14, 15, 30, tzinfo=UTC)  # Tuesday 00:30 in Japan
        times = m.broadcast_times("monday", "25:30", start, start + timedelta(hours=2))
        self.assertEqual(times, [datetime(2026, 12, 14, 16, 30, tzinfo=UTC)])

    def test_invalid(self):
        end = NOW + timedelta(days=7)
        self.assertEqual(m.broadcast_times(None, "23:00", NOW, end), [])
        self.assertEqual(m.broadcast_times("friday", "late", NOW, end), [])
        self.assertEqual(m.broadcast_times("friday", "23:75", NOW, end), [])
        self.assertEqual(m.broadcast_times("someday", "23:00", NOW, end), [])


class ScheduleTests(unittest.TestCase):
    @staticmethod
    def media():
        start = int(NOW.timestamp())
        return {
            "idMal": 1,
            "episodes": 12,
            "status": "RELEASING",
            "nextAiringEpisode": {"airingAt": start + 2 * 86400, "episode": 10},
            "airingSchedule": {
                "nodes": [
                    {"airingAt": start + 2 * 86400, "episode": 10},
                    {"airingAt": start + 9 * 86400, "episode": 11},
                ]
            },
            "externalLinks": [
                {"site": "Crunchyroll", "url": "https://www.crunchyroll.com/series/abc", "type": "STREAMING"},
                {"site": "Crunchyroll", "url": "https://www.crunchyroll.com/de/series/abc", "type": "STREAMING"},
                {"site": "Netflix", "url": "https://www.netflix.com/title/1", "type": "STREAMING", "isDisabled": True},
                {"site": "Twitter", "url": "https://twitter.com/x", "type": "SOCIAL"},
                {"site": "Bad", "url": "javascript:alert(1)", "type": "STREAMING"},
            ],
        }

    def test_parse(self):
        mal_id, schedule = m.parse_anilist_media(self.media())
        self.assertEqual(mal_id, 1)
        self.assertEqual([airing.episode for airing in schedule.airings], [10, 11])
        self.assertEqual(schedule.aired_episodes, 9)
        self.assertEqual(schedule.total_episodes, 12)
        self.assertEqual(schedule.streaming, (("Crunchyroll", "https://www.crunchyroll.com/series/abc"),))
        self.assertIsNone(m.parse_anilist_media({"idMal": None}))

    def test_apply_with_anilist(self):
        _, schedule = m.parse_anilist_media(self.media())
        item = entry(list_status="watching", episodes_watched=7, airing_status="currently_airing")
        m.apply_schedules([item], {1: schedule}, NOW)
        self.assertEqual(item.aired_episodes, 9)
        self.assertEqual(item.behind, 2)
        self.assertEqual(item.total_episodes, 12)
        self.assertEqual(item.next_airing.episode, 10)
        self.assertEqual(item.schedule_source, "anilist")

    def test_episode_on_air_now_and_later(self):
        _, schedule = m.parse_anilist_media(self.media())
        item = entry(list_status="watching", episodes_watched=9)
        m.apply_schedules([item], {1: schedule}, NOW + timedelta(days=2, minutes=10))
        self.assertEqual(item.next_airing.episode, 10)  # still on air
        self.assertEqual(item.aired_episodes, 10)
        self.assertEqual(item.behind, 1)
        m.apply_schedules([item], {1: schedule}, NOW + timedelta(days=30))
        self.assertEqual(item.schedule, ())
        self.assertEqual(item.aired_episodes, 11)

    def test_broadcast_fallback(self):
        item = entry(
            list_status="watching",
            airing_status="currently_airing",
            broadcast_day="saturday",
            broadcast_time="23:00",
            episodes_watched=3,
        )
        m.apply_schedules([item], {}, NOW)
        self.assertEqual(item.schedule_source, "broadcast")
        self.assertEqual(item.next_airing.airing_at, datetime(2026, 12, 19, 14, 0, tzinfo=UTC))
        self.assertIsNone(item.next_airing.episode)
        self.assertIsNone(item.behind)
        self.assertEqual(len(item.schedule), 6)

    def test_finished_and_not_yet_aired(self):
        done = entry(id=2, airing_status="finished_airing", num_episodes=24, episodes_watched=10, list_status="watching")
        soon = entry(id=3, airing_status="not_yet_aired", list_status="plan_to_watch")
        m.apply_schedules([done, soon], {}, NOW)
        self.assertEqual(done.behind, 14)
        self.assertEqual(soon.aired_episodes, 0)
        self.assertEqual(soon.schedule, ())

    def test_upcoming_premiere_only_for_plan_to_watch(self):
        first = NOW + timedelta(days=1)
        week = timedelta(days=7)
        watching = entry(id=1, title="B", list_status="watching", schedule=(m.Airing(first, 5), m.Airing(first + week, 6)))
        planned = entry(id=2, title="A", list_status="plan_to_watch", schedule=(m.Airing(first, 1), m.Airing(first + week, 2)))
        dropped = entry(id=3, title="C", list_status="dropped", schedule=(m.Airing(first, 3),))
        found = m.upcoming_airings([watching, planned, dropped], NOW, NOW + timedelta(days=14))
        self.assertEqual([(item.id, airing.episode) for item, airing in found], [(2, 1), (1, 5), (1, 6)])

    def test_wants_anilist(self):
        self.assertTrue(m.wants_anilist(entry(list_status="watching", airing_status="finished_airing")))
        self.assertTrue(m.wants_anilist(entry(list_status="plan_to_watch", airing_status="not_yet_aired")))
        self.assertFalse(m.wants_anilist(entry(list_status="plan_to_watch", airing_status="finished_airing")))
        self.assertFalse(m.wants_anilist(entry(list_status="completed")))
        self.assertTrue(m.wants_anilist(entry(list_status="completed", is_rewatching=True)))


class ProgressTests(unittest.TestCase):
    def test_first_episode_starts_watching(self):
        item = entry(list_status="plan_to_watch", num_episodes=12)
        self.assertEqual(
            m.progress_update(item, 1, TODAY),
            {"num_watched_episodes": 1, "status": "watching", "start_date": TODAY},
        )

    def test_middle_episode(self):
        item = entry(list_status="watching", num_episodes=12, episodes_watched=5, start_date="2026-12-01")
        self.assertEqual(m.progress_update(item, 1, TODAY), {"num_watched_episodes": 6})

    def test_last_episode_completes(self):
        item = entry(list_status="watching", num_episodes=12, episodes_watched=11, start_date="2026-12-01")
        self.assertEqual(
            m.progress_update(item, 1, TODAY),
            {"num_watched_episodes": 12, "status": "completed", "finish_date": TODAY},
        )

    def test_rewatch_completes(self):
        item = entry(
            list_status="completed",
            is_rewatching=True,
            times_rewatched=1,
            num_episodes=12,
            episodes_watched=11,
            start_date="2025-01-01",
            finish_date="2025-02-01",
        )
        self.assertEqual(
            m.progress_update(item, 1, TODAY),
            {"num_watched_episodes": 12, "is_rewatching": False, "num_times_rewatched": 2, "status": "completed"},
        )

    def test_rewatch_middle_keeps_status(self):
        item = entry(list_status="completed", is_rewatching=True, num_episodes=12, episodes_watched=3, start_date="2025-01-01")
        self.assertEqual(m.progress_update(item, 1, TODAY), {"num_watched_episodes": 4})

    def test_unknown_total(self):
        item = entry(list_status="watching", episodes_watched=1130, start_date="2020-01-01")
        self.assertEqual(m.progress_update(item, 2, TODAY), {"num_watched_episodes": 1132})

    def test_anilist_total_does_not_complete(self):
        item = entry(list_status="watching", anilist_episodes=12, episodes_watched=11, start_date="2026-12-01")
        self.assertEqual(m.progress_update(item, 1, TODAY), {"num_watched_episodes": 12})

    def test_take_back_from_completed(self):
        item = entry(
            list_status="completed",
            num_episodes=12,
            episodes_watched=12,
            start_date="2026-12-01",
            finish_date="2026-12-14",
        )
        self.assertEqual(m.progress_update(item, -1, TODAY), {"num_watched_episodes": 11, "status": "watching"})

    def test_on_hold_resumes(self):
        item = entry(list_status="on_hold", num_episodes=12, episodes_watched=4, start_date="2026-01-01")
        self.assertEqual(m.progress_update(item, 1, TODAY), {"num_watched_episodes": 5, "status": "watching"})

    def test_never_below_zero(self):
        item = entry(list_status="watching", start_date="2026-01-01")
        self.assertEqual(m.progress_update(item, -3, TODAY), {"num_watched_episodes": 0})


class StatsTests(unittest.TestCase):
    def test_from_profile(self):
        user = m.UserInfo(id=1, name="x", statistics={"num_days_watched": 12.4, "num_episodes": 300.0, "mean_score": 7.81})
        self.assertEqual(m.days_watched(user, []), 12.4)
        self.assertEqual(m.episodes_watched(user, []), 300)
        self.assertEqual(m.mean_score(user, []), 7.81)

    def test_fallback_from_list(self):
        user = m.UserInfo(id=1, name="x")
        items = [
            entry(id=1, episodes_watched=12, num_episodes=12, times_rewatched=1, episode_minutes=24, score=8),
            entry(id=2, episodes_watched=6, episode_minutes=24),
        ]
        self.assertEqual(m.episodes_watched(user, items), 30)
        self.assertEqual(m.days_watched(user, items), 0.5)
        self.assertEqual(m.mean_score(user, items), 8.0)
        self.assertIsNone(m.mean_score(user, [entry()]))

    def test_counts_and_sorting(self):
        caught_up = entry(id=1, title="A", list_status="watching", updated_at=NOW - timedelta(days=2), aired_episodes=5, episodes_watched=5)
        behind = entry(id=2, title="B", list_status="watching", updated_at=NOW - timedelta(days=5), aired_episodes=6, episodes_watched=4)
        rewatch = entry(id=3, title="C", list_status="completed", is_rewatching=True, updated_at=NOW)
        planned = entry(id=4, title="D", list_status="plan_to_watch")
        items = [caught_up, behind, rewatch, planned]
        self.assertEqual([item.id for item in m.watching_sorted(items)], [2, 3, 1])
        counts = m.status_counts(items)
        self.assertEqual(counts["watching"], 3)
        self.assertEqual(counts["completed"], 1)
        self.assertEqual(counts["plan_to_watch"], 1)
        self.assertEqual(counts["total"], 4)

    def test_card_item(self):
        item = entry(
            id=9,
            title="T",
            title_en="E",
            list_status="watching",
            episodes_watched=2,
            num_episodes=12,
            streaming=(("Crunchyroll", "https://c"),),
            schedule=(m.Airing(NOW, 3),),
            aired_episodes=2,
        )
        card = m.card_item(item, prefer_english=True)
        self.assertEqual(card["title"], "E")
        self.assertEqual(card["next_episode"], 3)
        self.assertEqual(card["next_airing"], "2026-12-15T10:00:00+00:00")
        self.assertEqual(card["behind"], 0)
        self.assertEqual(card["streaming"], [{"site": "Crunchyroll", "url": "https://c"}])
        self.assertEqual(card["url"], "https://myanimelist.net/anime/9")
        upcoming = m.upcoming_item(item, item.schedule[0], prefer_english=False)
        self.assertEqual(upcoming["title"], "T")
        self.assertFalse(upcoming["premiere"])


def manga(**kwargs):
    """A MangaEntry with id 1 and title Test unless given."""
    values = {"id": 1, "title": "Test", "list_status": "reading"}
    values.update(kwargs)
    return m.MangaEntry(**values)


class MangaTests(unittest.TestCase):
    def test_parse(self):
        raw = {
            "node": {
                "id": 2,
                "title": "Berserk",
                "main_picture": {"medium": "https://cdn.example/m.jpg"},
                "alternative_titles": {"en": "Berserk EN"},
                "media_type": "manga",
                "status": "currently_publishing",
                "num_chapters": 0,
                "num_volumes": 0,
            },
            "list_status": {
                "status": "reading",
                "score": 9,
                "num_chapters_read": 120,
                "num_volumes_read": 10,
                "is_rereading": False,
                "updated_at": "2026-12-01T10:00:00+00:00",
            },
        }
        item = m.parse_manga_item(raw)
        self.assertEqual(item.id, 2)
        self.assertEqual(item.chapters_read, 120)
        self.assertEqual(item.volumes_read, 10)
        self.assertEqual(item.url, "https://myanimelist.net/manga/2")
        self.assertTrue(item.in_reading)
        self.assertEqual(item.display_title(True), "Berserk EN")
        self.assertIsNone(m.parse_manga_item({"node": {"id": "x"}}))
        details = m.parse_manga_item({"node": {"id": 3, "title": "X"}})
        self.assertFalse(details.on_list)
        self.assertEqual(details.list_status, "plan_to_read")

    def test_apply_list_status(self):
        item = manga(chapters_read=3)
        m.apply_manga_list_status(item, {"status": "completed", "num_chapters_read": 10, "num_volumes_read": 2, "score": 7})
        self.assertEqual((item.list_status, item.chapters_read, item.volumes_read, item.score), ("completed", 10, 2, 7))

    def test_first_chapter_starts_reading(self):
        update = m.chapter_update(manga(list_status="plan_to_read"), 1, TODAY)
        self.assertEqual(update, {"num_chapters_read": 1, "status": "reading", "start_date": TODAY})

    def test_middle_chapter(self):
        self.assertEqual(m.chapter_update(manga(chapters_read=4, num_chapters=10), 1, TODAY), {"num_chapters_read": 5})

    def test_last_chapter_completes_with_volumes(self):
        item = manga(chapters_read=9, num_chapters=10, num_volumes=2, volumes_read=1, start_date="2026-01-01")
        update = m.chapter_update(item, 1, TODAY)
        self.assertEqual(
            update, {"num_chapters_read": 10, "num_volumes_read": 2, "status": "completed", "finish_date": TODAY}
        )

    def test_reread_completes(self):
        item = manga(list_status="completed", is_rereading=True, times_reread=1, chapters_read=9, num_chapters=10,
                     start_date="2026-01-01", finish_date="2026-02-01")
        update = m.chapter_update(item, 1, TODAY)
        self.assertEqual(
            update, {"num_chapters_read": 10, "is_rereading": False, "num_times_reread": 2, "status": "completed"}
        )

    def test_unknown_total_and_take_back(self):
        self.assertEqual(m.chapter_update(manga(chapters_read=300), 2, TODAY), {"num_chapters_read": 302})
        item = manga(list_status="completed", chapters_read=10, num_chapters=10, start_date="2026-01-01")
        self.assertEqual(m.chapter_update(item, -1, TODAY), {"num_chapters_read": 9, "status": "reading"})
        self.assertEqual(m.chapter_update(manga(chapters_read=0), -1, TODAY), {"num_chapters_read": 0})

    def test_counts_and_sorting(self):
        old = manga(id=1, title="Old", updated_at=NOW - timedelta(days=3))
        new = manga(id=2, title="New", updated_at=NOW)
        reread = manga(id=3, list_status="completed", is_rereading=True)
        plan = manga(id=4, list_status="plan_to_read")
        self.assertEqual([e.id for e in m.reading_sorted([old, new, reread, plan])], [2, 1, 3])
        counts = m.manga_status_counts([old, new, reread, plan])
        self.assertEqual((counts["reading"], counts["completed"], counts["plan_to_read"], counts["total"]), (3, 1, 1, 4))
        card = m.manga_card_item(manga(num_chapters=0, chapters_read=5), False)
        self.assertIsNone(card["total_chapters"])
        self.assertEqual(card["chapters"], 5)


class SeasonTests(unittest.TestCase):
    def test_season_of(self):
        from datetime import date

        self.assertEqual(m.season_of(date(2027, 1, 5)), (2027, "winter"))
        self.assertEqual(m.season_of(date(2026, 12, 15)), (2026, "fall"))
        self.assertEqual(m.season_of(date(2026, 4, 1)), (2026, "spring"))
        self.assertEqual(m.season_of(date(2026, 9, 30)), (2026, "summer"))

    def test_items(self):
        season = [
            entry(id=1, title="Hit", season="winter 2027", media_type="tv", mean=8.5),
            entry(id=2, title="Sequel from fall", season="fall 2026", media_type="tv"),
            entry(id=3, title="Music", season="winter 2027", media_type="music"),
            entry(id=4, title="Second", season="winter 2027", media_type="ona"),
            entry(id=5, title="Mine", season="winter 2027", media_type="tv"),
        ]
        mine = {5: entry(id=5, list_status="plan_to_watch", score=7)}
        items = m.season_items(season, mine, 2027, "winter", False, limit=1)
        self.assertEqual([item["id"] for item in items], [1, 5])
        self.assertEqual(items[1]["status"], "plan_to_watch")
        self.assertIsNone(items[0]["status"])
        self.assertEqual(items[0]["mean"], 8.5)
        self.assertEqual(items[1]["watched"], 0)
        self.assertIsNone(items[0]["watched"])
        self.assertEqual([item["score"] for item in items], [None, 7])
        self.assertEqual(len(m.season_items(season, {}, 2027, "winter", False, limit=10)), 3)


class TasteTests(unittest.TestCase):
    @staticmethod
    def scored():
        """Twenty anime: Action gets high scores, Romance low ones, and one Horror a 10."""
        items = [entry(id=i, score=9, genres=("Action", "School"), mean=7.0) for i in range(1, 11)]
        items += [entry(id=i, score=7, genres=("Romance", "School"), mean=8.0) for i in range(11, 20)]
        return [*items, entry(id=20, score=10, genres=("Horror",))]

    def test_genres_parsed(self):
        node = {"id": 1, "genres": [{"id": 1, "name": "Action"}, {"id": 1, "name": "Action"}, {"name": ""}, "x", None]}
        self.assertEqual(m.parse_list_item({"node": node}).genres, ("Action",))
        self.assertEqual(m.parse_manga_item({"node": node}).genres, ("Action",))
        self.assertEqual(m.parse_list_item({"node": {"id": 1}}).genres, ())
        self.assertEqual(m.parse_list_item({"node": {"id": 1, "genres": "Action"}}).genres, ())

    def test_too_few_scores(self):
        self.assertIsNone(m.taste_of(self.scored()[:9]))
        # Without a score, without genres, or not on the list does not count.
        others = [entry(id=50, genres=("Action",)), entry(id=51, score=8), entry(id=52, score=8, genres=("Action",), on_list=False)]
        self.assertIsNone(m.taste_of([*self.scored()[:9], *others]))
        self.assertEqual(m.taste_of([*self.scored()[:10], *others]).count, 10)

    def test_taste(self):
        taste = m.taste_of(self.scored())
        self.assertEqual(taste.count, 20)
        self.assertAlmostEqual(taste.mean, 8.15)
        self.assertAlmostEqual(taste.others_mean, 142 / 19)
        self.assertEqual((taste.genres["Action"].count, taste.genres["Action"].mean), (10, 9))
        self.assertAlmostEqual(taste.genres["Action"].weight, 10 * 0.85 / 20)
        self.assertLess(taste.genres["Romance"].weight, 0)
        # One 10 says less than ten 9s.
        self.assertLess(taste.genres["Horror"].weight, taste.genres["Action"].weight)
        self.assertEqual(taste.as_dict()["genres"]["Action"], {"count": 10, "mean": 9})

    def test_match(self):
        taste = m.taste_of(self.scored())
        action, romance = taste.match(("Action",), None), taste.match(("Romance",), None)
        self.assertGreater(action, 0)
        self.assertLess(romance, 0)
        self.assertEqual(taste.match(("Unknown",), None), 0)
        self.assertIsNone(taste.match((), 9.0))
        # The score of others counts a little, and no more than its cap.
        self.assertGreater(taste.match(("Action",), 8.5), action)
        self.assertLess(taste.match(("Action",), 6.5), action)
        self.assertAlmostEqual(taste.match(("Action",), 1.0), action - m.TASTE_MEAN_WEIGHT * m.TASTE_MEAN_CAP, places=3)
        self.assertGreater(taste.match(("Action",), 1.0), romance)

    def test_why(self):
        taste = m.taste_of(self.scored())
        # Horror has only one score and Romance a low one; School is just the usual.
        self.assertEqual(taste.why(("Romance", "Horror", "School", "Action")), ["Action"])
        self.assertEqual(taste.why(("Romance",)), [])

    def test_list_items(self):
        taste = m.taste_of(self.scored())
        item = m.list_item(entry(genres=("Action",), mean=7.9, season="fall 2026", episode_minutes=23), False, taste)
        self.assertEqual((item["genres"], item["mean"], item["season"], item["minutes"]), (["Action"], 7.9, "fall 2026", 23))
        self.assertGreater(item["match"], 0)
        self.assertEqual(item["why"], ["Action"])
        plain = m.list_item(entry(genres=("Action",)), False)
        self.assertEqual((plain["match"], plain["why"]), (None, []))
        book = m.manga_list_item(m.MangaEntry(id=1, title="Book", genres=("Drama",), mean=8.1), False)
        self.assertEqual((book["genres"], book["mean"]), (["Drama"], 8.1))

    def test_season(self):
        taste = m.taste_of(self.scored())
        base = {"season": "winter 2027", "media_type": "tv"}
        season = [
            entry(id=101, genres=("Romance",), **base),
            entry(id=102, genres=("Romance",), **base),
            entry(id=103, genres=("Unknown",), **base),
            entry(id=104, genres=("Action", "School"), **base),
            entry(id=105, genres=("Action",), **base),
            entry(id=106, **base),
        ]
        ids = lambda **options: [i["id"] for i in m.season_items(season, {}, 2027, "winter", False, 1, **options)]
        self.assertEqual(ids(), [101])
        # The less popular ones that fit come too, in the order of popularity; what does not fit stays out.
        self.assertEqual(ids(taste=taste, extra=1), [101, 105])
        self.assertEqual(ids(taste=taste, extra=9), [101, 104, 105])
        items = m.season_items(season, {}, 2027, "winter", False, 9, taste, 9)
        self.assertEqual(len(items), 6)
        self.assertEqual(items[4]["why"], ["Action"])
        self.assertIsNone(items[5]["match"])


class ByStatusTests(unittest.TestCase):
    def test_anime(self):
        old = entry(id=1, title="Old", list_status="plan_to_watch", updated_at=NOW - timedelta(days=9))
        new = entry(id=2, title="New", list_status="plan_to_watch", updated_at=NOW)
        never = entry(id=3, title="Never updated", list_status="plan_to_watch")
        done = entry(id=4, title="Done", list_status="completed", updated_at=NOW)
        rewatch = entry(id=5, title="Again", list_status="completed", is_rewatching=True, updated_at=NOW)
        dropped = entry(id=6, title="Dropped", list_status="dropped")
        items = [old, new, never, done, rewatch, dropped]
        self.assertEqual([e.id for e in m.by_status(items, "plan_to_watch")], [2, 1, 3])
        self.assertEqual([e.id for e in m.by_status(items, "completed")], [4])
        self.assertEqual([e.id for e in m.by_status(items, "watching")], [5])
        self.assertEqual([e.id for e in m.by_status(items, "dropped")], [6])
        self.assertEqual(m.by_status(items, "on_hold"), [])

    def test_manga(self):
        reread = m.MangaEntry(id=1, title="Again", list_status="completed", is_rereading=True)
        done = m.MangaEntry(id=2, title="Done", list_status="completed")
        planned = m.MangaEntry(id=3, title="Planned", list_status="plan_to_read")
        items = [reread, done, planned]
        self.assertEqual([e.id for e in m.by_status(items, "reading")], [1])
        self.assertEqual([e.id for e in m.by_status(items, "completed")], [2])
        self.assertEqual([e.id for e in m.by_status(items, "plan_to_read")], [3])


class WatchedButtonTests(unittest.TestCase):
    ENTRY_ID = "01M9XD37DNCH8HSB3YPFAAR05R"

    def test_action_round_trip(self):
        action = m.watched_action(self.ENTRY_ID, 52991, 12)
        self.assertEqual(action, f"ANIME_TRACKER_WATCHED_{self.ENTRY_ID}_52991_12")
        self.assertEqual(m.parse_watched_action(action), (self.ENTRY_ID, 52991, 12))
        # A config entry id with an underscore still parses, because the numbers are split off the end.
        self.assertEqual(m.parse_watched_action(m.watched_action("a_b", 1, 2)), ("a_b", 1, 2))

    def test_other_actions(self):
        for action in (None, 12, "", "FALSE_ALARM", "ANIME_TRACKER_WATCHED_", "ANIME_TRACKER_WATCHED_x_1",
                       "ANIME_TRACKER_WATCHED_x_a_2", "ANIME_TRACKER_WATCHED_x_0_2", "ANIME_TRACKER_WATCHED__1_2"):
            self.assertIsNone(m.parse_watched_action(action), action)

    def test_next_to_watch(self):
        self.assertEqual(m.next_to_watch(entry(episodes_watched=3, num_episodes=12)), 4)
        self.assertEqual(m.next_to_watch(entry(episodes_watched=3)), 4)  # length not known yet
        self.assertIsNone(m.next_to_watch(entry(episodes_watched=12, num_episodes=12)))

    def test_update_only_for_the_next_episode(self):
        show = entry(list_status="watching", episodes_watched=3, num_episodes=12, start_date="2026-12-01")
        self.assertEqual(m.watched_button_update(show, 4, TODAY), {"num_watched_episodes": 4})
        self.assertIsNone(m.watched_button_update(show, 3, TODAY))  # pressed twice
        self.assertIsNone(m.watched_button_update(show, 6, TODAY))  # progress changed since the push

    def test_last_episode_completes(self):
        show = entry(list_status="watching", episodes_watched=11, num_episodes=12, start_date="2026-12-01")
        update = m.watched_button_update(show, 12, TODAY)
        self.assertEqual(update["status"], "completed")
        self.assertEqual(update["num_watched_episodes"], 12)
        self.assertEqual(update["finish_date"], TODAY)


class StreamingOrderTests(unittest.TestCase):
    LINKS = (
        ("Hulu", "https://www.hulu.com/one"),
        ("Netflix", "https://www.netflix.com/title/1"),
        ("Crunchyroll", "https://www.crunchyroll.com/one"),
        ("YouTube", "https://www.youtube.com/one"),
    )

    def test_http_links_are_made_https(self):
        media = ScheduleTests.media()
        media["externalLinks"] = [
            {"site": "Crunchyroll", "url": "http://www.crunchyroll.com/one-piece", "type": "STREAMING"},
            {"site": "Netflix", "url": "https://www.netflix.com/title/1", "type": "STREAMING"},
            {"site": "Odd", "url": "ftp://example.com/x", "type": "STREAMING"},
        ]
        _, schedule = m.parse_anilist_media(media)
        self.assertEqual(
            schedule.streaming,
            (("Crunchyroll", "https://www.crunchyroll.com/one-piece"), ("Netflix", "https://www.netflix.com/title/1")),
        )
        self.assertIsNone(m.secure_url("https://"))
        self.assertIsNone(m.secure_url(None))

    def test_preferred_first_and_us_only_last(self):
        ordered = m.order_streaming(self.LINKS, "crunchyroll", m.US_ONLY_SITES)
        self.assertEqual([site for site, _ in ordered], ["Crunchyroll", "Netflix", "YouTube", "Hulu"])

    def test_without_preference_keeps_order(self):
        self.assertEqual(m.order_streaming(self.LINKS), self.LINKS)
        self.assertEqual(m.order_streaming(self.LINKS, "Not there"), self.LINKS)

    def test_apply_orders_links(self):
        schedule = m.Schedule(streaming=self.LINKS)
        item = entry(list_status="watching", airing_status="finished_airing")
        m.apply_schedules([item], {1: schedule}, NOW, streaming_first="Crunchyroll", streaming_last={"Hulu"})
        self.assertEqual(item.streaming[0][0], "Crunchyroll")
        self.assertEqual(m.card_item(item, False)["streaming"][0]["site"], "Crunchyroll")


class SearchItemTests(unittest.TestCase):
    def test_not_on_list(self):
        found = entry(id=5, title="Found", on_list=False, list_status="watching", score=0, mean=8.1, num_episodes=24)
        item = m.search_item(found, False)
        self.assertIsNone(item["status"])
        self.assertIsNone(item["score"])
        self.assertEqual(item["mean"], 8.1)
        self.assertEqual(item["total"], 24)

    def test_on_list(self):
        mine = entry(id=5, title="Mine", list_status="completed", score=9)
        item = m.search_item(mine, False)
        self.assertEqual((item["status"], item["score"]), ("completed", 9))


def upcoming(**kwargs):
    values = {
        "idMal": 100,
        "title": {"romaji": "Show Season 2", "english": "Show 2"},
        "format": "TV",
        "status": "NOT_YET_RELEASED",
        "season": "WINTER",
        "seasonYear": 2027,
        "startDate": {"year": 2027, "month": 1, "day": 9},
        "episodes": None,
        "coverImage": {"large": "http://img.example/2.jpg"},
        "relations": {
            "edges": [
                {"relationType": "PREQUEL", "node": {"idMal": 1, "type": "ANIME"}},
                {"relationType": "ADAPTATION", "node": {"idMal": 7, "type": "MANGA"}},
                {"relationType": "PREQUEL", "node": {"idMal": 8, "type": "MANGA"}},
            ]
        },
    }
    values.update(kwargs)
    return m.parse_anilist_upcoming(values)


class NewSeasonTests(unittest.TestCase):
    def test_parse(self):
        anime = upcoming()
        self.assertEqual(anime.id, 100)
        self.assertEqual(anime.title, "Show Season 2")
        self.assertEqual(anime.display_title(True), "Show 2")
        self.assertEqual(anime.media_type, "tv")
        self.assertEqual(anime.airing_status, "not_yet_aired")
        self.assertEqual(anime.start.isoformat(), "2027-01-09")
        self.assertEqual(anime.season, "winter 2027")
        self.assertEqual(anime.picture, "https://img.example/2.jpg")
        self.assertEqual(anime.prequels, (1,))
        self.assertIsNone(m.parse_anilist_upcoming({"idMal": None}))
        self.assertIsNone(upcoming(startDate={"year": 2027, "month": None, "day": None}).start)

    def test_seasons_ahead(self):
        self.assertEqual(
            m.seasons_ahead(2026, "fall", 3), [(2026, "fall"), (2027, "winter"), (2027, "spring")]
        )

    def test_only_sequels_of_what_you_watched(self):
        entries = {
            1: entry(id=1, title="Show", list_status="completed"),
            2: entry(id=2, title="Dropped show", list_status="dropped"),
            3: entry(id=3, title="Planned show", list_status="plan_to_watch"),
            4: entry(id=4, title="Watching show", list_status="watching"),
        }
        coming = [
            upcoming(),
            upcoming(idMal=200, relations={"edges": [{"relationType": "PREQUEL", "node": {"idMal": 2}}]}),
            upcoming(idMal=300, relations={"edges": [{"relationType": "PREQUEL", "node": {"idMal": 3}}]}),
            upcoming(idMal=400, startDate={"year": 2026, "month": 10, "day": 1},
                     relations={"edges": [{"relationType": "PREQUEL", "node": {"idMal": 4}}]}),
            upcoming(idMal=500, relations={"edges": [{"relationType": "SEQUEL", "node": {"idMal": 1}}]}),
        ]
        found = m.find_new_seasons(coming, entries)
        self.assertEqual([item.anime.id for item in found], [400, 100])  # earliest start first
        self.assertEqual(found[1].prequel.id, 1)

    def test_on_list_already(self):
        entries = {1: entry(id=1, list_status="completed")}
        planned = dict(entries)
        planned[100] = entry(id=100, list_status="plan_to_watch")
        found = m.find_new_seasons([upcoming()], planned)
        self.assertEqual(m.new_season_item(found[0], False)["status"], "plan_to_watch")
        watching = dict(entries)
        watching[100] = entry(id=100, list_status="watching")
        self.assertEqual(m.find_new_seasons([upcoming()], watching), [])

    def test_texts(self):
        found = m.find_new_seasons([upcoming()], {1: entry(id=1, title="Show", list_status="completed")})
        today = m.date(2026, 12, 16)
        self.assertEqual(m.new_season_text(found[0], False, today), "Show Season 2 starts Jan 9, 2027. You watched Show.")
        airing = m.find_new_seasons(
            [upcoming(status="RELEASING", startDate={})], {1: entry(id=1, title="Show", list_status="completed")}
        )
        self.assertEqual(m.new_season_text(airing[0], True, today), "Show 2 is airing now. You watched Show.")
        many = found * 6
        self.assertEqual(m.new_seasons_text(many, False).split(":")[0], "6 new seasons of anime you watched")
        self.assertTrue(m.new_seasons_text(many, False).endswith("and 2 more."))

    def test_plan_action(self):
        action = m.plan_action("entry_1", 100)
        self.assertEqual(m.parse_plan_action(action), ("entry_1", 100))
        for other in (None, "ANIME_TRACKER_PLAN_x", "ANIME_TRACKER_PLAN_x_0", "ANIME_TRACKER_WATCHED_x_1_2"):
            self.assertIsNone(m.parse_plan_action(other), other)


class WeekTests(unittest.TestCase):
    def test_summary(self):
        before = [
            entry(id=1, title="Long", list_status="watching", episodes_watched=3, num_episodes=24, episode_minutes=24),
            entry(id=2, title="Short", list_status="watching", episodes_watched=1, episode_minutes=12),
        ]
        manga = [m.MangaEntry(id=9, title="Book", list_status="reading", chapters_read=10)]
        snapshot = m.week_snapshot(before, manga, m.date(2026, 12, 13))
        after = [
            entry(id=1, title="Long", list_status="watching", episodes_watched=8, num_episodes=24, episode_minutes=24),
            entry(id=2, title="Short", list_status="watching", episodes_watched=2, episode_minutes=12),
            # Added this week but finished long ago: does not count.
            entry(id=3, title="Old", list_status="completed", episodes_watched=50, start_date="2019-01-01"),
            # Started this week: counts from zero.
            entry(id=4, title="New", list_status="watching", episodes_watched=2, episode_minutes=24, start_date="2026-12-14"),
        ]
        manga_after = [m.MangaEntry(id=9, title="Book", list_status="reading", chapters_read=14)]
        summary = m.week_summary(snapshot, after, manga_after, False)
        self.assertEqual(summary.episodes, 8)
        self.assertEqual(summary.minutes, 5 * 24 + 12 + 2 * 24)
        self.assertEqual(summary.chapters, 4)
        self.assertEqual(summary.top, [("Long", 5), ("New", 2), ("Short", 1)])
        message = m.week_message(summary, m.date(2026, 12, 13), m.date(2026, 12, 20))
        self.assertEqual(message["title"], "Your anime week")
        self.assertEqual(
            message["message"],
            "8 episodes watched (3.0 hours). Most: Long (5), New (2), Short (1). 4 manga chapters read.",
        )

    def test_one_show_and_nothing(self):
        summary = m.WeekSummary(episodes=1, minutes=24, top=[("Only", 1)])
        message = m.week_message(summary, m.date(2026, 12, 13), m.date(2026, 12, 20))
        self.assertEqual(message["message"], "1 episode of Only watched (24 min).")
        self.assertIsNone(m.week_message(m.WeekSummary(), m.date(2026, 12, 13), m.date(2026, 12, 20)))
        longer = m.week_message(summary, m.date(2026, 11, 1), m.date(2026, 12, 20))
        self.assertEqual(longer["title"], "Your anime since Nov 1")

    def test_rewatch_counts(self):
        show = entry(id=1, list_status="completed", episodes_watched=12, num_episodes=12)
        snapshot = m.week_snapshot([show], None, m.date(2026, 12, 13))
        rewatched = entry(id=1, list_status="watching", is_rewatching=True, episodes_watched=2,
                          times_rewatched=1, num_episodes=12)
        self.assertEqual(m.week_summary(snapshot, [rewatched], None, False).episodes, 2)


class PremiereTests(unittest.TestCase):
    def test_has_started(self):
        self.assertTrue(m.has_started(entry(aired_episodes=1)))
        self.assertFalse(m.has_started(entry(aired_episodes=0, airing_status="currently_airing")))
        self.assertTrue(m.has_started(entry(airing_status="currently_airing")))
        self.assertTrue(m.has_started(entry(airing_status="finished_airing")))
        self.assertFalse(m.has_started(entry(airing_status="not_yet_aired")))
        self.assertIsNone(m.has_started(entry()))

    def test_text(self):
        show = entry(title="One Punch Man 3 Part 2", aired_episodes=1, streaming=(("Crunchyroll", "https://cr.example/opm"),))
        self.assertEqual(
            m.premiere_text(show, False),
            "One Punch Man 3 Part 2 has started: episode 1 is out. Watch it on Crunchyroll.",
        )
        dropped_at_once = entry(title="Drop", aired_episodes=8)
        self.assertEqual(m.premiere_text(dropped_at_once, False), "Drop has started: 8 episodes are out.")


class YearTests(unittest.TestCase):
    def test_parse_day(self):
        self.assertEqual(m.parse_day("2026-05-04"), m.date(2026, 5, 4))
        self.assertEqual(m.parse_day("2026-05"), m.date(2026, 5, 1))
        self.assertEqual(m.parse_day("2026"), m.date(2026, 1, 1))
        self.assertIsNone(m.parse_day(""))
        self.assertIsNone(m.parse_day("soon"))

    def test_estimate_from_dates(self):
        entries = [
            # Started and finished this year: all 12 count.
            entry(id=1, title="Short", list_status="completed", episodes_watched=12, num_episodes=12, score=9,
                  episode_minutes=24, start_date="2026-03-01", finish_date="2026-03-20"),
            # Started two years ago, still watching: only this year's share counts.
            entry(id=2, title="Long", list_status="watching", episodes_watched=730, episode_minutes=24,
                  start_date="2025-01-01", updated_at=datetime(2026, 12, 31, 12, tzinfo=UTC)),
            # Finished last year: nothing.
            entry(id=3, title="Old", list_status="completed", episodes_watched=24, score=10,
                  start_date="2025-01-01", finish_date="2025-02-01"),
            # No start date but finished this year: counts as a whole.
            entry(id=4, title="Undated", list_status="completed", episodes_watched=13, score=8, finish_date="2026-07"),
            # No dates at all: unknown, left out.
            entry(id=5, title="Unknown", list_status="watching", episodes_watched=40),
        ]
        books = [m.MangaEntry(id=9, title="Book", list_status="completed", chapters_read=50,
                              start_date="2026-01-01", finish_date="2026-02-01")]
        summary = m.year_summary(2026, None, entries, books, False)
        self.assertFalse(summary["exact"])
        self.assertEqual(summary["since"], "2026-01-01")
        self.assertEqual(summary["completed"], 2)
        self.assertEqual(summary["manga_completed"], 1)
        self.assertEqual(summary["chapters"], 50)
        long_share = round(730 * 365 / 730)
        self.assertEqual(summary["episodes"], 12 + long_share + 13)
        self.assertEqual([item["title"] for item in summary["most_watched"]], ["Long", "Undated", "Short"])
        top = [(item["title"], item["score"]) for item in summary["top_rated"]]
        self.assertEqual(top, [("Short", 9), ("Undated", 8)])
        message = m.year_message(summary)
        self.assertEqual(message["title"], "Your 2026 in anime")
        self.assertTrue(message["message"].startswith(f"About {summary['episodes']} episodes watched ("))
        self.assertIn("2 anime completed.", message["message"])
        self.assertIn("Most watched: Long (365), Undated (13), Short (12).", message["message"])
        self.assertIn("Top rated: Short (9), Undated (8).", message["message"])
        self.assertTrue(message["message"].endswith("50 manga chapters read and 1 manga completed."))

    def test_exact_with_snapshot(self):
        before = [entry(id=1, title="Long", list_status="watching", episodes_watched=100, episode_minutes=24)]
        snapshot = m.week_snapshot(before, None, m.date(2027, 1, 1))
        self.assertTrue(m.year_is_exact(snapshot, 2027))
        self.assertFalse(m.year_is_exact(snapshot, 2026))
        self.assertFalse(m.year_is_exact(m.week_snapshot(before, None, m.date(2027, 3, 1)), 2027))
        after = [
            entry(id=1, title="Long", list_status="watching", episodes_watched=130, episode_minutes=24),
            entry(id=2, title="New", list_status="completed", episodes_watched=12, num_episodes=12, score=7,
                  start_date="2027-02-01", finish_date="2027-02-14"),
        ]
        summary = m.year_summary(2027, snapshot, after, None, False)
        self.assertTrue(summary["exact"])
        self.assertEqual(summary["episodes"], 42)
        self.assertEqual(summary["minutes"], 42 * 24)
        self.assertIsNone(summary["chapters"])
        message = m.year_message(summary)
        self.assertTrue(message["message"].startswith("42 episodes watched (17 hours). 1 anime completed."))

    def test_nothing(self):
        self.assertIsNone(m.year_message(m.year_summary(2026, None, [], None, False)))


class CatchUpTests(unittest.TestCase):
    TODAY = m.date(2026, 12, 20)

    def periods(self, counts):
        """Weekly periods ending on TODAY with these episode counts for anime 1."""
        found = []
        for index, count in enumerate(counts):
            until = self.TODAY - timedelta(days=7 * (len(counts) - 1 - index))
            found.append({"since": (until - timedelta(days=7)).isoformat(), "until": until.isoformat(),
                          "anime": {"1": count} if count else {}})
        return found

    def test_hardly_behind(self):
        self.assertIsNone(m.catch_up(entry(aired_episodes=4, episodes_watched=0), [], self.TODAY))
        self.assertIsNone(m.catch_up(entry(), [], self.TODAY))

    def test_recent_pace(self):
        show = entry(aired_episodes=100, episodes_watched=40, episode_minutes=24, airing_status="finished_airing")
        info = m.catch_up(show, self.periods([14, 14]), self.TODAY)
        self.assertEqual(info["episodes"], 60)
        self.assertEqual(info["minutes"], 60 * 24)
        self.assertEqual(info["per_week"], 14.0)
        self.assertEqual(info["source"], "recent")
        self.assertEqual(info["until"], (self.TODAY + timedelta(days=30)).isoformat())
        self.assertFalse(info["never"])

    def test_airing_takes_one_a_week(self):
        show = entry(aired_episodes=100, episodes_watched=40, airing_status="currently_airing")
        info = m.catch_up(show, self.periods([7, 7]), self.TODAY)
        self.assertEqual(info["until"], (self.TODAY + timedelta(days=70)).isoformat())
        slow = m.catch_up(show, self.periods([1, 0]), self.TODAY)
        self.assertTrue(slow["never"])
        self.assertIsNone(slow["until"])

    def test_since_start_when_too_few_weeks(self):
        show = entry(aired_episodes=1150, episodes_watched=560, start_date="2025-12-20",
                     airing_status="currently_airing")
        info = m.catch_up(show, self.periods([20]), self.TODAY)
        self.assertEqual(info["source"], "since_start")
        self.assertAlmostEqual(info["per_week"], round(560 / 365 * 7, 1))
        self.assertIsNotNone(info["until"])
        unknown = m.catch_up(entry(aired_episodes=50, episodes_watched=10), [], self.TODAY)
        self.assertIsNone(unknown["per_week"])
        self.assertIsNone(unknown["source"])
        self.assertIsNone(unknown["until"])
        self.assertFalse(unknown["never"])

    def test_weeks_before_the_start_do_not_count(self):
        show = entry(aired_episodes=50, episodes_watched=10, start_date="2026-12-10")
        self.assertIsNone(m.recent_pace(self.periods([0, 0, 10]), show))
        self.assertEqual(m.recent_pace(self.periods([0, 10, 10]), entry(start_date="2026-12-06")), 10.0)
        # Started halfway through a week: only the days since the start count.
        self.assertAlmostEqual(m.recent_pace(self.periods([5, 10, 10]), entry(start_date="2026-12-01")), 25 / 19 * 7)

    def test_periods_are_kept_short(self):
        before = [entry(id=1, episodes_watched=3)]
        snapshot = m.week_snapshot(before, None, m.date(2026, 12, 13))
        period = m.pace_period(snapshot, [entry(id=1, episodes_watched=8)], self.TODAY)
        self.assertEqual(period, {"since": "2026-12-13", "until": "2026-12-20", "anime": {"1": 5}})
        kept = []
        for _ in range(m.PACE_PERIODS + 3):
            kept = m.add_pace_period(kept, period)
        self.assertEqual(len(kept), m.PACE_PERIODS)


if __name__ == "__main__":
    unittest.main(verbosity=1)
