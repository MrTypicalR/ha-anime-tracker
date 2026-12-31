"""Tests in a real Home Assistant, with pytest-homeassistant-custom-component. They run on Linux (GitHub Actions).

MyAnimeList itself is never called: the client methods are replaced by made-up answers.
"""

from __future__ import annotations

from collections.abc import Generator
from dataclasses import replace
from datetime import datetime, timedelta
import time
from unittest.mock import AsyncMock, patch

import pytest
import voluptuous as vol

from homeassistant.components.application_credentials import ClientCredential, async_import_client_credential
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_time_changed, async_mock_service

from custom_components.anime_tracker.api import (
    AniListClient,
    MyAnimeListClient,
    MyAnimeListConnectionError,
    MyAnimeListRequestError,
)
from custom_components.anime_tracker.const import DOMAIN
from custom_components.anime_tracker.coordinator import NewEpisode
from custom_components.anime_tracker.models import AnimeEntry, MangaEntry, UpcomingAnime, UserInfo, season_of

YEAR, SEASON = season_of(dt_util.now().date())
LABEL = f"{SEASON} {YEAR}"


def anime_list() -> list[AnimeEntry]:
    return [
        AnimeEntry(id=10, title="Finished show", list_status="watching", episodes_watched=3, num_episodes=12,
                   airing_status="finished_airing"),
        AnimeEntry(id=20, title="Season show", list_status="plan_to_watch", airing_status="not_yet_aired",
                   season=LABEL),
    ]


def manga_list() -> list[MangaEntry]:
    return [
        MangaEntry(id=2, title="Long manga", list_status="reading", chapters_read=5, start_date="2026-01-01"),
        MangaEntry(id=3, title="Planned manga", list_status="plan_to_read"),
    ]


def season_list() -> list[AnimeEntry]:
    return [
        AnimeEntry(id=30, title="Popular new", on_list=False, season=LABEL, media_type="tv", mean=8.2),
        AnimeEntry(id=20, title="Season show", on_list=False, season=LABEL, media_type="tv"),
        AnimeEntry(id=40, title="Continuing", on_list=False, season="summer 2000", media_type="tv"),
    ]


@pytest.fixture
def client() -> Generator[dict[str, AsyncMock]]:
    """Made-up MyAnimeList answers."""
    mocks = {
        "async_get_user": AsyncMock(return_value=UserInfo(id=1, name="tester")),
        "async_get_list": AsyncMock(side_effect=lambda: anime_list()),
        "async_get_manga_list": AsyncMock(side_effect=lambda: manga_list()),
        "async_get_season": AsyncMock(side_effect=lambda year, season: season_list()),
        "async_update_manga_list_status": AsyncMock(return_value={"status": "reading", "num_chapters_read": 6}),
        "async_update_list_status": AsyncMock(return_value={"status": "plan_to_watch"}),
        "async_delete_list_status": AsyncMock(return_value=None),
        "async_delete_manga_list_status": AsyncMock(return_value=None),
        "async_search_anime": AsyncMock(
            return_value=[
                AnimeEntry(id=10, title="Finished show", on_list=False),
                AnimeEntry(id=99, title="Found show", on_list=False, mean=7.5, num_episodes=13),
            ]
        ),
        "async_search_manga": AsyncMock(return_value=[MangaEntry(id=2, title="Long manga", on_list=False)]),
        "async_get_suggestions": AsyncMock(
            return_value=[
                AnimeEntry(id=20, title="Season show", on_list=False),
                AnimeEntry(id=77, title="Suggested show", on_list=False),
            ]
        ),
    }
    with patch.multiple(MyAnimeListClient, **mocks):
        yield mocks


async def setup_entry(hass: HomeAssistant, **options) -> MockConfigEntry:
    assert await async_setup_component(hass, "application_credentials", {})
    await async_import_client_credential(hass, DOMAIN, ClientCredential("client-id", "client-secret"), DOMAIN)
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="tester",
        unique_id="1",
        data={
            "auth_implementation": DOMAIN,
            "token": {
                "access_token": "access",
                "refresh_token": "refresh",
                "token_type": "Bearer",
                "expires_in": 3600,
                "expires_at": time.time() + 3600,
            },
        },
        options={"use_anilist": False, "new_seasons": False, **options},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


