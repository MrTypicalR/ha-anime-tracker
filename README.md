# Anime Tracker for Home Assistant

<img src="custom_components/anime_tracker/brand/icon.png" alt="Anime Tracker icon" width="96" align="right">

An unofficial Home Assistant integration for your [MyAnimeList](https://myanimelist.net) lists: what you
are watching and reading, how far you are, when the next episodes air, what starts this season, and your
statistics. Mark episodes and chapters as done from the dashboard card, an automation or a voice assistant,
and get a push message when a new episode is out.

## Features

- **Sensors**: Watching (with the list the card uses), Episodes to watch, Next episode (timestamp), Completed,
  Plan to watch, On hold, Days watched, Episodes watched and Mean score. Dropped and Entries on list are
  there too, disabled by default.
- **Manga** (optional, on by default): Reading (with the list the card uses), Manga completed and Plan to read.
- **This season** (optional, on by default): the most popular anime that start this season, and which of them
  are on your list.
- **Calendar** with the broadcasts of what you watch and the premieres of what you plan to watch.
- **Event entity** that fires once when a new episode of something on your Watching list has aired and you
  have not seen it yet. Handy for automations.
- **New-episode messages** (optional): a push message to the phones you choose, without writing an
  automation. Tapping it can open a dashboard page. The message has a **Watched ep N** button that marks the
  first episode you have not seen yet as watched (when you are behind, that is not the new one). Pressing it
  twice, or on a second phone, does nothing more. If MyAnimeList cannot be reached, you get a message.
- **Actions**: `anime_tracker.add_episode` (mark the next episode as watched; moves planned or paused anime to
  Watching and completes it after the last episode), `anime_tracker.set_list_status`,
  `anime_tracker.add_chapter` (the same for manga chapters), `anime_tracker.set_manga_list_status` and
  `anime_tracker.get_list` (gives one part of your anime or manga list, with the number under each status).
- **Dashboard card** `custom:anime-tracker-card`, loaded by the integration itself: covers, progress bars, a
  +1 button with undo, coming broadcasts, what you read, this season (with a button to put an anime on Plan to
  watch) and statistics. Every anime and manga has a status picker (Watching, Completed, On hold, Dropped,
  Plan to watch), with undo. Under My list you see the rest of your list (Plan to watch, On hold, Dropped,
  Completed, and the same for manga), the most recently changed first. When you finish an anime or manga
  without a score, the card asks for one (1 to 10, or Later). Every anime and manga has a ★ button to give,
  change or remove your score. It follows your theme and language (English and Dutch).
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

Options:

- Update interval (default 15 minutes), English titles, and AniList broadcast times.
- Manga list and Anime of this season (both on by default). Switching one off removes its sensors.
- Message for a new episode: switch it on, choose the phones (with the Home Assistant app), and optionally a
  page to open when the message is tapped, such as `/lovelace/anime`. The message is in English:
  "Frieren: episode 5 is out."


## Card

```yaml
type: custom:anime-tracker-card
title: Anime          # optional; empty hides it
max_items: 12         # titles under Watching
upcoming_days: 7      # days under Coming up
season_items: 12      # anime under This season (those on your list come first)
show_stats: true
show_watching: true
show_upcoming: true
show_reading: true    # hidden when you read nothing
show_list: true       # My list
show_season: true
entry_id: ...         # only with more than one account
```

The card is also in the card picker, with a visual editor.

## Examples

Notify when a new episode is out, in your own words (the option in the integration does this too):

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

Read a part of your list in a script:

```yaml
actions:
  - action: anime_tracker.get_list
    data:
      status: plan_to_watch   # or media: manga with status: plan_to_read
    response_variable: planned
  - action: notify.notify
    data:
      message: "{{ planned.counts.plan_to_watch }} anime on Plan to watch, latest: {{ planned['items'][0].title }}"
```

## Privacy

- Your list and statistics are fetched from MyAnimeList with your own login and stay in your own Home
  Assistant. The integration keeps them in memory; the recorder keeps the history of the entities, but not
  the long lists in their attributes.
- The new-episode message goes through the Home Assistant app's push service, like every other push
  message to that phone. It holds the title, the episode number and the cover link. The Watched button
  only names your Home Assistant entry, the MyAnimeList ID and the episode number.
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
- `tests/test_models.py` tests the calculations without Home Assistant (`python tests/test_models.py`),
  `tests/test_integration.py` runs in a real Home Assistant with `pytest-homeassistant-custom-component`
  (Linux; see the GitHub workflow), and `tests/card-preview.html` shows the card with made-up data.

## License

[MIT](LICENSE)
