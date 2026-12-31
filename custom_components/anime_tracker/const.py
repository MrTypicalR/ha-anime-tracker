"""Constants for the Anime Tracker integration."""

from __future__ import annotations

from datetime import timedelta
from typing import Final

DOMAIN: Final = "anime_tracker"

OAUTH2_AUTHORIZE: Final = "https://myanimelist.net/v1/oauth2/authorize"
OAUTH2_TOKEN: Final = "https://myanimelist.net/v1/oauth2/token"
API_BASE: Final = "https://api.myanimelist.net/v2"
ANILIST_URL: Final = "https://graphql.anilist.co"
APICONFIG_URL: Final = "https://myanimelist.net/apiconfig"
MY_REDIRECT_URL: Final = "https://my.home-assistant.io/redirect/oauth"

CONF_SCAN_INTERVAL: Final = "scan_interval"
CONF_ENGLISH_TITLES: Final = "english_titles"
CONF_USE_ANILIST: Final = "use_anilist"
CONF_MANGA: Final = "manga"
CONF_SEASON: Final = "season"
CONF_NOTIFY: Final = "notify_new_episode"
CONF_NOTIFY_DEVICES: Final = "notify_devices"
CONF_NOTIFY_PATH: Final = "notify_open_path"
CONF_STREAMING_FIRST: Final = "streaming_first"
CONF_NEW_SEASONS: Final = "new_seasons"
CONF_NOTIFY_SEASON: Final = "notify_new_season"
CONF_WEEKLY: Final = "weekly_summary"
# A push when the first episode of something on Plan to watch is out.
CONF_NOTIFY_PREMIERE: Final = "notify_premiere"
# The streaming service whose link comes first, as AniList names it.
DEFAULT_STREAMING_FIRST: Final = "Crunchyroll"
STREAMING_CHOICES: Final = (
    "Crunchyroll",
    "Netflix",
    "HIDIVE",
    "Amazon Prime Video",
    "Disney Plus",
    "Hulu",
    "YouTube",
    "Bilibili TV",
)
DEFAULT_SCAN_INTERVAL: Final = 15  # minutes
MIN_SCAN_INTERVAL: Final = 5
MAX_SCAN_INTERVAL: Final = 240

# The card is served by the integration itself, so nobody has to add a dashboard resource.
FRONTEND_URL_BASE: Final = "/anime_tracker_static"
CARD_FILENAME: Final = "anime-tracker-card.js"

# How often AniList schedules are fetched again, and how far ahead "upcoming" looks.
SCHEDULE_REFRESH: Final = timedelta(hours=3)
UPCOMING_WINDOW: Final = timedelta(days=14)
UPCOMING_LIMIT: Final = 40
# How often the anime of this season are fetched again, and how many that are not on your list are kept.
SEASON_REFRESH: Final = timedelta(hours=12)
SEASON_LIMIT: Final = 30
# Less popular anime of this season that are kept too, because they fit your taste.
SEASON_TASTE_LIMIT: Final = 15
# New seasons: this season and the next ones are asked from AniList twice a day.
NEW_SEASONS_REFRESH: Final = timedelta(hours=12)
NEW_SEASONS_AHEAD: Final = 3
# More new seasons than this at once go in one message instead of one each.
NEW_SEASONS_SINGLE_PUSHES: Final = 3
# The weekly overview is sent on Sunday at this hour (local time).
WEEKLY_WEEKDAY: Final = 6
WEEKLY_HOUR: Final = 20
# The year overview is sent on 31 December at the same hour; a new year is started just after midnight.
YEAR_OVERVIEW_DAY: Final = (12, 31)

EVENT_NEW_EPISODE: Final = "new_episode"
# Fired by the Home Assistant app when a button in a push is pressed.
EVENT_NOTIFICATION_ACTION: Final = "mobile_app_notification_action"

SERVICE_ADD_EPISODE: Final = "add_episode"
SERVICE_SET_LIST_STATUS: Final = "set_list_status"
SERVICE_ADD_CHAPTER: Final = "add_chapter"
SERVICE_SET_MANGA_LIST_STATUS: Final = "set_manga_list_status"
SERVICE_REMOVE_ANIME: Final = "remove_anime"
SERVICE_REMOVE_MANGA: Final = "remove_manga"
SERVICE_GET_LIST: Final = "get_list"
SERVICE_SEARCH: Final = "search"
SERVICE_GET_SUGGESTIONS: Final = "get_suggestions"
ATTR_QUERY: Final = "query"
ATTR_LIMIT: Final = "limit"
ATTR_CONFIG_ENTRY_ID: Final = "config_entry_id"
ATTR_ANIME_ID: Final = "anime_id"
ATTR_MANGA_ID: Final = "manga_id"
ATTR_CHAPTERS: Final = "chapters"
ATTR_VOLUMES: Final = "volumes"
ATTR_IS_REREADING: Final = "is_rereading"
ATTR_COUNT: Final = "count"
ATTR_STATUS: Final = "status"
ATTR_EPISODES: Final = "episodes"
ATTR_SCORE: Final = "score"
ATTR_IS_REWATCHING: Final = "is_rewatching"
ATTR_MEDIA: Final = "media"
MEDIA_ANIME: Final = "anime"
MEDIA_MANGA: Final = "manga"