def add_phone(hass: HomeAssistant) -> tuple[str, list]:
    """A phone with the Home Assistant app; gives its device id and the messages sent to it."""
    phone_entry = MockConfigEntry(domain="mobile_app", data={"device_name": "Test phone"})
    phone_entry.add_to_hass(hass)
    phone = dr.async_get(hass).async_get_or_create(
        config_entry_id=phone_entry.entry_id, identifiers={("mobile_app", "phone-1")}, name="Test phone"
    )
    return phone.id, async_mock_service(hass, "notify", "mobile_app_test_phone")


async def test_reading_and_season(hass: HomeAssistant, client) -> None:
    """The manga and season sensors, and what the card reads from them."""
    await setup_entry(hass)
    reading = hass.states.get("sensor.anime_tracker_reading")
    assert reading.state == "1"
    assert [item["id"] for item in reading.attributes["items"]] == [2]
    assert hass.states.get("sensor.anime_tracker_plan_to_read").state == "1"
    assert hass.states.get("sensor.anime_tracker_manga_completed").state == "0"
    season = hass.states.get("sensor.anime_tracker_this_season")
    assert season.state == LABEL
    items = {item["id"]: item for item in season.attributes["items"]}
    assert set(items) == {30, 20}
    assert items[20]["status"] == "plan_to_watch"
    assert items[30]["status"] is None
    assert season.attributes["url"] == f"https://myanimelist.net/anime/season/{YEAR}/{SEASON}"
    client["async_get_season"].assert_awaited_once_with(YEAR, SEASON)


async def test_parts_switched_off(hass: HomeAssistant, client) -> None:
    """Switching manga and season off removes their sensors and stops fetching them."""
    entry = await setup_entry(hass)
    registry = er.async_get(hass)
    assert registry.async_get("sensor.anime_tracker_reading") is not None
    hass.config_entries.async_update_entry(entry, options={**entry.options, "manga": False, "season": False})
    await hass.async_block_till_done()
    assert registry.async_get("sensor.anime_tracker_reading") is None
    assert registry.async_get("sensor.anime_tracker_this_season") is None
    assert hass.states.get("sensor.anime_tracker_watching") is not None
    calls = client["async_get_manga_list"].await_count
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert client["async_get_manga_list"].await_count == calls


async def test_manga_failure_keeps_anime(hass: HomeAssistant, client) -> None:
    """When the manga list cannot be fetched, the anime list still loads."""
    client["async_get_manga_list"].side_effect = MyAnimeListConnectionError("down")
    await setup_entry(hass)
    assert hass.states.get("sensor.anime_tracker_watching").state == "1"
    assert hass.states.get("sensor.anime_tracker_reading").state == "unknown"


async def test_add_chapter(hass: HomeAssistant, client) -> None:
    """The add_chapter action sends the next chapter and shows the result right away."""
    await setup_entry(hass)
    response = await hass.services.async_call(
        DOMAIN, "add_chapter", {"manga_id": 2}, blocking=True, return_response=True
    )
    client["async_update_manga_list_status"].assert_awaited_once_with(2, {"num_chapters_read": 6})
    assert response["chapters"] == 6
    assert hass.states.get("sensor.anime_tracker_reading").attributes["items"][0]["chapters"] == 6


async def test_set_manga_list_status_completed(hass: HomeAssistant, client) -> None:
    """Completing a manga fills in the finish date."""
    await setup_entry(hass)
    client["async_update_manga_list_status"].return_value = {"status": "completed"}
    await hass.services.async_call(DOMAIN, "set_manga_list_status", {"manga_id": 2, "status": "completed"}, blocking=True)
    fields = client["async_update_manga_list_status"].await_args.args[1]
    assert fields["status"] == "completed"
    assert fields["finish_date"] == dt_util.now().date().isoformat()


async def test_get_list(hass: HomeAssistant, client) -> None:
    """get_list gives one part of the list with the counts, for anime and manga."""
    await setup_entry(hass)
    response = await hass.services.async_call(
        DOMAIN, "get_list", {"status": "plan_to_watch"}, blocking=True, return_response=True
    )
    assert response["media"] == "anime"
    assert [item["id"] for item in response["items"]] == [20]
    assert response["items"][0]["status"] == "plan_to_watch"
    assert response["counts"] == {"watching": 1, "completed": 0, "on_hold": 0, "dropped": 0, "plan_to_watch": 1}
    response = await hass.services.async_call(
        DOMAIN, "get_list", {"media": "manga", "status": "plan_to_read"}, blocking=True, return_response=True
    )
    assert [item["id"] for item in response["items"]] == [3]
    assert response["counts"]["reading"] == 1
    with pytest.raises(ServiceValidationError):
        await hass.services.async_call(
            DOMAIN, "get_list", {"media": "manga", "status": "watching"}, blocking=True, return_response=True
        )
    with pytest.raises(ServiceValidationError):
        await hass.services.async_call(
            DOMAIN, "get_list", {"status": "plan_to_read"}, blocking=True, return_response=True
        )


