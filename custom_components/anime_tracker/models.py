"""Data model and pure helpers for the Anime Tracker integration.

Nothing in this module talks to the network or imports Home Assistant, so it can be
tested on its own (see tests/test_models.py).
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
import math
from datetime import UTC, date, datetime, timedelta, timezone
from typing import Any

# MyAnimeList gives broadcast slots in Japanese time. Japan has no daylight saving time.
JST = timezone(timedelta(hours=9), "JST")
WEEKDAYS = {
    "monday": 0,
    "tuesday": 1,
    "wednesday": 2,
    "thursday": 3,
    "friday": 4,
    "saturday": 5,
    "sunday": 6,
}
DEFAULT_EPISODE_MINUTES = 24
# How far ahead a weekly MyAnimeList broadcast slot is repeated when AniList has no schedule.
BROADCAST_HORIZON = timedelta(weeks=6)
ANIME_URL = "https://myanimelist.net/anime/{}"
MANGA_URL = "https://myanimelist.net/manga/{}"
SEASON_URL = "https://myanimelist.net/anime/season/{}/{}"

WATCHING = "watching"
COMPLETED = "completed"
ON_HOLD = "on_hold"
DROPPED = "dropped"
PLAN_TO_WATCH = "plan_to_watch"
LIST_STATUSES = (WATCHING, COMPLETED, ON_HOLD, DROPPED, PLAN_TO_WATCH)

READING = "reading"
PLAN_TO_READ = "plan_to_read"
MANGA_STATUSES = (READING, COMPLETED, ON_HOLD, DROPPED, PLAN_TO_READ)

SEASONS = ("winter", "spring", "summer", "fall")
# Seasonal anime of these kinds are shown; music videos, promos and ads are not.
SEASON_MEDIA_TYPES = frozenset({"tv", "ona", "ova", "movie", "special", "tv_special"})

CURRENTLY_AIRING = "currently_airing"
NOT_YET_AIRED = "not_yet_aired"
FINISHED_AIRING = "finished_airing"

SOURCE_ANILIST = "anilist"
SOURCE_BROADCAST = "broadcast"

# Streaming sites that only work in the United States. Outside it their links go last.
US_ONLY_SITES = frozenset({"Hulu", "Hoopla", "Peacock", "Adult Swim", "Funimation", "VRV", "Tubi TV"})


def _int(value: Any, default: int = 0) -> int:
    """Return value as int, or default when it is missing or not a number."""
    if isinstance(value, bool):
        return default
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        return int(value)
    if isinstance(value, str):
        try:
            return int(float(value))
        except ValueError:
            return default
    return default


def _float(value: Any) -> float | None:
    """Return value as float, or None when it is missing or not a number."""
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        try:
            return float(value)
        except ValueError:
            return None
    return None


def _mapping(value: Any) -> Mapping[str, Any]:
    """Return value when it is a mapping, else an empty one."""
    return value if isinstance(value, Mapping) else {}


def _text(value: Any) -> str | None:
    """Return value when it is a non-empty string, else None."""
    return value if isinstance(value, str) and value else None


def _genres(value: Any) -> tuple[str, ...]:
    """The names of the genres, themes and demographics MyAnimeList gives, each once."""
    if not isinstance(value, (list, tuple)):
        return ()
    names = (_text(_mapping(item).get("name")) for item in value)
    return tuple(dict.fromkeys(name for name in names if name))


def parse_datetime(value: Any) -> datetime | None:
    """Parse an ISO 8601 timestamp from MyAnimeList into an aware UTC datetime."""
    if not isinstance(value, str) or not value:
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=UTC)
    return parsed.astimezone(UTC)


@dataclass(frozen=True, slots=True)
class Airing:
    """One broadcast. episode is None when only the weekly slot is known."""

    airing_at: datetime
    episode: int | None = None


@dataclass(frozen=True, slots=True)
class Schedule:
    """What AniList knows about the broadcasts of one anime."""

    airings: tuple[Airing, ...] = ()
    aired_episodes: int | None = None
    total_episodes: int | None = None
    streaming: tuple[tuple[str, str], ...] = ()


@dataclass(slots=True)
class AnimeEntry:
    """An anime with the user's list status for it."""

    id: int
    title: str
    title_en: str | None = None
    picture: str | None = None
    picture_large: str | None = None
    media_type: str | None = None
    airing_status: str | None = None
    num_episodes: int = 0
    episode_minutes: int | None = None
    broadcast_day: str | None = None
    broadcast_time: str | None = None
    mean: float | None = None
    season: str | None = None
    genres: tuple[str, ...] = ()
    on_list: bool = True
    list_status: str = PLAN_TO_WATCH
    score: int = 0
    episodes_watched: int = 0
    is_rewatching: bool = False
    times_rewatched: int = 0
    updated_at: datetime | None = None
    start_date: str | None = None
    finish_date: str | None = None
    # Filled in by apply_schedules.
    anilist_episodes: int | None = None
    schedule: tuple[Airing, ...] = ()
    schedule_source: str | None = None
    aired_episodes: int | None = None
    streaming: tuple[tuple[str, str], ...] = ()

    @property
    def url(self) -> str:
        """Link to the anime on MyAnimeList."""
        return ANIME_URL.format(self.id)

    @property
    def minutes(self) -> int:
        """Length of an episode in minutes."""
        return self.episode_minutes or DEFAULT_EPISODE_MINUTES

    @property
    def total_episodes(self) -> int | None:
        """Number of episodes, from MyAnimeList or else AniList. None while unknown."""
        return self.num_episodes or self.anilist_episodes or None

    @property
    def next_airing(self) -> Airing | None:
        """The broadcast that is on now or comes first."""
        return self.schedule[0] if self.schedule else None

    @property
    def behind(self) -> int | None:
        """Episodes that have aired but are not marked as watched yet."""
        if self.aired_episodes is None:
            return None
        return max(0, self.aired_episodes - self.episodes_watched)

    @property
    def in_watching(self) -> bool:
        """Whether MyAnimeList shows it under Watching (which includes rewatches)."""
        return self.list_status == WATCHING or (self.list_status == COMPLETED and self.is_rewatching)

    def display_title(self, prefer_english: bool) -> str:
        """The title to show: the English one when asked for and known."""
        if prefer_english and self.title_en:
            return self.title_en
        return self.title


@dataclass(slots=True)
class UserInfo:
    """The logged-in MyAnimeList user."""

    id: int
    name: str
    picture: str | None = None
    statistics: dict[str, float] = field(default_factory=dict)

    @property
    def profile_url(self) -> str:
        """Link to the user's profile."""
        return f"https://myanimelist.net/profile/{self.name}"


def parse_user(raw: Mapping[str, Any]) -> UserInfo:
    """Parse GET /users/@me."""
    statistics: dict[str, float] = {}
    for key, value in _mapping(raw.get("anime_statistics")).items():
        number = _float(value)
        if number is not None:
            statistics[str(key)] = number
    return UserInfo(
        id=_int(raw.get("id")),
        name=str(raw.get("name") or ""),
        picture=_text(raw.get("picture")),
        statistics=statistics,
    )


