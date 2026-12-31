"""Clients for the MyAnimeList API and the AniList schedule API."""

from __future__ import annotations

from collections.abc import Awaitable, Callable, Iterable, Mapping
from http import HTTPStatus
import logging
from typing import Any

from aiohttp import ClientError, ClientResponseError, ClientSession, ClientTimeout
from yarl import URL

from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryNotReady

from .const import ANILIST_URL, API_BASE
from .models import (
    AnimeEntry,
    MangaEntry,
    Schedule,
    UpcomingAnime,
    UserInfo,
    parse_anilist_media,
    parse_anilist_upcoming,
    parse_list_item,
    parse_manga_item,
    parse_user,
)

_LOGGER = logging.getLogger(__name__)

TIMEOUT = ClientTimeout(total=30)
MAX_PAGES = 20
PAGE_SIZE = 1000
ANILIST_CHUNK = 50

ANIME_FIELDS = (
    "num_episodes,status,media_type,main_picture,alternative_titles,broadcast,"
    "average_episode_duration,mean,start_season,genres"
)
LIST_FIELDS = (
    "list_status{status,score,num_episodes_watched,is_rewatching,num_times_rewatched,"
    f"updated_at,start_date,finish_date}},{ANIME_FIELDS}"
)
SIMPLE_LIST_FIELDS = f"list_status,{ANIME_FIELDS}"
USER_FIELDS = "anime_statistics,picture"
MANGA_FIELDS = "num_chapters,num_volumes,status,media_type,main_picture,alternative_titles,mean,genres"
MANGA_LIST_FIELDS = (
    "list_status{status,score,num_chapters_read,num_volumes_read,is_rereading,num_times_reread,"
    f"updated_at,start_date,finish_date}},{MANGA_FIELDS}"
)
SIMPLE_MANGA_LIST_FIELDS = f"list_status,{MANGA_FIELDS}"
SEASON_FIELDS = f"{ANIME_FIELDS},num_list_users"
SEASON_LIMIT = 100
SEARCH_LIMIT = 10
SUGGESTION_LIMIT = 20
ANILIST_SEASON_PAGES = 4

ANILIST_QUERY = """
query ($ids: [Int]) {
  Page(page: 1, perPage: 50) {
    media(idMal_in: $ids, type: ANIME) {
      idMal
      episodes
      status
      nextAiringEpisode { airingAt episode }
      airingSchedule(notYetAired: true, perPage: 10) { nodes { airingAt episode } }
      externalLinks { site url type isDisabled }
    }
  }
}
"""


ANILIST_SEASON_QUERY = """
query ($season: MediaSeason, $year: Int, $page: Int) {
  Page(page: $page, perPage: 50) {
    pageInfo { hasNextPage }
    media(season: $season, seasonYear: $year, type: ANIME, isAdult: false,
          format_in: [TV, TV_SHORT, ONA, MOVIE], sort: POPULARITY_DESC) {
      idMal
      title { romaji english }
      format
      status
      episodes
      season
      seasonYear
      startDate { year month day }
      coverImage { large }
      relations { edges { relationType node { idMal type } } }
    }
  }
}
"""


class MyAnimeListError(Exception):
    """Something went wrong talking to MyAnimeList."""


class MyAnimeListAuthError(MyAnimeListError):
    """The login is no longer valid."""


class MyAnimeListConnectionError(MyAnimeListError):
    """MyAnimeList could not be reached, or answered with a server error."""


class MyAnimeListRequestError(MyAnimeListError):
    """MyAnimeList refused the request."""

    def __init__(self, status: int, message: str) -> None:
        """Keep the HTTP status and MyAnimeList's message."""
        super().__init__(f"HTTP {status}: {message}" if message else f"HTTP {status}")
        self.status = status
        self.message = message


class AniListError(Exception):
    """Something went wrong talking to AniList."""


TokenGetter = Callable[[], Awaitable[str]]


def _error_message(body: Any) -> str:
    if isinstance(body, dict):
        return str(body.get("message") or body.get("error") or "")
    return ""


def _form_value(value: Any) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