def scored_list() -> list[AnimeEntry]:
    """Enough scores to work out a taste: Action high, Romance low."""
    high = [AnimeEntry(id=100 + i, title=f"High {i}", list_status="completed", score=9, genres=("Action",)) for i in range(8)]
    low = [AnimeEntry(id=200 + i, title=f"Low {i}", list_status="completed", score=6, genres=("Romance",)) for i in range(8)]
    planned = [
        AnimeEntry(id=300, title="Planned", list_status="plan_to_watch", genres=("Action", "Drama"), mean=8.0,
                   season="fall 2020", episode_minutes=24),
    ]
    return [*high, *low, *planned]


async def test_taste(hass: HomeAssistant, client) -> None:
    """The season and My list say what fits your taste, once there are enough scores."""
    client["async_get_list"].side_effect = scored_list
    client["async_get_season"].side_effect = lambda year, season: [
        AnimeEntry(id=30, title="Love story", on_list=False, season=LABEL, media_type="tv", genres=("Romance",)),
        AnimeEntry(id=31, title="Fight", on_list=False, season=LABEL, media_type="tv", genres=("Action",)),
    ]
    await setup_entry(hass)
    attributes = hass.states.get("sensor.anime_tracker_this_season").attributes
    love, fight = attributes["items"]
    assert love["match"] < 0 < fight["match"]
    assert (love["why"], fight["why"]) == ([], ["Action"])
    assert attributes["taste"]["count"] == 16
    assert attributes["taste"]["genres"]["Action"] == {"count": 8, "mean": 9}
    response = await hass.services.async_call(
        DOMAIN, "get_list", {"status": "plan_to_watch"}, blocking=True, return_response=True
    )
    item = response["items"][0]
    assert (item["genres"], item["mean"], item["season"], item["why"]) == (["Action", "Drama"], 8.0, "fall 2020", ["Action"])
    assert response["taste"]["mean"] == 7.5


async def test_no_taste_without_scores(hass: HomeAssistant, client) -> None:
    """With hardly any scores nothing is said about your taste, and everything else works."""
    await setup_entry(hass)
    attributes = hass.states.get("sensor.anime_tracker_this_season").attributes
    assert attributes["taste"] is None
    assert all(item["match"] is None and item["why"] == [] for item in attributes["items"])
    response = await hass.services.async_call(
        DOMAIN, "get_list", {"media": "manga", "status": "plan_to_read"}, blocking=True, return_response=True
    )
    assert response["taste"] is None
    assert response["items"][0]["genres"] == []


async def test_get_list_without_manga(hass: HomeAssistant, client) -> None:
    """With manga switched off, asking for manga is refused."""
    await setup_entry(hass, manga=False)
    with pytest.raises(ServiceValidationError):
        await hass.services.async_call(
            DOMAIN, "get_list", {"media": "manga", "status": "reading"}, blocking=True, return_response=True
        )


async def test_set_list_status_dropped(hass: HomeAssistant, client) -> None:
    """Changing the status from the card moves the anime out of Watching right away."""
    await setup_entry(hass)
    client["async_update_list_status"].return_value = {"status": "dropped"}
    await hass.services.async_call(DOMAIN, "set_list_status", {"anime_id": 10, "status": "dropped"}, blocking=True)
    client["async_update_list_status"].assert_awaited_once_with(10, {"status": "dropped"})
    assert hass.states.get("sensor.anime_tracker_watching").state == "0"
    # The Dropped sensor is disabled by default, so check the list itself.
    response = await hass.services.async_call(
        DOMAIN, "get_list", {"status": "dropped"}, blocking=True, return_response=True
    )
    assert [item["id"] for item in response["items"]] == [10]
    assert response["counts"]["watching"] == 0