def parse_list_item(raw: Mapping[str, Any]) -> AnimeEntry | None:
    """Parse one item of a user's anime list: the anime (node) and its list status.

    An anime from GET /anime/{id} can be parsed too, as {"node": anime}; its list status is
    then in node.my_list_status.
    """
    node = raw.get("node")
    if not isinstance(node, Mapping):
        return None
    anime_id = node.get("id")
    if not isinstance(anime_id, int) or isinstance(anime_id, bool) or anime_id <= 0:
        return None
    list_status = _mapping(raw.get("list_status") or node.get("my_list_status"))
    picture = _mapping(node.get("main_picture"))
    alternative = _mapping(node.get("alternative_titles"))
    broadcast = _mapping(node.get("broadcast"))
    season = _mapping(node.get("start_season"))
    duration = _float(node.get("average_episode_duration"))
    season_text = None
    if season.get("season") and season.get("year"):
        season_text = f"{season['season']} {season['year']}"
    return AnimeEntry(
        id=anime_id,
        title=str(node.get("title") or f"#{anime_id}"),
        title_en=_text(alternative.get("en")),
        picture=_text(picture.get("medium")) or _text(picture.get("large")),
        picture_large=_text(picture.get("large")) or _text(picture.get("medium")),
        media_type=_text(node.get("media_type")),
        airing_status=_text(node.get("status")),
        num_episodes=_int(node.get("num_episodes")),
        episode_minutes=round(duration / 60) if duration and duration > 0 else None,
        broadcast_day=_text(broadcast.get("day_of_the_week")),
        broadcast_time=_text(broadcast.get("start_time")),
        mean=_float(node.get("mean")),
        season=season_text,
        genres=_genres(node.get("genres")),
        on_list=bool(list_status),
        list_status=_text(list_status.get("status")) or PLAN_TO_WATCH,
        score=_int(list_status.get("score")),
        episodes_watched=_int(list_status.get("num_episodes_watched")),
        is_rewatching=list_status.get("is_rewatching") is True,
        times_rewatched=_int(list_status.get("num_times_rewatched")),
        updated_at=parse_datetime(list_status.get("updated_at")),
        start_date=_text(list_status.get("start_date")),
        finish_date=_text(list_status.get("finish_date")),
    )


def apply_list_status(entry: AnimeEntry, raw: Mapping[str, Any]) -> None:
    """Update an entry in place with the list status MyAnimeList returned after a change."""
    entry.on_list = True
    if _text(raw.get("status")):
        entry.list_status = raw["status"]
    if "score" in raw:
        entry.score = _int(raw.get("score"))
    if "num_episodes_watched" in raw:
        entry.episodes_watched = _int(raw.get("num_episodes_watched"))
    if "is_rewatching" in raw:
        entry.is_rewatching = raw.get("is_rewatching") is True
    if "num_times_rewatched" in raw:
        entry.times_rewatched = _int(raw.get("num_times_rewatched"))
    updated = parse_datetime(raw.get("updated_at"))
    if updated is not None:
        entry.updated_at = updated
    if _text(raw.get("start_date")):
        entry.start_date = raw["start_date"]
    if _text(raw.get("finish_date")):
        entry.finish_date = raw["finish_date"]


def parse_anilist_media(raw: Mapping[str, Any]) -> tuple[int, Schedule] | None:
    """Parse one Media object from the AniList GraphQL API, keyed by its MyAnimeList id."""
    mal_id = raw.get("idMal")
    if not isinstance(mal_id, int) or isinstance(mal_id, bool):
        return None
    next_raw = _mapping(raw.get("nextAiringEpisode"))
    nodes = list(_mapping(raw.get("airingSchedule")).get("nodes") or [])
    if next_raw:
        nodes.append(next_raw)
    found: dict[tuple[str, int], Airing] = {}
    for node in nodes:
        if not isinstance(node, Mapping):
            continue
        timestamp = node.get("airingAt")
        if not isinstance(timestamp, int) or isinstance(timestamp, bool):
            continue
        episode = node.get("episode")
        number = episode if isinstance(episode, int) and not isinstance(episode, bool) else None
        key = ("episode", number) if number is not None else ("time", timestamp)
        found[key] = Airing(datetime.fromtimestamp(timestamp, tz=UTC), number)
    airings = tuple(sorted(found.values(), key=lambda airing: airing.airing_at))

    total = _int(raw.get("episodes")) or None
    aired: int | None = None
    next_episode = next_raw.get("episode")
    if isinstance(next_episode, int) and not isinstance(next_episode, bool):
        aired = max(0, next_episode - 1)
    elif raw.get("status") == "FINISHED" and total:
        aired = total
    elif raw.get("status") == "NOT_YET_RELEASED":
        aired = 0

    streaming: list[tuple[str, str]] = []
    for link in raw.get("externalLinks") or []:
        if not isinstance(link, Mapping) or link.get("type") != "STREAMING" or link.get("isDisabled"):
            continue
        site, url = link.get("site"), secure_url(link.get("url"))
        if not isinstance(site, str) or not site or url is None:
            continue
        if all(site != known for known, _ in streaming):
            streaming.append((site, url))
    return mal_id, Schedule(
        airings=airings,
        aired_episodes=aired,
        total_episodes=total,
        streaming=tuple(streaming),
    )


def secure_url(value: Any) -> str | None:
    """An https link; an old http link is made https. None for anything else."""
    if not isinstance(value, str):
        return None
    if value.lower().startswith("http://"):
        value = "https://" + value[len("http://") :]
    return value if value.lower().startswith("https://") and len(value) > len("https://") else None


def order_streaming(
    links: Iterable[tuple[str, str]], first: str | None = None, last: Iterable[str] = ()
) -> tuple[tuple[str, str], ...]:
    """Streaming links with the preferred site first and the sites in last at the end; otherwise AniList's order."""
    first_key = (first or "").strip().casefold()
    last_keys = {site.casefold() for site in last}

    def rank(item: tuple[int, tuple[str, str]]) -> tuple[int, int]:
        index, (site, _url) = item
        key = site.casefold()
        if first_key and key == first_key:
            return 0, index
        return (2 if key in last_keys else 1), index

    return tuple(link for _, link in sorted(enumerate(links), key=rank))


def broadcast_times(day: str | None, start_time: str | None, start: datetime, end: datetime) -> list[datetime]:
    """Moments (UTC) of a weekly MyAnimeList broadcast slot between start and end."""
    weekday = WEEKDAYS.get((day or "").lower())
    if weekday is None or not start_time:
        return []
    try:
        hour_text, minute_text = start_time.split(":")[:2]
        hour, minute = int(hour_text), int(minute_text)
    except ValueError:
        return []
    if hour < 0 or not 0 <= minute < 60:
        return []
    extra_days, hour = divmod(hour, 24)  # a slot written as 25:30 is 01:30 the next day
    local_start = start.astimezone(JST)
    first_day = local_start + timedelta(days=(weekday - local_start.weekday()) % 7)
    moment = first_day.replace(hour=hour, minute=minute, second=0, microsecond=0)
    moment += timedelta(days=extra_days)
    while moment - timedelta(days=7) >= local_start:
        moment -= timedelta(days=7)
    while moment < local_start:
        moment += timedelta(days=7)
    local_end = end.astimezone(JST)
    result: list[datetime] = []
    while moment <= local_end:
        result.append(moment.astimezone(UTC))
        moment += timedelta(days=7)
    return result


def _aired_from_schedule(schedule: Schedule, now: datetime) -> int | None:
    """Episodes aired by now, judged by the first numbered broadcast still to come."""
    numbered = [airing for airing in schedule.airings if airing.episode is not None]
    for airing in numbered:
        if airing.airing_at > now and airing.episode is not None:
            return max(0, airing.episode - 1)
    if numbered:
        return max(airing.episode or 0 for airing in numbered)
    return schedule.aired_episodes


