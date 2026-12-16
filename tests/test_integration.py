"""Tests in a real Home Assistant, with pytest-homeassistant-custom-component. They run on Linux (GitHub Actions).

MyAnimeList itself is never called: the client methods are replaced by made-up answers.
"""

from __future__ import annotations

from collections.abc import Generator
from dataclasses import replace
import time
from unittest.mock import AsyncMock, patch

import pytest

from homeassistant.components.application_credentials import ClientCredential, async_import_client_credential
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_mock_service

from custom_components.anime_tracker.api import MyAnimeListClient
from custom_components.anime_tracker.const import DOMAIN
from custom_components.anime_tracker.coordinator import NewEpisode
from custom_components.anime_tracker.models import AnimeEntry, MangaEntry, UserInfo, season_of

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
        options={"use_anilist": False, **options},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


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
    from custom_components.anime_tracker.api import MyAnimeListConnectionError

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
    await hass.async_block_till_done()