async def test_remove_anime(hass: HomeAssistant, client) -> None:
    """Removing takes the anime off the list on MyAnimeList and out of the sensors right away."""
    await setup_entry(hass)
    await hass.services.async_call(DOMAIN, "remove_anime", {"anime_id": 10}, blocking=True)
    client["async_delete_list_status"].assert_awaited_once_with(10)
    client["async_update_list_status"].assert_not_awaited()
    assert hass.states.get("sensor.anime_tracker_watching").state == "0"
    assert hass.states.get("sensor.anime_tracker_plan_to_watch").state == "1"

    # An anime of this season stays in view, as one that is not on your list.
    await hass.services.async_call(DOMAIN, "remove_anime", {"anime_id": 20}, blocking=True)
    items = {item["id"]: item for item in hass.states.get("sensor.anime_tracker_this_season").attributes["items"]}
    assert items[20]["status"] is None


async def test_remove_manga(hass: HomeAssistant, client) -> None:
    """The same for manga; the anime list is left alone."""
    await setup_entry(hass)
    await hass.services.async_call(DOMAIN, "remove_manga", {"manga_id": 2}, blocking=True)
    client["async_delete_manga_list_status"].assert_awaited_once_with(2)
    client["async_delete_list_status"].assert_not_awaited()
    assert hass.states.get("sensor.anime_tracker_reading").state == "0"
    assert hass.states.get("sensor.anime_tracker_plan_to_read").state == "1"
    assert hass.states.get("sensor.anime_tracker_watching").state == "1"


async def test_remove_already_gone(hass: HomeAssistant, client) -> None:
    """404: what was removed on MyAnimeList itself goes here too; what is on no list gives an error."""
    await setup_entry(hass)
    client["async_delete_list_status"].side_effect = MyAnimeListRequestError(404, "")
    await hass.services.async_call(DOMAIN, "remove_anime", {"anime_id": 10}, blocking=True)
    assert hass.states.get("sensor.anime_tracker_watching").state == "0"
    with pytest.raises(ServiceValidationError) as raised:
        await hass.services.async_call(DOMAIN, "remove_anime", {"anime_id": 12345}, blocking=True)
    assert raised.value.translation_key == "anime_not_on_list"


async def test_remove_fails(hass: HomeAssistant, client) -> None:
    """When MyAnimeList cannot be reached, the anime and manga stay."""
    await setup_entry(hass)
    client["async_delete_list_status"].side_effect = MyAnimeListConnectionError("down")
    client["async_delete_manga_list_status"].side_effect = MyAnimeListConnectionError("down")
    with pytest.raises(HomeAssistantError):
        await hass.services.async_call(DOMAIN, "remove_anime", {"anime_id": 10}, blocking=True)
    with pytest.raises(HomeAssistantError):
        await hass.services.async_call(DOMAIN, "remove_manga", {"manga_id": 2}, blocking=True)
    assert hass.states.get("sensor.anime_tracker_watching").state == "1"
    assert hass.states.get("sensor.anime_tracker_reading").state == "1"


async def test_delete_request(hass: HomeAssistant, aioclient_mock) -> None:
    """What goes to MyAnimeList: DELETE, answered with null or nothing at all, and 404 when it is not there."""

    async def token() -> str:
        return "access"

    api = MyAnimeListClient(async_get_clientsession(hass), token)
    aioclient_mock.delete("https://api.myanimelist.net/v2/anime/21/my_list_status", text="null")
    aioclient_mock.delete("https://api.myanimelist.net/v2/manga/2/my_list_status", text="")
    aioclient_mock.delete("https://api.myanimelist.net/v2/anime/99/my_list_status", status=404, text="null")
    await api.async_delete_list_status(21)
    await api.async_delete_manga_list_status(2)
    assert [call[0] for call in aioclient_mock.mock_calls] == ["DELETE", "DELETE"]
    with pytest.raises(MyAnimeListRequestError) as raised:
        await api.async_delete_list_status(99)
    assert raised.value.status == 404


async def test_removed_season_is_no_news(hass: HomeAssistant, client) -> None:
    """Removing a season you were watching lists it under New seasons again, without a message."""
    device_id, calls = add_phone(hass)
    sequel = UpcomingAnime(id=50, title="Finished show 2", prequels=(10,))
    client["async_get_list"].side_effect = lambda: [
        *anime_list(),
        AnimeEntry(id=50, title="Finished show 2", list_status="watching"),
    ]
    with patch.object(AniListClient, "async_get_season_anime", AsyncMock(return_value=[sequel])):
        await setup_entry(hass, new_seasons=True, notify_new_season=True, notify_devices=[device_id])
        assert hass.states.get("sensor.anime_tracker_new_seasons").state == "0"
        await hass.services.async_call(DOMAIN, "remove_anime", {"anime_id": 50}, blocking=True)
        await hass.async_block_till_done()
        assert hass.states.get("sensor.anime_tracker_new_seasons").state == "1"
        assert calls == []