def apply_schedules(
    entries: Iterable[AnimeEntry],
    schedules: Mapping[int, Schedule],
    now: datetime,
    *,
    streaming_first: str | None = None,
    streaming_last: Iterable[str] = (),
) -> None:
    """Fill schedule, aired episodes and streaming links of each entry.

    The streaming links are ordered with order_streaming().

    Only entries that wants_anilist() selects get a schedule. AniList data wins. Without it
    a currently airing anime gets its weekly MyAnimeList slot (without episode numbers),
    and a finished one counts all its episodes as aired. A broadcast stays in the schedule
    until it has ended.
    """
    for entry in entries:
        entry.schedule = ()
        entry.schedule_source = None
        entry.aired_episodes = None
        entry.anilist_episodes = None
        entry.streaming = ()
        duration = timedelta(minutes=entry.minutes)
        wanted = wants_anilist(entry)
        schedule = schedules.get(entry.id) if wanted else None
        if schedule is not None:
            entry.anilist_episodes = schedule.total_episodes
            entry.streaming = order_streaming(schedule.streaming, streaming_first, streaming_last)
            entry.schedule = tuple(airing for airing in schedule.airings if airing.airing_at + duration > now)
            entry.schedule_source = SOURCE_ANILIST if entry.schedule else None
            entry.aired_episodes = _aired_from_schedule(schedule, now)
        elif wanted and entry.airing_status == CURRENTLY_AIRING:
            moments = broadcast_times(entry.broadcast_day, entry.broadcast_time, now - duration, now + BROADCAST_HORIZON)
            entry.schedule = tuple(Airing(moment) for moment in moments)
            entry.schedule_source = SOURCE_BROADCAST if entry.schedule else None
        if entry.aired_episodes is None:
            if entry.airing_status == FINISHED_AIRING and entry.total_episodes:
                entry.aired_episodes = entry.total_episodes
            elif entry.airing_status == NOT_YET_AIRED:
                entry.aired_episodes = 0


def wants_anilist(entry: AnimeEntry) -> bool:
    """Whether AniList data (schedule, streaming links) is useful for this entry."""
    if entry.in_watching:
        return True
    return entry.list_status == PLAN_TO_WATCH and entry.airing_status in (CURRENTLY_AIRING, NOT_YET_AIRED)


def shows_in_upcoming(entry: AnimeEntry, airing: Airing) -> bool:
    """Every episode of what you watch, and only the premiere of what you plan to watch."""
    if entry.in_watching:
        return True
    return entry.list_status == PLAN_TO_WATCH and airing.episode == 1


def upcoming_airings(entries: Iterable[AnimeEntry], start: datetime, end: datetime) -> list[tuple[AnimeEntry, Airing]]:
    """Broadcasts that are on between start and end, in time order."""
    found: list[tuple[AnimeEntry, Airing]] = []
    for entry in entries:
        duration = timedelta(minutes=entry.minutes)
        for airing in entry.schedule:
            if airing.airing_at + duration <= start or airing.airing_at > end:
                continue
            if shows_in_upcoming(entry, airing):
                found.append((entry, airing))
    found.sort(key=lambda item: (item[1].airing_at, item[0].title.lower()))
    return found


def watching_sorted(entries: Iterable[AnimeEntry]) -> list[AnimeEntry]:
    """What you are watching: with episodes to catch up first, then the most recently updated."""
    watching = [entry for entry in entries if entry.in_watching]
    return sorted(
        watching,
        key=lambda entry: (
            0 if (entry.behind or 0) > 0 else 1,
            -(entry.updated_at.timestamp() if entry.updated_at else 0.0),
            entry.title.lower(),
        ),
    )


def by_status[T: (AnimeEntry, MangaEntry)](entries: Iterable[T], status: str) -> list[T]:
    """The entries MyAnimeList shows under a status, the most recently updated first.

    As on MyAnimeList, a rewatch or reread shows under Watching or Reading, not under Completed.
    """

    def again(entry: AnimeEntry | MangaEntry) -> bool:
        return entry.is_rewatching if isinstance(entry, AnimeEntry) else entry.is_rereading

    def shown(entry: AnimeEntry | MangaEntry) -> bool:
        if entry.list_status == COMPLETED and again(entry):
            return status in (WATCHING, READING)
        return entry.list_status == status

    return sorted(
        (entry for entry in entries if shown(entry)),
        key=lambda entry: (-(entry.updated_at.timestamp() if entry.updated_at else 0.0), entry.title.lower()),
    )


def status_counts(entries: Iterable[AnimeEntry]) -> dict[str, int]:
    """Number of entries per list status. Watching includes rewatches, as on MyAnimeList."""
    counts = dict.fromkeys(LIST_STATUSES, 0)
    total = 0
    for entry in entries:
        total += 1
        if entry.list_status in counts:
            counts[entry.list_status] += 1
        if entry.list_status == COMPLETED and entry.is_rewatching:
            counts[WATCHING] += 1
    counts["total"] = total
    return counts


def episodes_seen(entry: AnimeEntry) -> int:
    """Episodes seen of an anime, rewatches included."""
    return entry.episodes_watched + entry.times_rewatched * entry.num_episodes


_episodes_seen = episodes_seen


def days_watched(user: UserInfo, entries: Iterable[AnimeEntry]) -> float:
    """Days spent watching, as on the profile; computed from the list if MyAnimeList omits it."""
    for key in ("num_days_watched", "num_days"):
        if key in user.statistics:
            return round(user.statistics[key], 2)
    minutes = sum(_episodes_seen(entry) * entry.minutes for entry in entries)
    return round(minutes / 1440, 2)


def episodes_watched(user: UserInfo, entries: Iterable[AnimeEntry]) -> int:
    """Episodes watched, as on the profile; computed from the list if MyAnimeList omits it."""
    if "num_episodes" in user.statistics:
        return int(user.statistics["num_episodes"])
    return sum(_episodes_seen(entry) for entry in entries)


def mean_score(user: UserInfo, entries: Iterable[AnimeEntry]) -> float | None:
    """Mean of the scores given, as on the profile; computed from the list if MyAnimeList omits it."""
    if "mean_score" in user.statistics:
        return round(user.statistics["mean_score"], 2)
    scores = [entry.score for entry in entries if entry.score > 0]
    return round(sum(scores) / len(scores), 2) if scores else None


def card_item(entry: AnimeEntry, prefer_english: bool) -> dict[str, Any]:
    """Compact description of an entry for sensor attributes and the dashboard card."""
    next_airing = entry.next_airing
    return {
        "id": entry.id,
        "title": entry.display_title(prefer_english),
        "picture": entry.picture,
        "url": entry.url,
        "status": entry.list_status,
        "rewatching": entry.is_rewatching,
        "airing": entry.airing_status,
        "media_type": entry.media_type,
        "watched": entry.episodes_watched,
        "total": entry.total_episodes,
        "aired": entry.aired_episodes,
        "behind": entry.behind,
        "score": entry.score or None,
        "next_episode": next_airing.episode if next_airing else None,
        "next_airing": next_airing.airing_at.isoformat() if next_airing else None,
        "streaming": [{"site": site, "url": url} for site, url in entry.streaming[:2]],
        "updated_at": entry.updated_at.isoformat() if entry.updated_at else None,
    }


# ---- Your taste ----

# With fewer anime that have a score of yours, nothing is said about your taste.
TASTE_MIN_SCORED = 10
# Every genre counts as if this many more anime in it had your usual score, so a few high scores do not decide.
TASTE_PRIOR = 10
# How much the mean score of others counts next to your genres, and from which difference it stops counting more.
TASTE_MEAN_WEIGHT = 0.3
TASTE_MEAN_CAP = 1.5
# A genre is named as a reason with at least this many scores, and when it is clearly above your usual score.
TASTE_WHY_MIN_COUNT = 3
TASTE_WHY_MIN_WEIGHT = 0.05
TASTE_WHY_MAX = 2


@dataclass(frozen=True, slots=True)
class GenreTaste:
    """What you gave the anime of one genre."""

    count: int
    mean: float
    # How far above (or below) your usual score, pulled towards 0 when there are only a few.
    weight: float