class MyAnimeListClient:
    """The parts of the MyAnimeList API v2 this integration uses."""

    def __init__(self, session: ClientSession, token: TokenGetter) -> None:
        """Use the given HTTP session and a function that returns a valid access token."""
        self._session = session
        self._token = token
        self._list_fields = LIST_FIELDS
        self._manga_list_fields = MANGA_LIST_FIELDS

    async def _access_token(self) -> str:
        try:
            return await self._token()
        except ConfigEntryAuthFailed as err:
            raise MyAnimeListAuthError(str(err) or "login expired") from err
        except ClientResponseError as err:
            if err.status in (HTTPStatus.BAD_REQUEST, HTTPStatus.UNAUTHORIZED):
                raise MyAnimeListAuthError(str(err)) from err
            raise MyAnimeListConnectionError(str(err)) from err
        except (ClientError, ConfigEntryNotReady, TimeoutError) as err:
            raise MyAnimeListConnectionError(str(err) or type(err).__name__) from err

    async def _request(
        self,
        method: str,
        url: str | URL,
        *,
        params: dict[str, str] | None = None,
        data: dict[str, str] | None = None,
        allow_empty: bool = False,
    ) -> Any:
        token = await self._access_token()
        headers = {"Authorization": f"Bearer {token}"}
        try:
            async with self._session.request(
                method, url, params=params, data=data, headers=headers, timeout=TIMEOUT
            ) as response:
                if response.status == HTTPStatus.UNAUTHORIZED:
                    raise MyAnimeListAuthError("MyAnimeList rejected the access token")
                if response.status == HTTPStatus.TOO_MANY_REQUESTS or response.status >= 500:
                    raise MyAnimeListConnectionError(f"MyAnimeList answered HTTP {response.status}")
                try:
                    body = await response.json(content_type=None)
                except ValueError:
                    body = None
                if response.status >= 400:
                    raise MyAnimeListRequestError(response.status, _error_message(body))
        except (ClientError, TimeoutError) as err:
            raise MyAnimeListConnectionError(str(err) or type(err).__name__) from err
        if body is None and not allow_empty:
            raise MyAnimeListConnectionError("MyAnimeList sent an empty or unreadable answer")
        return body

    async def async_get_user(self) -> UserInfo:
        """The logged-in user, with the statistics from the profile."""
        body = await self._request("GET", f"{API_BASE}/users/@me", params={"fields": USER_FIELDS})
        if not isinstance(body, dict):
            raise MyAnimeListConnectionError("MyAnimeList sent an unexpected answer")
        return parse_user(body)

    async def async_get_list(self) -> list[AnimeEntry]:
        """The whole anime list of the logged-in user."""
        try:
            return await self._async_get_list("animelist", self._list_fields, parse_list_item)
        except MyAnimeListRequestError as err:
            if err.status != HTTPStatus.BAD_REQUEST or self._list_fields == SIMPLE_LIST_FIELDS:
                raise
            _LOGGER.debug("MyAnimeList refused the detailed list fields (%s); using the simple ones", err)
            self._list_fields = SIMPLE_LIST_FIELDS
            return await self._async_get_list("animelist", self._list_fields, parse_list_item)

    async def async_get_manga_list(self) -> list[MangaEntry]:
        """The whole manga list of the logged-in user."""
        try:
            return await self._async_get_list("mangalist", self._manga_list_fields, parse_manga_item)
        except MyAnimeListRequestError as err:
            if err.status != HTTPStatus.BAD_REQUEST or self._manga_list_fields == SIMPLE_MANGA_LIST_FIELDS:
                raise
            _LOGGER.debug("MyAnimeList refused the detailed manga list fields (%s); using the simple ones", err)
            self._manga_list_fields = SIMPLE_MANGA_LIST_FIELDS
            return await self._async_get_list("mangalist", self._manga_list_fields, parse_manga_item)

    async def _async_get_list[T](
        self, kind: str, fields: str, parse: Callable[[Mapping[str, Any]], T | None]
    ) -> list[T]:
        url: str | URL = f"{API_BASE}/users/@me/{kind}"
        params: dict[str, str] | None = {"fields": fields, "limit": str(PAGE_SIZE), "nsfw": "true"}
        entries: list[T] = []
        for _ in range(MAX_PAGES):
            body = await self._request("GET", url, params=params)
            if not isinstance(body, dict):
                raise MyAnimeListConnectionError("MyAnimeList sent an unexpected answer")
            for item in body.get("data") or []:
                if isinstance(item, dict) and (entry := parse(item)) is not None:
                    entries.append(entry)
            paging = body.get("paging")
            next_url = paging.get("next") if isinstance(paging, dict) else None
            if not isinstance(next_url, str) or not next_url:
                break
            if not next_url.startswith(f"{API_BASE}/"):
                raise MyAnimeListConnectionError("MyAnimeList sent an unexpected paging link")
            url, params = URL(next_url, encoded=True), None
        return entries

    async def async_get_season(self, year: int, season: str) -> list[AnimeEntry]:
        """The most popular anime of a season (one page), in the order MyAnimeList gives."""
        body = await self._request(
            "GET",
            f"{API_BASE}/anime/season/{year}/{season}",
            params={"fields": SEASON_FIELDS, "limit": str(SEASON_LIMIT), "sort": "anime_num_list_users"},
        )
        if not isinstance(body, dict):
            raise MyAnimeListConnectionError("MyAnimeList sent an unexpected answer")
        entries: list[AnimeEntry] = []
        for item in body.get("data") or []:
            if isinstance(item, dict) and (entry := parse_list_item({"node": item.get("node")})) is not None:
                entry.on_list = False
                entries.append(entry)
        return entries

    async def async_get_anime(self, anime_id: int) -> AnimeEntry:
        """One anime, with the user's list status if it is on the list."""
        body = await self._request(
            "GET", f"{API_BASE}/anime/{anime_id}", params={"fields": f"{ANIME_FIELDS},my_list_status"}
        )
        entry = parse_list_item({"node": body}) if isinstance(body, dict) else None
        if entry is None:
            raise MyAnimeListRequestError(HTTPStatus.NOT_FOUND, "anime not found")
        return entry

    async def async_update_list_status(self, anime_id: int, fields: dict[str, Any]) -> dict[str, Any]:
        """Change the list status of an anime; returns the new list status."""
        form = {key: _form_value(value) for key, value in fields.items()}
        body = await self._request("PATCH", f"{API_BASE}/anime/{anime_id}/my_list_status", data=form)
        if not isinstance(body, dict):
            raise MyAnimeListConnectionError("MyAnimeList sent an unexpected answer")
        return body

    async def async_delete_list_status(self, anime_id: int) -> None:
        """Take an anime off the list. MyAnimeList answers with null, or with 404 when it is not on the list."""
        await self._request("DELETE", f"{API_BASE}/anime/{anime_id}/my_list_status", allow_empty=True)

    async def async_search_anime(self, query: str, limit: int = SEARCH_LIMIT) -> list[AnimeEntry]:
        """Anime whose title matches, as MyAnimeList ranks them, with your list status when on your list."""
        body = await self._request(
            "GET",
            f"{API_BASE}/anime",
            params={"q": query, "limit": str(limit), "fields": f"{ANIME_FIELDS},my_list_status"},
        )
        return self._anime_nodes(body)

    async def async_get_suggestions(self, limit: int = SUGGESTION_LIMIT) -> list[AnimeEntry]:
        """Anime MyAnimeList suggests for you, based on your list. Can be empty for a new account."""
        body = await self._request(
            "GET",
            f"{API_BASE}/anime/suggestions",
            params={"limit": str(limit), "fields": f"{ANIME_FIELDS},my_list_status"},
        )
        return self._anime_nodes(body)

    @staticmethod
    def _anime_nodes(body: Any) -> list[AnimeEntry]:
        if not isinstance(body, dict):
            raise MyAnimeListConnectionError("MyAnimeList sent an unexpected answer")
        entries: list[AnimeEntry] = []
        for item in body.get("data") or []:
            if isinstance(item, dict) and (entry := parse_list_item({"node": item.get("node")})) is not None:
                entries.append(entry)
        return entries

    async def async_search_manga(self, query: str, limit: int = SEARCH_LIMIT) -> list[MangaEntry]:
        """Manga whose title matches, with your list status when on your list."""
        body = await self._request(
            "GET",
            f"{API_BASE}/manga",
            params={"q": query, "limit": str(limit), "fields": f"{MANGA_FIELDS},my_list_status"},
        )
        if not isinstance(body, dict):
            raise MyAnimeListConnectionError("MyAnimeList sent an unexpected answer")
        entries: list[MangaEntry] = []
        for item in body.get("data") or []:
            if isinstance(item, dict) and (entry := parse_manga_item({"node": item.get("node")})) is not None:
                entries.append(entry)
        return entries

    async def async_get_manga(self, manga_id: int) -> MangaEntry:
        """One manga, with the user's list status if it is on the list."""
        body = await self._request(
            "GET", f"{API_BASE}/manga/{manga_id}", params={"fields": f"{MANGA_FIELDS},my_list_status"}
        )
        entry = parse_manga_item({"node": body}) if isinstance(body, dict) else None
        if entry is None:
            raise MyAnimeListRequestError(HTTPStatus.NOT_FOUND, "manga not found")
        return entry

    async def async_update_manga_list_status(self, manga_id: int, fields: dict[str, Any]) -> dict[str, Any]:
        """Change the list status of a manga; returns the new list status."""
        form = {key: _form_value(value) for key, value in fields.items()}
        body = await self._request("PATCH", f"{API_BASE}/manga/{manga_id}/my_list_status", data=form)
        if not isinstance(body, dict):
            raise MyAnimeListConnectionError("MyAnimeList sent an unexpected answer")
        return body

    async def async_delete_manga_list_status(self, manga_id: int) -> None:
        """Take a manga off the list; the same answers as for an anime."""
        await self._request("DELETE", f"{API_BASE}/manga/{manga_id}/my_list_status", allow_empty=True)