async def test_new_episode_message(hass: HomeAssistant, client) -> None:
    """A new episode is sent to the chosen phone, with the page to open."""
    phone_entry = MockConfigEntry(domain="mobile_app", data={"device_name": "Test phone"})
    phone_entry.add_to_hass(hass)
    phone = dr.async_get(hass).async_get_or_create(
        config_entry_id=phone_entry.entry_id, identifiers={("mobile_app", "phone-1")}, name="Test phone"
    )
    calls = async_mock_service(hass, "notify", "mobile_app_test_phone")
    entry = await setup_entry(
        hass, notify_new_episode=True, notify_devices=[phone.id], notify_open_path="/lovelace/anime"
    )
    coordinator = entry.runtime_data
    show = coordinator.data.entries[10]
    coordinator.async_set_updated_data(replace(coordinator.data, new_episodes=(NewEpisode(show, 4),)))
    await hass.async_block_till_done()
    assert len(calls) == 1
    assert calls[0].data["title"] == "New episode"
    assert calls[0].data["message"] == "Finished show: episode 4 is out."
    assert calls[0].data["data"]["url"] == "/lovelace/anime"
    assert calls[0].data["data"]["tag"] == "anime_10_4"
    # Three of twelve watched, so the button marks episode 4.
    assert calls[0].data["data"]["actions"] == [
        {"action": f"ANIME_TRACKER_WATCHED_{entry.entry_id}_10_4", "title": "Watched ep 4"}
    ]

    # The same data again (a failed update) sends nothing.
    coordinator.async_update_listeners()
    await hass.async_block_till_done()
    assert len(calls) == 1


async def test_watched_button(hass: HomeAssistant, client) -> None:
    """The Watched button in the push marks the episode once; other buttons are left alone."""
    entry = await setup_entry(hass)
    client["async_update_list_status"].return_value = {"status": "watching", "num_episodes_watched": 4}
    hass.bus.async_fire("mobile_app_notification_action", {"action": "SOMETHING_ELSE"})
    hass.bus.async_fire("mobile_app_notification_action", {"action": "ANIME_TRACKER_WATCHED_other-entry_10_4"})
    await hass.async_block_till_done()
    client["async_update_list_status"].assert_not_awaited()

    action = f"ANIME_TRACKER_WATCHED_{entry.entry_id}_10_4"
    hass.bus.async_fire("mobile_app_notification_action", {"action": action})
    await hass.async_block_till_done()
    fields = client["async_update_list_status"].await_args.args[1]
    assert client["async_update_list_status"].await_args.args[0] == 10
    assert fields["num_watched_episodes"] == 4
    assert hass.states.get("sensor.anime_tracker_watching").attributes["items"][0]["watched"] == 4

    # Pressed again (or on a second phone): episode 4 is marked already, so nothing is sent.
    hass.bus.async_fire("mobile_app_notification_action", {"action": action})
    await hass.async_block_till_done()
    assert client["async_update_list_status"].await_count == 1


async def test_no_message_when_off(hass: HomeAssistant, client) -> None:
    """Without the option nothing is sent."""
    calls = async_mock_service(hass, "notify", "mobile_app_test_phone")
    entry = await setup_entry(hass)
    coordinator = entry.runtime_data
    coordinator.async_set_updated_data(
        replace(coordinator.data, new_episodes=(NewEpisode(coordinator.data.entries[10], 4),))
    )
    await hass.async_block_till_done()
    assert calls == []


async def test_search(hass: HomeAssistant, client) -> None:
    """Search gives MyAnimeList's results, with your own status for what is on your list."""
    await setup_entry(hass)
    response = await hass.services.async_call(
        DOMAIN, "search", {"query": " Show "}, blocking=True, return_response=True
    )
    client["async_search_anime"].assert_awaited_once_with("Show")
    items = {item["id"]: item for item in response["items"]}
    assert items[10]["status"] == "watching"
    assert items[99]["status"] is None
    assert items[99]["mean"] == 7.5
    assert items[99]["total"] == 13
    response = await hass.services.async_call(
        DOMAIN, "search", {"query": "manga", "media": "manga"}, blocking=True, return_response=True
    )
    assert response["items"][0]["status"] == "reading"
    with pytest.raises((vol.Invalid, ServiceValidationError)):
        await hass.services.async_call(DOMAIN, "search", {"query": "ab"}, blocking=True, return_response=True)