@dataclass(frozen=True, slots=True)
class Taste:
    """The genres you give high and low scores, from the scores on your list."""

    count: int
    mean: float
    # The average that others gave the anime you scored.
    others_mean: float | None
    genres: Mapping[str, GenreTaste]

    def match(self, genres: Iterable[str], mean: float | None) -> float | None:
        """How well an anime fits: 0 is what you usually watch, higher is better. None without genres."""
        names = tuple(genres)
        if not names:
            return None
        value = sum(self.genres[name].weight for name in names if name in self.genres)
        if mean and self.others_mean:
            difference = max(-TASTE_MEAN_CAP, min(TASTE_MEAN_CAP, mean - self.others_mean))
            value += TASTE_MEAN_WEIGHT * difference
        return round(value, 3)

    def why(self, genres: Iterable[str]) -> list[str]:
        """The genres that make it fit, the strongest first."""
        liked = [
            name
            for name in genres
            if (known := self.genres.get(name)) is not None
            and known.count >= TASTE_WHY_MIN_COUNT
            and known.weight >= TASTE_WHY_MIN_WEIGHT
        ]
        return sorted(liked, key=lambda name: -self.genres[name].weight)[:TASTE_WHY_MAX]

    def as_dict(self) -> dict[str, Any]:
        """For the card, which shows it behind the reason."""
        return {
            "count": self.count,
            "mean": round(self.mean, 2),
            "genres": {
                name: {"count": genre.count, "mean": round(genre.mean, 2)} for name, genre in self.genres.items()
            },
        }


def taste_of(entries: Iterable[AnimeEntry]) -> Taste | None:
    """Your taste, from the anime you gave a score; None when there are too few."""
    scored = [entry for entry in entries if entry.on_list and entry.score > 0 and entry.genres]
    if len(scored) < TASTE_MIN_SCORED:
        return None
    mean = sum(entry.score for entry in scored) / len(scored)
    scores: dict[str, list[int]] = {}
    for entry in scored:
        for name in entry.genres:
            scores.setdefault(name, []).append(entry.score)
    others = [entry.mean for entry in scored if entry.mean]
    return Taste(
        count=len(scored),
        mean=mean,
        others_mean=sum(others) / len(others) if others else None,
        genres={
            name: GenreTaste(
                count=len(given),
                mean=sum(given) / len(given),
                weight=sum(score - mean for score in given) / (len(given) + TASTE_PRIOR),
            )
            for name, given in sorted(scores.items())
        },
    )


def _taste_fields(genres: tuple[str, ...], mean: float | None, taste: Taste | None) -> dict[str, Any]:
    return {
        "genres": list(genres),
        "match": taste.match(genres, mean) if taste is not None else None,
        "why": taste.why(genres) if taste is not None else [],
    }


def list_item(entry: AnimeEntry, prefer_english: bool, taste: Taste | None = None) -> dict[str, Any]:
    """An entry with what the card filters and sorts My list by."""
    item = card_item(entry, prefer_english)
    item.update(
        {
            "mean": entry.mean,
            "season": entry.season,
            "minutes": entry.episode_minutes,
            **_taste_fields(entry.genres, entry.mean, taste),
        }
    )
    return item


def search_item(entry: AnimeEntry, prefer_english: bool) -> dict[str, Any]:
    """An anime found by a search or suggested by MyAnimeList; status is None when it is not on your list."""
    item = card_item(entry, prefer_english)
    item.update(
        {
            "status": entry.list_status if entry.on_list else None,
            "score": (entry.score or None) if entry.on_list else None,
            "mean": entry.mean,
            "season": entry.season,
            "genres": list(entry.genres),
            "total": entry.num_episodes or None,
            "picture": entry.picture_large or entry.picture,
        }
    )
    return item


def upcoming_item(entry: AnimeEntry, airing: Airing, prefer_english: bool) -> dict[str, Any]:
    """Compact description of one broadcast for sensor attributes and the dashboard card."""
    return {
        "id": entry.id,
        "title": entry.display_title(prefer_english),
        "episode": airing.episode,
        "airing_at": airing.airing_at.isoformat(),
        "minutes": entry.minutes,
        "picture": entry.picture,
        "url": entry.url,
        "status": entry.list_status,
        "premiere": airing.episode == 1,
    }


def progress_update(entry: AnimeEntry, count: int, today: str) -> dict[str, Any]:
    """The list-status fields to send to MyAnimeList after watching count more episodes.

    Planned, paused or dropped anime move to watching. Reaching the last episode (as
    MyAnimeList counts them) marks the anime as completed, or ends a rewatch. Start and
    finish dates are filled in when empty. A negative count takes episodes back; a
    completed anime then moves back to watching.
    """
    total = entry.num_episodes or None
    watched = max(0, entry.episodes_watched + count)
    if total:
        watched = min(watched, total)
    update: dict[str, Any] = {"num_watched_episodes": watched}
    if total and watched >= total and count > 0:
        if entry.is_rewatching:
            update["is_rewatching"] = False
            update["num_times_rewatched"] = entry.times_rewatched + 1
        if entry.list_status != COMPLETED or entry.is_rewatching:
            update["status"] = COMPLETED
        if not entry.finish_date:
            update["finish_date"] = today
    elif entry.list_status != WATCHING and not (entry.list_status == COMPLETED and entry.is_rewatching):
        if count > 0 or entry.list_status == COMPLETED:
            update["status"] = WATCHING
    if update.get("status") in (WATCHING, COMPLETED) and not entry.start_date:
        update["start_date"] = today
    return update


# ---- The Watched button in the new-episode push ----

WATCHED_ACTION_PREFIX = "ANIME_TRACKER_WATCHED"


def watched_action(entry_id: str, anime_id: int, episode: int) -> str:
    """The id of the Watched button in a push. It names the account, the anime and the episode it marks."""
    return f"{WATCHED_ACTION_PREFIX}_{entry_id}_{anime_id}_{episode}"


def parse_watched_action(action: Any) -> tuple[str, int, int] | None:
    """(config entry id, anime id, episode) of a Watched button; None for any other action."""
    prefix = f"{WATCHED_ACTION_PREFIX}_"
    if not isinstance(action, str) or not action.startswith(prefix):
        return None
    parts = action[len(prefix) :].rsplit("_", 2)
    if len(parts) != 3 or not parts[0]:
        return None
    try:
        anime_id, episode = int(parts[1]), int(parts[2])
    except ValueError:
        return None
    if anime_id < 1 or episode < 1:
        return None
    return parts[0], anime_id, episode


def next_to_watch(entry: AnimeEntry) -> int | None:
    """The first episode not watched yet, which a Watched button marks; None when there is none left."""
    episode = entry.episodes_watched + 1
    if entry.num_episodes and episode > entry.num_episodes:
        return None
    return episode


def watched_button_update(entry: AnimeEntry, episode: int, today: str) -> dict[str, Any] | None:
    """The list-status fields for a pressed Watched button.

    None when that episode is no longer the next one: it was marked already (a second
    press, or the card), or the progress changed since the push was sent.
    """
    if entry.episodes_watched != episode - 1:
        return None
    return progress_update(entry, 1, today)


# ---- Manga ----


@dataclass(slots=True)
class MangaEntry:
    """A manga (or light novel, manhwa, ...) on the user's list, or looked up by ID."""

    id: int
    title: str
    title_en: str | None = None
    picture: str | None = None
    media_type: str | None = None
    publishing_status: str | None = None
    num_chapters: int = 0
    num_volumes: int = 0
    mean: float | None = None
    genres: tuple[str, ...] = ()
    on_list: bool = True
    list_status: str = PLAN_TO_READ
    score: int = 0
    chapters_read: int = 0
    volumes_read: int = 0
    is_rereading: bool = False
    times_reread: int = 0
    updated_at: datetime | None = None
    start_date: str | None = None
    finish_date: str | None = None

    @property
    def url(self) -> str:
        """Link to the manga on MyAnimeList."""
        return MANGA_URL.format(self.id)

    @property
    def in_reading(self) -> bool:
        """Whether MyAnimeList shows it under Reading (which includes rereads)."""
        return self.list_status == READING or (self.list_status == COMPLETED and self.is_rereading)

    def display_title(self, prefer_english: bool) -> str:
        """The title to show: the English one when asked for and known."""
        if prefer_english and self.title_en:
            return self.title_en
        return self.title


