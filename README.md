# Anime Tracker for Home Assistant

An unofficial Home Assistant integration for your [MyAnimeList](https://myanimelist.net) anime list: what you
are watching, how far you are, when the next episodes air, and your statistics. Mark episodes as watched from
the dashboard card, an automation or a voice assistant.

## Features

- **Sensors**: Watching (with the list the card uses), Episodes to watch, Next episode (timestamp), Completed,
  Plan to watch, On hold, Days watched, Episodes watched and Mean score. Dropped and Entries on list are
  there too, disabled by default.
- **Calendar** with the broadcasts of what you watch and the premieres of what you plan to watch.
- **Event entity** that fires once when a new episode of something on your Watching list has aired and you
  have not seen it yet. Handy for a notification.
- **Actions**: `anime_tracker.add_episode` (mark the next episode as watched; moves planned or paused anime to
  Watching and completes it after the last episode) and `anime_tracker.set_list_status`.
- **Dashboard card** `custom:anime-tracker-card`, loaded by the integration itself: covers, progress bars, a
  +1 button with undo, coming broadcasts and statistics. It follows your theme and language (English and
  Dutch).
- **Broadcast times and streaming links from [AniList](https://anilist.co)** (optional). Only the MyAnimeList
  IDs of anime you watch or plan to watch are sent, without your user name. When this is off, the weekly
  broadcast slot from MyAnimeList is used.

## Installation

With the Home Assistant Marketplace (HACS before Home Assistant 2026.11): add
`https://github.com/MrTypicalR/ha-anime-tracker` as a custom repository (category Integration), download
Anime Tracker and restart Home Assistant.

By hand: copy `custom_components/anime_tracker` to the `custom_components` folder of your Home Assistant
configuration and restart Home Assistant.

## Setup

1. Create your own API client at [myanimelist.net/apiconfig](https://myanimelist.net/apiconfig) with
   **Create ID**. Choose App Type **web** and fill in `https://my.home-assistant.io/redirect/oauth` as App
   Redirect URL. By creating a client you accept the
   [MyAnimeList API License and Developer Agreement](https://myanimelist.net/static/apiagreement.html).
2. In Home Assistant go to **Settings > Devices & services > Add integration > Anime Tracker**. Enter the
   Client ID and Client Secret, and log in at MyAnimeList.

Keep your Client ID and Client Secret to yourself: the agreement does not allow sharing them. This
integration does not ship an API client of its own.

Options: update interval (default 15 minutes), English titles, and AniList broadcast times.

## Card

```yaml
type: custom:anime-tracker-card
title: Anime          # optional; empty hides it
max_items: 12         # titles under Watching
upcoming_days: 7      # days under Coming up
show_stats: true
show_watching: true
show_upcoming: true
entry_id: ...         # only with more than one account
```

The card is also in the card picker, with a visual editor.

## Examples

Notify when a new episode is out:

```yaml
triggers:
  - trigger: state
    entity_id: event.anime_tracker_new_episode
actions:
  - action: notify.notify
    data:
      message: >-
        Episode {{ trigger.to_state.attributes.episode }} of
        {{ trigger.to_state.attributes.title }} is out.
```

## Privacy

- Your list and statistics are fetched from MyAnimeList with your own login and stay in your own Home
  Assistant. The integration keeps them in memory; the recorder keeps the history of the entities, but not
  the long lists in their attributes.
- With the AniList option on, only the MyAnimeList IDs of anime you watch or plan to watch are sent to
  AniList, without your user name. Nothing is sent anywhere else.

## Not official

Anime Tracker is a community project. It is not affiliated with, endorsed by or sponsored by MyAnimeList or
AniList. MyAnimeList and AniList are names and trademarks of their respective owners; they are only used here
to say which services this integration works with. The integration uses only the official MyAnimeList API and
the public AniList API, does not scrape websites and contains no MyAnimeList logo.

## Support

Report problems in the [issues](https://github.com/MrTypicalR/ha-anime-tracker/issues) of this repository.
MyAnimeList and AniList do not support this integration.

## Notes

- MyAnimeList requires PKCE with the plain method for logging in; the integration handles that itself.
- Entities are found by the card through their translation key, so renaming them does not break the card.
- `tests/test_models.py` tests the calculations without Home Assistant (`python tests/test_models.py`), and
  `tests/card-preview.html` shows the card with made-up data.

## License

[MIT](LICENSE)