async def test_suggestions(hass: HomeAssistant, client) -> None:
    """Suggestions leave out what is on your list already."""
    await setup_entry(hass)
    response = await hass.services.async_call(DOMAIN, "get_suggestions", {}, blocking=True, return_response=True)
    assert [item["id"] for item in response["items"]] == [77]


async def test_new_season(hass: HomeAssistant, client) -> None:
    """A new season of an anime you watch: a sensor, one message with a button, and the button works."""
    device_id, calls = add_phone(hass)
    sequel = UpcomingAnime(
        id=50, title="Finished show 2", start=dt_util.now().date() + timedelta(days=30), prequels=(10,)
    )
    other = UpcomingAnime(id=60, title="Unrelated", prequels=(12345,))
    with patch.object(AniListClient, "async_get_season_anime", AsyncMock(return_value=[sequel, other])) as seasons:
        entry = await setup_entry(hass, new_seasons=True, notify_new_season=True, notify_devices=[device_id])
        assert seasons.await_count == 3  # this season and the next two
        state = hass.states.get("sensor.anime_tracker_new_seasons")
        assert state.state == "1"
        assert state.attributes["items"][0]["prequel_id"] == 10
        assert len(calls) == 1
        assert calls[0].data["title"] == "New season"
        assert calls[0].data["message"].startswith("Finished show 2 starts ")
        assert calls[0].data["data"]["actions"] == [
            {"action": f"ANIME_TRACKER_PLAN_{entry.entry_id}_50", "title": "Plan to watch"}
        ]

        # Known now: the next update sends nothing.
        await entry.runtime_data.async_refresh()
        await hass.async_block_till_done()
        assert len(calls) == 1

        client["async_get_list"].side_effect = lambda: [
            *anime_list(),
            AnimeEntry(id=50, title="Finished show 2", list_status="plan_to_watch"),
        ]
        hass.bus.async_fire(
            "mobile_app_notification_action", {"action": f"ANIME_TRACKER_PLAN_{entry.entry_id}_50"}
        )
        await hass.async_block_till_done()
        client["async_update_list_status"].assert_awaited_once_with(50, {"status": "plan_to_watch"})
        state = hass.states.get("sensor.anime_tracker_new_seasons")
        assert state.attributes["items"][0]["status"] == "plan_to_watch"
        assert len(calls) == 1


async def test_weekly_overview(hass: HomeAssistant, client) -> None:
    """On Sunday evening the episodes since the last overview are sent."""
    device_id, calls = add_phone(hass)
    entry = await setup_entry(hass, weekly_summary=True, notify_devices=[device_id])

    def watched_more() -> list[AnimeEntry]:
        shows = anime_list()
        shows[0] = replace(shows[0], episodes_watched=5)
        return shows

    client["async_get_list"].side_effect = watched_more
    await entry.runtime_data.async_refresh()
    now = dt_util.now()
    sunday = (now + timedelta(days=(6 - now.weekday()) % 7)).replace(hour=20, minute=0, second=0, microsecond=0)
    if sunday <= now:
        sunday += timedelta(days=7)
    async_fire_time_changed(hass, sunday)
    await hass.async_block_till_done()
    assert len(calls) == 1
    assert calls[0].data["title"] == "Your anime week"
    assert calls[0].data["message"] == "2 episodes of Finished show watched (48 min)."

    # The week is kept for the pace in the card.
    assert entry.runtime_data.history["periods"][-1]["anime"] == {"10": 2}

    # A week without anything: no message.
    async_fire_time_changed(hass, sunday + timedelta(days=7))
    await hass.async_block_till_done()
    assert len(calls) == 1


async def test_weeks_kept_without_messages(hass: HomeAssistant, client) -> None:
    """The weeks are kept for the pace also when the weekly overview is off."""
    entry = await setup_entry(hass)
    now = dt_util.now()
    sunday = (now + timedelta(days=(6 - now.weekday()) % 7)).replace(hour=20, minute=0, second=0, microsecond=0)
    if sunday <= now:
        sunday += timedelta(days=7)
    async_fire_time_changed(hass, sunday)
    await hass.async_block_till_done()
    assert len(entry.runtime_data.history["periods"]) == 1