def parse_manga_item(raw: Mapping[str, Any]) -> MangaEntry | None:
    """Parse one item of a user's manga list, or a manga from GET /manga/{id} given as {"node": manga}."""
    node = raw.get("node")
    if not isinstance(node, Mapping):
        return None
    manga_id = node.get("id")
    if not isinstance(manga_id, int) or isinstance(manga_id, bool) or manga_id <= 0:
        return None
    list_status = _mapping(raw.get("list_status") or node.get("my_list_status"))
    picture = _mapping(node.get("main_picture"))
    alternative = _mapping(node.get("alternative_titles"))
    return MangaEntry(
        id=manga_id,
        title=str(node.get("title") or f"#{manga_id}"),
        title_en=_text(alternative.get("en")),
        picture=_text(picture.get("medium")) or _text(picture.get("large")),
        media_type=_text(node.get("media_type")),
        publishing_status=_text(node.get("status")),
        num_chapters=_int(node.get("num_chapters")),
        num_volumes=_int(node.get("num_volumes")),
        mean=_float(node.get("mean")),
        genres=_genres(node.get("genres")),
        on_list=bool(list_status),
        list_status=_text(list_status.get("status")) or PLAN_TO_READ,
        score=_int(list_status.get("score")),
        chapters_read=_int(list_status.get("num_chapters_read")),
        volumes_read=_int(list_status.get("num_volumes_read")),
        is_rereading=list_status.get("is_rereading") is True,
        times_reread=_int(list_status.get("num_times_reread")),
        updated_at=parse_datetime(list_status.get("updated_at")),
        start_date=_text(list_status.get("start_date")),
        finish_date=_text(list_status.get("finish_date")),
    )


def apply_manga_list_status(entry: MangaEntry, raw: Mapping[str, Any]) -> None:
    """Update a manga in place with the list status MyAnimeList returned after a change."""
    entry.on_list = True
    if _text(raw.get("status")):
        entry.list_status = raw["status"]
    if "score" in raw:
        entry.score = _int(raw.get("score"))
    if "num_chapters_read" in raw:
        entry.chapters_read = _int(raw.get("num_chapters_read"))
    if "num_volumes_read" in raw:
        entry.volumes_read = _int(raw.get("num_volumes_read"))
    if "is_rereading" in raw:
        entry.is_rereading = raw.get("is_rereading") is True
    if "num_times_reread" in raw:
        entry.times_reread = _int(raw.get("num_times_reread"))
    updated = parse_datetime(raw.get("updated_at"))
    if updated is not None:
        entry.updated_at = updated
    if _text(raw.get("start_date")):
        entry.start_date = raw["start_date"]
    if _text(raw.get("finish_date")):
        entry.finish_date = raw["finish_date"]


def reading_sorted(entries: Iterable[MangaEntry]) -> list[MangaEntry]:
    """What you are reading, the most recently updated first."""
    reading = [entry for entry in entries if entry.in_reading]
    return sorted(
        reading,
        key=lambda entry: (-(entry.updated_at.timestamp() if entry.updated_at else 0.0), entry.title.lower()),
    )


def manga_status_counts(entries: Iterable[MangaEntry]) -> dict[str, int]:
    """Number of manga per list status. Reading includes rereads, as on MyAnimeList."""
    counts = dict.fromkeys(MANGA_STATUSES, 0)
    total = 0
    for entry in entries:
        total += 1
        if entry.list_status in counts:
            counts[entry.list_status] += 1
        if entry.list_status == COMPLETED and entry.is_rereading:
            counts[READING] += 1
    counts["total"] = total
    return counts


def manga_card_item(entry: MangaEntry, prefer_english: bool) -> dict[str, Any]:
    """Compact description of a manga for sensor attributes and the dashboard card."""
    return {
        "id": entry.id,
        "title": entry.display_title(prefer_english),
        "picture": entry.picture,
        "url": entry.url,
        "status": entry.list_status,
        "rereading": entry.is_rereading,
        "publishing": entry.publishing_status,
        "media_type": entry.media_type,
        "chapters": entry.chapters_read,
        "total_chapters": entry.num_chapters or None,
        "volumes": entry.volumes_read,
        "total_volumes": entry.num_volumes or None,
        "score": entry.score or None,
        "updated_at": entry.updated_at.isoformat() if entry.updated_at else None,
    }


def manga_list_item(entry: MangaEntry, prefer_english: bool) -> dict[str, Any]:
    """A manga with what the card filters and sorts My list by."""
    return {**manga_card_item(entry, prefer_english), "mean": entry.mean, "genres": list(entry.genres)}


def manga_search_item(entry: MangaEntry, prefer_english: bool) -> dict[str, Any]:
    """A manga found by a search; status is None when it is not on your list."""
    item = manga_card_item(entry, prefer_english)
    item.update(
        {
            "status": entry.list_status if entry.on_list else None,
            "score": (entry.score or None) if entry.on_list else None,
            "mean": entry.mean,
        }
    )
    return item


def chapters_seen(entry: MangaEntry) -> int:
    """Chapters read of a manga, rereads included."""
    return entry.chapters_read + entry.times_reread * entry.num_chapters


def chapter_update(entry: MangaEntry, count: int, today: str) -> dict[str, Any]:
    """The list-status fields to send to MyAnimeList after reading count more chapters.

    Works like progress_update for anime: planned, paused or dropped manga move to reading,
    the last chapter marks it as completed (with all volumes read) or ends a reread, and a
    negative count takes chapters back.
    """
    total = entry.num_chapters or None
    read = max(0, entry.chapters_read + count)
    if total:
        read = min(read, total)
    update: dict[str, Any] = {"num_chapters_read": read}
    if total and read >= total and count > 0:
        if entry.num_volumes and entry.volumes_read < entry.num_volumes:
            update["num_volumes_read"] = entry.num_volumes
        if entry.is_rereading:
            update["is_rereading"] = False
            update["num_times_reread"] = entry.times_reread + 1
        if entry.list_status != COMPLETED or entry.is_rereading:
            update["status"] = COMPLETED
        if not entry.finish_date:
            update["finish_date"] = today
    elif entry.list_status != READING and not (entry.list_status == COMPLETED and entry.is_rereading):
        if count > 0 or entry.list_status == COMPLETED:
            update["status"] = READING
    if update.get("status") in (READING, COMPLETED) and not entry.start_date:
        update["start_date"] = today
    return update


# ---- This season ----