class AniListClient:
    """Broadcast schedules, streaming links and coming seasons from AniList.

    Only MyAnimeList ids (for schedules) or a season (for coming seasons) are sent; no user
    name and no login.
    """

    def __init__(self, session: ClientSession) -> None:
        """Use the given HTTP session."""
        self._session = session

    async def _async_page(self, query: str, variables: dict[str, Any]) -> dict[str, Any]:
        """One Page of a GraphQL query."""
        try:
            async with self._session.post(
                ANILIST_URL,
                json={"query": query, "variables": variables},
                headers={"Accept": "application/json"},
                timeout=TIMEOUT,
            ) as response:
                if response.status != HTTPStatus.OK:
                    raise AniListError(f"AniList answered HTTP {response.status}")
                body = await response.json(content_type=None)
        except (ClientError, TimeoutError, ValueError) as err:
            raise AniListError(str(err) or type(err).__name__) from err
        if not isinstance(body, dict):
            raise AniListError("AniList sent an unexpected answer")
        if body.get("errors"):
            raise AniListError(f"AniList returned errors: {body['errors']}")
        data = body.get("data")
        page = data.get("Page") if isinstance(data, dict) else None
        return page if isinstance(page, dict) else {}

    async def async_get_season_anime(self, year: int, season: str) -> list[UpcomingAnime]:
        """The anime (TV, ONA and movies) that start in a season, the most popular first."""
        found: list[UpcomingAnime] = []
        for number in range(1, ANILIST_SEASON_PAGES + 1):
            page = await self._async_page(
                ANILIST_SEASON_QUERY, {"season": season.upper(), "year": year, "page": number}
            )
            for media in page.get("media") or []:
                if isinstance(media, dict) and (anime := parse_anilist_upcoming(media)) is not None:
                    found.append(anime)
            info = page.get("pageInfo")
            if not (isinstance(info, dict) and info.get("hasNextPage")):
                break
        return found

    async def async_get_schedules(self, mal_ids: Iterable[int]) -> dict[int, Schedule]:
        """Schedules for the given anime. Anime that AniList does not know are left out."""
        ids = sorted(set(mal_ids))
        schedules: dict[int, Schedule] = {}
        for start in range(0, len(ids), ANILIST_CHUNK):
            chunk = ids[start : start + ANILIST_CHUNK]
            page = await self._async_page(ANILIST_QUERY, {"ids": chunk})
            media_list = page.get("media")
            for media in media_list or []:
                if not isinstance(media, dict):
                    continue
                parsed = parse_anilist_media(media)
                if parsed is not None and parsed[0] in chunk:
                    schedules.setdefault(parsed[0], parsed[1])
        return schedules