async def test_premiere(hass: HomeAssistant, client) -> None:
    """Something on Plan to watch starts: one message with a Watched button."""
    device_id, calls = add_phone(hass)
    entry = await setup_entry(hass, notify_premiere=True, notify_devices=[device_id])
    assert calls == []

    def started() -> list[AnimeEntry]:
        shows = anime_list()
        shows[1] = replace(shows[1], airing_status="currently_airing")
        return shows

    client["async_get_list"].side_effect = started
    await entry.runtime_data.async_refresh()
    await hass.async_block_till_done()
    assert len(calls) == 1
    assert calls[0].data["title"] == "First episode"
    assert calls[0].data["message"] == "Season show has started: episode 1 is out."
    assert calls[0].data["data"]["actions"] == [
        {"action": f"ANIME_TRACKER_WATCHED_{entry.entry_id}_20_1", "title": "Watched ep 1"}
    ]

    # Once only.
    await entry.runtime_data.async_refresh()
    await hass.async_block_till_done()
    assert len(calls) == 1


async def test_catch_up_and_year(hass: HomeAssistant, client) -> None:
    """The watching items say how far behind you are; the year sensor counts this year."""
    year = dt_util.now().year

    def dated() -> list[AnimeEntry]:
        return [
            *anime_list(),
            AnimeEntry(id=70, title="Done this year", list_status="completed", episodes_watched=12, num_episodes=12,
                       score=9, episode_minutes=24, start_date=f"{year}-01-02", finish_date=f"{year}-01-20"),
        ]

    client["async_get_list"].side_effect = dated
    await setup_entry(hass)
    items = hass.states.get("sensor.anime_tracker_watching").attributes["items"]
    finished = next(item for item in items if item["id"] == 10)
    assert finished["catch_up"]["episodes"] == 9
    assert finished["catch_up"]["until"] is None
    state = hass.states.get("sensor.anime_tracker_this_year")
    # In the first week of January the year counts exactly from now on, so nothing yet.
    exact = dt_util.now().timetuple().tm_yday <= 7
    assert state.state == ("0" if exact else "12")
    assert state.attributes["year"] == year
    assert state.attributes["completed"] == 1
    assert state.attributes["top_rated"][0]["title"] == "Done this year"
    assert state.attributes["previous"] is None


async def test_year_overview(hass: HomeAssistant, client) -> None:
    """On 31 December at 20:00 the overview of the year is sent."""
    device_id, calls = add_phone(hass)
    year = dt_util.now().year

    def dated() -> list[AnimeEntry]:
        return [
            *anime_list(),
            AnimeEntry(id=70, title="Done this year", list_status="completed", episodes_watched=12, num_episodes=12,
                       score=9, episode_minutes=24, start_date=f"{year}-01-02", finish_date=f"{year}-01-20"),
        ]

    client["async_get_list"].side_effect = dated
    await setup_entry(hass, weekly_summary=True, notify_devices=[device_id])
    moment = datetime(year, 12, 31, 20, 0, 0, tzinfo=dt_util.get_default_time_zone())
    if moment <= dt_util.now():
        moment = moment.replace(year=year + 1)
    async_fire_time_changed(hass, moment)
    await hass.async_block_till_done()
    years = [call for call in calls if call.data["title"].endswith(" in anime")]
    assert len(years) == 1
    assert years[0].data["title"] == f"Your {year} in anime"
    assert "1 anime completed. " in years[0].data["message"]
    if dt_util.now().timetuple().tm_yday > 7:
        assert years[0].data["message"].startswith("About 12 episodes watched (4.8 hours). 1 anime completed.")


async def test_options_flow(hass: HomeAssistant, client) -> None:
    """The options save the message settings."""
    entry = await setup_entry(hass)
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        {
            "scan_interval": 30,
            "english_titles": False,
            "use_anilist": False,
            "manga": True,
            "season": False,
            "notify_new_episode": True,
            "notify_open_path": " /lovelace/anime ",
        },
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options["notify_devices"] == []
    assert entry.options["notify_open_path"] == "/lovelace/anime"
    assert entry.options["season"] is False
    assert entry.options["streaming_first"] == "Crunchyroll"
    assert entry.options["weekly_summary"] is False
    assert entry.options["notify_premiere"] is False
    await hass.async_block_till_done()