def season_of(day: date) -> tuple[int, str]:
    """The anime season a day falls in: winter is January to March, and so on."""
    return day.year, SEASONS[(day.month - 1) // 3]


def season_items(
    season_entries: Iterable[AnimeEntry],
    on_list: Mapping[int, AnimeEntry],
    year: int,
    season: str,
    prefer_english: bool,
    limit: int,
    taste: Taste | None = None,
    extra: int = 0,
) -> list[dict[str, Any]]:
    """The anime that start this season, most popular first (the order MyAnimeList gives).

    Only new anime: series that continue from an earlier season are left out. Anime on your
    list are always included, the others up to limit. Of the less popular ones, the extra ones
    that fit your taste best are there too.
    """
    label = f"{season} {year}"
    found = [
        entry
        for entry in season_entries
        if entry.season == label and (entry.media_type or "tv") in SEASON_MEDIA_TYPES
    ]
    others = [entry for entry in found if entry.id not in on_list]
    keep = {entry.id for entry in others[:limit]}
    if taste is not None and extra > 0:
        fits = [(taste.match(entry.genres, entry.mean) or 0, entry.id) for entry in others[limit:]]
        keep.update(anime_id for match, anime_id in sorted(fits, reverse=True)[:extra] if match > 0)
    items: list[dict[str, Any]] = []
    for entry in found:
        mine = on_list.get(entry.id)
        if mine is None and entry.id not in keep:
            continue
        items.append(
            {
                "id": entry.id,
                "title": entry.display_title(prefer_english),
                "picture": entry.picture,
                "url": entry.url,
                "media_type": entry.media_type,
                "episodes": entry.num_episodes or None,
                "mean": entry.mean,
                "airing": entry.airing_status,
                "status": mine.list_status if mine else None,
                "watched": mine.episodes_watched if mine else None,
                "rewatching": mine.is_rewatching if mine else False,
                "score": (mine.score or None) if mine else None,
                **_taste_fields(entry.genres, entry.mean, taste),
            }
        )
    return items


def seasons_ahead(year: int, season: str, count: int) -> list[tuple[int, str]]:
    """This season and the ones after it: count seasons in all."""
    index = SEASONS.index(season)
    result: list[tuple[int, str]] = []
    for step in range(count):
        offset = index + step
        result.append((year + offset // len(SEASONS), SEASONS[offset % len(SEASONS)]))
    return result


# ---- New seasons of anime you watched (from AniList) ----

ANILIST_STATUS = {
    "NOT_YET_RELEASED": NOT_YET_AIRED,
    "RELEASING": CURRENTLY_AIRING,
    "FINISHED": FINISHED_AIRING,
}
ANILIST_FORMAT = {"TV": "tv", "TV_SHORT": "tv", "ONA": "ona", "OVA": "ova", "MOVIE": "movie", "SPECIAL": "special"}


@dataclass(frozen=True, slots=True)
class UpcomingAnime:
    """An anime of this or a coming season, as AniList lists it, with the anime it continues."""

    id: int  # MyAnimeList id
    title: str
    title_en: str | None = None
    picture: str | None = None
    media_type: str | None = None
    airing_status: str | None = None
    start: date | None = None
    season: str | None = None  # "spring 2027"
    episodes: int | None = None
    prequels: tuple[int, ...] = ()

    @property
    def url(self) -> str:
        """Link to the anime on MyAnimeList."""
        return ANIME_URL.format(self.id)

    def display_title(self, prefer_english: bool) -> str:
        """The title to show: the English one when asked for and known."""
        if prefer_english and self.title_en:
            return self.title_en
        return self.title


def parse_anilist_upcoming(raw: Mapping[str, Any]) -> UpcomingAnime | None:
    """Parse one Media object of an AniList season query. None without a MyAnimeList id."""
    mal_id = raw.get("idMal")
    if not isinstance(mal_id, int) or isinstance(mal_id, bool) or mal_id <= 0:
        return None
    title = _mapping(raw.get("title"))
    start_raw = _mapping(raw.get("startDate"))
    start: date | None = None
    try:
        if start_raw.get("year") and start_raw.get("month") and start_raw.get("day"):
            start = date(_int(start_raw["year"]), _int(start_raw["month"]), _int(start_raw["day"]))
    except ValueError:
        start = None
    season = raw.get("season")
    year = raw.get("seasonYear")
    season_label = f"{season.lower()} {year}" if isinstance(season, str) and isinstance(year, int) else None
    prequels: list[int] = []
    for edge in _mapping(raw.get("relations")).get("edges") or []:
        if not isinstance(edge, Mapping) or edge.get("relationType") != "PREQUEL":
            continue
        node = _mapping(edge.get("node"))
        prequel = node.get("idMal")
        if node.get("type", "ANIME") == "ANIME" and isinstance(prequel, int) and not isinstance(prequel, bool) and prequel > 0:
            prequels.append(prequel)
    episodes = _int(raw.get("episodes")) or None
    return UpcomingAnime(
        id=mal_id,
        title=_text(title.get("romaji")) or _text(title.get("english")) or f"#{mal_id}",
        title_en=_text(title.get("english")),
        picture=secure_url(_mapping(raw.get("coverImage")).get("large")),
        media_type=ANILIST_FORMAT.get(str(raw.get("format") or "")),
        airing_status=ANILIST_STATUS.get(str(raw.get("status") or "")),
        start=start,
        season=season_label,
        episodes=episodes,
        prequels=tuple(dict.fromkeys(prequels)),
    )


@dataclass(frozen=True, slots=True)
class NewSeason:
    """A coming or new season of an anime you completed or are watching."""

    anime: UpcomingAnime
    prequel: AnimeEntry
    mine: AnimeEntry | None = None


def _followed(entry: AnimeEntry) -> bool:
    return entry.list_status == COMPLETED or entry.in_watching


def find_new_seasons(upcoming: Iterable[UpcomingAnime], entries: Mapping[int, AnimeEntry]) -> list[NewSeason]:
    """New seasons of anime you completed or are watching, that you are not watching yet.

    A season that is on your list as Plan to watch is still shown (with that status); one
    you are watching, completed or dropped is left out. The first start date comes first.
    """
    found: dict[int, NewSeason] = {}
    for anime in upcoming:
        if anime.id in found:
            continue
        mine = entries.get(anime.id)
        if mine is not None and mine.list_status != PLAN_TO_WATCH:
            continue
        prequel = next(
            (entries[pid] for pid in anime.prequels if pid in entries and _followed(entries[pid])), None
        )
        if prequel is None:
            continue
        found[anime.id] = NewSeason(anime, prequel, mine)
    return sorted(
        found.values(),
        key=lambda item: (item.anime.start or date.max, item.anime.title.lower()),
    )


def new_season_item(item: NewSeason, prefer_english: bool) -> dict[str, Any]:
    """Compact description of a new season for sensor attributes and the dashboard card."""
    anime = item.anime
    return {
        "id": anime.id,
        "title": anime.display_title(prefer_english),
        "picture": anime.picture,
        "url": anime.url,
        "media_type": anime.media_type,
        "airing": anime.airing_status,
        "start": anime.start.isoformat() if anime.start else None,
        "season": anime.season,
        "episodes": anime.episodes,
        "prequel_id": item.prequel.id,
        "prequel_title": item.prequel.display_title(prefer_english),
        "status": item.mine.list_status if item.mine else None,
        "watched": item.mine.episodes_watched if item.mine else None,
        "rewatching": False,
        "score": (item.mine.score or None) if item.mine else None,
    }


def _day_text(day: date, today: date) -> str:
    text = f"{day:%b} {day.day}"
    return text if day.year == today.year else f"{text}, {day.year}"


def new_season_text(item: NewSeason, prefer_english: bool, today: date) -> str:
    """One sentence about a new season, for a push message. English, like the other pushes."""
    anime = item.anime
    title = anime.display_title(prefer_english)
    if anime.start is not None and anime.start > today:
        when = f"starts {_day_text(anime.start, today)}"
    elif anime.airing_status == CURRENTLY_AIRING:
        when = "is airing now"
    elif anime.airing_status == FINISHED_AIRING:
        when = "is out"
    elif anime.season:
        when = f"is coming in {anime.season.title()}"
    else:
        when = "is coming"
    return f"{title} {when}. You watched {item.prequel.display_title(prefer_english)}."


def new_seasons_text(items: list[NewSeason], prefer_english: bool) -> str:
    """One message about several new seasons."""
    titles = [item.anime.display_title(prefer_english) for item in items]
    shown = ", ".join(titles[:4])
    if len(titles) > 4:
        shown += f" and {len(titles) - 4} more"
    return f"{len(titles)} new seasons of anime you watched: {shown}."


# ---- Buttons in push messages ----

PLAN_ACTION_PREFIX = "ANIME_TRACKER_PLAN"


def plan_action(entry_id: str, anime_id: int) -> str:
    """The id of the Plan to watch button in a new-season push."""
    return f"{PLAN_ACTION_PREFIX}_{entry_id}_{anime_id}"


def parse_plan_action(action: Any) -> tuple[str, int] | None:
    """(config entry id, anime id) of a Plan to watch button; None for any other action."""
    prefix = f"{PLAN_ACTION_PREFIX}_"
    if not isinstance(action, str) or not action.startswith(prefix):
        return None
    parts = action[len(prefix) :].rsplit("_", 1)
    if len(parts) != 2 or not parts[0]:
        return None
    try:
        anime_id = int(parts[1])
    except ValueError:
        return None
    return (parts[0], anime_id) if anime_id > 0 else None


# ---- The weekly overview ----


def week_snapshot(entries: Iterable[AnimeEntry], manga: Iterable[MangaEntry] | None, since: date) -> dict[str, Any]:
    """What has been seen and read so far; the overview of next week counts from here. Stored as JSON."""
    return {
        "since": since.isoformat(),
        "anime": {str(entry.id): episodes_seen(entry) for entry in entries},
        "manga": {str(entry.id): chapters_seen(entry) for entry in manga or ()},
    }


def anime_deltas(snapshot: Mapping[str, Any], entries: Iterable[AnimeEntry]) -> dict[int, int]:
    """Episodes seen per anime since the snapshot, rewatches included.

    An anime that was not on the list at the snapshot only counts when it was started since
    then, so adding an old series you finished long ago does not count as watched now.
    """
    since = str(snapshot.get("since") or "")
    seen_before = _mapping(snapshot.get("anime"))
    found: dict[int, int] = {}
    for entry in entries:
        before = seen_before.get(str(entry.id))
        if before is None and not (entry.start_date and since and entry.start_date >= since):
            continue
        delta = episodes_seen(entry) - _int(before)
        if delta > 0:
            found[entry.id] = delta
    return found


def manga_deltas(snapshot: Mapping[str, Any], manga: Iterable[MangaEntry]) -> dict[int, int]:
    """Chapters read per manga since the snapshot, rereads included; the same rule as anime_deltas."""
    since = str(snapshot.get("since") or "")
    read_before = _mapping(snapshot.get("manga"))
    found: dict[int, int] = {}
    for book in manga:
        before = read_before.get(str(book.id))
        if before is None and not (book.start_date and since and book.start_date >= since):
            continue
        delta = chapters_seen(book) - _int(before)
        if delta > 0:
            found[book.id] = delta
    return found


@dataclass(slots=True)
class WeekSummary:
    """What was watched and read since the snapshot."""

    episodes: int = 0
    minutes: int = 0
    chapters: int = 0
    top: list[tuple[str, int]] = field(default_factory=list)


def week_summary(
    snapshot: Mapping[str, Any],
    entries: Iterable[AnimeEntry],
    manga: Iterable[MangaEntry] | None,
    prefer_english: bool,
) -> WeekSummary:
    """Episodes (with the time they take) and chapters since the snapshot.

    An anime or manga that was not on the list at the snapshot only counts when it was started
    since then, so adding an old series you finished long ago does not count as this week.
    """
    entries = list(entries)
    by_id = {entry.id: entry for entry in entries}
    summary = WeekSummary()
    per_anime: list[tuple[str, int]] = []
    for anime_id, delta in anime_deltas(snapshot, entries).items():
        entry = by_id[anime_id]
        summary.episodes += delta
        summary.minutes += delta * entry.minutes
        per_anime.append((entry.display_title(prefer_english), delta))
    summary.chapters = sum(manga_deltas(snapshot, manga or ()).values())
    per_anime.sort(key=lambda item: (-item[1], item[0].lower()))
    summary.top = per_anime[:3]
    return summary


def week_message(summary: WeekSummary, since: date, today: date) -> dict[str, str] | None:
    """The push message of the weekly overview; None when nothing was watched or read."""
    if summary.episodes <= 0 and summary.chapters <= 0:
        return None
    parts: list[str] = []
    if summary.episodes > 0:
        duration = f"{summary.minutes} min" if summary.minutes < 60 else f"{summary.minutes / 60:.1f} hours"
        episodes = f"{summary.episodes} episode{'s' if summary.episodes != 1 else ''}"
        if len(summary.top) == 1:
            parts.append(f"{episodes} of {summary.top[0][0]} watched ({duration}).")
        else:
            parts.append(f"{episodes} watched ({duration}).")
            parts.append("Most: " + ", ".join(f"{title} ({count})" for title, count in summary.top) + ".")
    if summary.chapters > 0:
        parts.append(f"{summary.chapters} manga chapter{'s' if summary.chapters != 1 else ''} read.")
    title = "Your anime week" if (today - since).days <= 8 else f"Your anime since {_day_text(since, today)}"
    return {"title": title, "message": " ".join(parts)}


def _duration(minutes: int) -> str:
    """A watch time for a push message: minutes, hours or days."""
    if minutes < 60:
        return f"{minutes} min"
    hours = minutes / 60
    if hours < 48:
        return f"{hours:.1f} hours" if hours < 10 else f"{round(hours)} hours"
    return f"{minutes / 1440:.1f} days"


# ---- The first episode of something on Plan to watch ----


def has_started(entry: AnimeEntry) -> bool | None:
    """Whether the first episode is out; None when that is not known."""
    if entry.aired_episodes is not None:
        return entry.aired_episodes >= 1
    if entry.airing_status in (CURRENTLY_AIRING, FINISHED_AIRING):
        return True
    if entry.airing_status == NOT_YET_AIRED:
        return False
    return None


def premiere_text(entry: AnimeEntry, prefer_english: bool) -> str:
    """The push text when something on Plan to watch has started. English, like the other pushes."""
    title = entry.display_title(prefer_english)
    aired = entry.aired_episodes or 1
    out = "episode 1 is out" if aired <= 1 else f"{aired} episodes are out"
    text = f"{title} has started: {out}."
    if entry.streaming:
        text += f" Watch it on {entry.streaming[0][0]}."
    return text


# ---- The year overview ----

# A snapshot taken this many days into the year still counts the whole year exactly.
YEAR_EXACT_DAYS = 7
YEAR_TOP = 3


def parse_day(value: str | None) -> date | None:
    """A date from a list; MyAnimeList may give only a year, or a year and a month."""
    if not value:
        return None
    parts = str(value).split("-")
    try:
        year = int(parts[0])
        month = int(parts[1]) if len(parts) > 1 else 1
        day = int(parts[2]) if len(parts) > 2 else 1
        return date(year, month, day)
    except (ValueError, IndexError):
        return None


def _share_in_year(count: int, start: date, end: date, year: int) -> int:
    """The part of count that falls in the year, spread evenly from start to end (both days included)."""
    if end < start:
        start, end = end, start
    overlap = (min(end, date(year, 12, 31)) - max(start, date(year, 1, 1))).days + 1
    if overlap <= 0:
        return 0
    return round(count * overlap / ((end - start).days + 1))


def _estimate_in_year(
    progress: int, start_text: str | None, finish_text: str | None, updated_at: datetime | None, year: int
) -> int:
    """How much of the progress on the list was made in the year, judged by its start and finish dates.

    Spread evenly from the start date to the finish date (or the last change). Without a start
    date only something finished in the year counts, as a whole. Rewatches are left out.
    """
    if progress <= 0:
        return 0
    finish = parse_day(finish_text)
    end = finish or (updated_at.date() if updated_at else None)
    if end is None:
        return 0
    start = parse_day(start_text)
    if start is None:
        return progress if finish is not None and finish.year == year else 0
    return _share_in_year(progress, start, end, year)


def year_is_exact(snapshot: Mapping[str, Any] | None, year: int) -> bool:
    """Whether a snapshot was taken early enough in the year to count it exactly."""
    since = parse_day(str(snapshot.get("since") or "")) if snapshot else None
    return since is not None and since.year == year and since.timetuple().tm_yday <= YEAR_EXACT_DAYS


def year_summary(
    year: int,
    snapshot: Mapping[str, Any] | None,
    entries: Iterable[AnimeEntry],
    manga: Iterable[MangaEntry] | None,
    prefer_english: bool,
) -> dict[str, Any]:
    """What you watched and read in a year. Stored as JSON, and shown by the card.

    With a snapshot from the first days of the year the counts are exact. Otherwise (the year
    the integration was added) they are estimated from the start and finish dates on your list.
    """
    entries = list(entries)
    books = list(manga) if manga is not None else None
    exact = year_is_exact(snapshot, year)
    if exact and snapshot is not None:
        episodes_by = anime_deltas(snapshot, entries)
        chapters_by = manga_deltas(snapshot, books or ())
    else:
        episodes_by = {}
        for entry in entries:
            count = _estimate_in_year(
                entry.episodes_watched, entry.start_date, entry.finish_date, entry.updated_at, year
            )
            if count > 0:
                episodes_by[entry.id] = count
        chapters_by = {}
        for book in books or ():
            count = _estimate_in_year(book.chapters_read, book.start_date, book.finish_date, book.updated_at, year)
            if count > 0:
                chapters_by[book.id] = count
    by_id = {entry.id: entry for entry in entries}
    prefix = f"{year}-"

    def finished(item: AnimeEntry | MangaEntry) -> bool:
        return item.list_status == COMPLETED and ((item.finish_date or "") + "-").startswith(prefix)

    def describe(entry: AnimeEntry, **extra: Any) -> dict[str, Any]:
        return {
            "id": entry.id,
            "title": entry.display_title(prefer_english),
            "picture": entry.picture_large or entry.picture,
            "url": entry.url,
            **extra,
        }

    completed = [entry for entry in entries if finished(entry)]
    watched = sorted(
        ((by_id[anime_id], count) for anime_id, count in episodes_by.items()),
        key=lambda pair: (-pair[1], pair[0].title.lower()),
    )
    rated = sorted(
        (entry for entry in completed if entry.score > 0), key=lambda entry: (-entry.score, entry.title.lower())
    )
    return {
        "year": year,
        "exact": exact,
        "since": str(snapshot.get("since")) if exact and snapshot is not None else f"{year}-01-01",
        "episodes": sum(episodes_by.values()),
        "minutes": sum(count * by_id[anime_id].minutes for anime_id, count in episodes_by.items()),
        "anime": len(episodes_by),
        "completed": len(completed),
        "chapters": None if books is None else sum(chapters_by.values()),
        "manga_completed": None if books is None else sum(1 for book in books if finished(book)),
        "most_watched": [describe(entry, episodes=count) for entry, count in watched[:YEAR_TOP]],
        "top_rated": [describe(entry, score=entry.score) for entry in rated[:YEAR_TOP]],
    }


def year_message(summary: Mapping[str, Any]) -> dict[str, str] | None:
    """The push message of the year overview; None when nothing was watched, read or completed."""
    episodes = _int(summary.get("episodes"))
    completed = _int(summary.get("completed"))
    chapters = _int(summary.get("chapters"))
    manga_completed = _int(summary.get("manga_completed"))
    if not (episodes or completed or chapters or manga_completed):
        return None
    parts: list[str] = []
    if episodes:
        about = "" if summary.get("exact") else "About "
        plural = "s" if episodes != 1 else ""
        parts.append(f"{about}{episodes} episode{plural} watched ({_duration(_int(summary.get('minutes')))}).")
    if completed:
        parts.append(f"{completed} anime completed.")
    most = [item for item in summary.get("most_watched") or () if isinstance(item, Mapping)]
    if most:
        names = ", ".join(f"{item.get('title')} ({item.get('episodes')})" for item in most)
        parts.append(f"Most watched: {names}.")
    rated = [item for item in summary.get("top_rated") or () if isinstance(item, Mapping)]
    if rated:
        parts.append("Top rated: " + ", ".join(f"{item.get('title')} ({item.get('score')})" for item in rated) + ".")
    reading: list[str] = []
    if chapters:
        reading.append(f"{chapters} manga chapter{'s' if chapters != 1 else ''} read")
    if manga_completed:
        reading.append(f"{manga_completed} manga completed")
    if reading:
        text = " and ".join(reading)
        parts.append(text[0].upper() + text[1:] + ".")
    return {"title": f"Your {summary.get('year')} in anime", "message": " ".join(parts)}


# ---- Catching up ----

# Shown from this many episodes behind.
CATCH_UP_MIN = 5
# The recent pace needs at least this many days of weekly overviews, and uses at most this many weeks.
PACE_MIN_DAYS = 14
PACE_PERIODS = 8
# A date further away than this is shown as "not at this pace".
CATCH_UP_MAX_DAYS = 20 * 365


def pace_period(snapshot: Mapping[str, Any], entries: Iterable[AnimeEntry], until: date) -> dict[str, Any]:
    """The episodes per anime of one week (from the snapshot until now), kept to work out your pace."""
    return {
        "since": str(snapshot.get("since") or until.isoformat()),
        "until": until.isoformat(),
        "anime": {str(anime_id): count for anime_id, count in anime_deltas(snapshot, entries).items()},
    }


def add_pace_period(periods: Iterable[Any], period: Mapping[str, Any]) -> list[dict[str, Any]]:
    """The kept weeks with a new one added; only the last PACE_PERIODS are kept."""
    kept = [dict(item) for item in periods if isinstance(item, Mapping)]
    kept.append(dict(period))
    return kept[-PACE_PERIODS:]


def recent_pace(periods: Iterable[Any], entry: AnimeEntry) -> float | None:
    """Episodes per week of an anime over the last weeks; None with less than PACE_MIN_DAYS to go by.

    Days before you started the anime do not count.
    """
    started = parse_day(entry.start_date)
    days = 0
    episodes = 0
    for period in list(periods)[-PACE_PERIODS:]:
        if not isinstance(period, Mapping):
            continue
        since, until = parse_day(str(period.get("since") or "")), parse_day(str(period.get("until") or ""))
        if since is None or until is None or until <= since:
            continue
        if started is not None:
            if until <= started:
                continue
            since = max(since, started)
        days += (until - since).days
        episodes += _int(_mapping(period.get("anime")).get(str(entry.id)))
    if days < PACE_MIN_DAYS:
        return None
    return episodes / days * 7


def start_pace(entry: AnimeEntry, today: date) -> float | None:
    """Episodes per week since the start date on your list; None when that is unknown or very recent."""
    started = parse_day(entry.start_date)
    if started is None or entry.episodes_watched <= 0:
        return None
    days = (today - started).days
    if days < PACE_MIN_DAYS:
        return None
    return entry.episodes_watched / days * 7


def catch_up(entry: AnimeEntry, periods: Iterable[Any], today: date) -> dict[str, Any] | None:
    """How far behind you are and, at your pace, when you are caught up; None when hardly behind.

    The pace is that of the last weeks, or else since you started. While an anime airs, a new
    episode a week is taken off the pace.
    """
    behind = entry.behind
    if behind is None or behind < CATCH_UP_MIN:
        return None
    pace = recent_pace(periods, entry)
    source: str | None = "recent"
    if pace is None:
        pace, source = start_pace(entry, today), "since_start"
    if pace is None:
        source = None
    until: str | None = None
    never = False
    if pace is not None:
        net = pace - (1 if entry.airing_status == CURRENTLY_AIRING else 0)
        days = math.ceil(behind / net * 7) if net > 0.05 else None
        if days is None or days > CATCH_UP_MAX_DAYS:
            never = True
        else:
            until = (today + timedelta(days=days)).isoformat()
    return {
        "episodes": behind,
        "minutes": behind * entry.minutes,
        "per_week": None if pace is None else round(pace, 1),
        "source": source,
        "until": until,
        "never": never,
    }
