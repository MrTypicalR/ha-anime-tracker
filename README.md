# MyAnimeList for Home Assistant

Your [MyAnimeList](https://myanimelist.net) anime list in Home Assistant: what you are watching, how far you
are, when the next episodes air, and your statistics. Mark episodes as watched from the dashboard card, an
automation or a voice assistant.

## Features

- **Sensors**: Watching (with the list the card uses), Episodes to watch, Next episode (timestamp), Completed,
  Plan to watch, On hold, Days watched, Episodes watched and Mean score. Dropped and Entries on list are
  there too, disabled by default.
- **Calendar** with the broadcasts of what you watch and the premieres of what you plan to watch.
- **Event entity** that fires once when a new episode of something on your Watching list has aired and you
  have not seen it yet. Handy for a notification.
- **Actions**: `myanimelist.add_episode` (mark the next episode as watched; moves planned or paused anime to
  Watching and completes it after the last episode) and `myanimelist.set_list_status`.
- **Dashboard card** `custom:myanimelist-card`, loaded by the integration itself: covers, progress bars, a +1
  button with undo, coming broadcasts and statistics. It follows your theme and language (English and Dutch).
- **Broadcast times and streaming links from [AniList](https://anilist.co)** (optional). Only the MyAnimeList
  IDs of anime you watch or plan to watch are sent, without your user name. When this is off, the weekly
  broadcast slot from MyAnimeList is used.

## Installation

With the Home Assistant Marketplace (HACS before Home Assistant 2026.11): add
`https://github.com/MrTypicalR/ha-myanimelist` as a custom repository (category Integration), download
MyAnimeList and restart Home Assistant.

By hand: copy `custom_components/myanimelist` to the `custom_components` folder of your Home Assistant
configuration and restart Home Assistant.

## Setup

1. Create an API client at [myanimelist.net/apiconfig](https://myanimelist.net/apiconfig) with
   **Create ID**. Choose App Type **web** and fill in `https://my.home-assistant.io/redirect/oauth` as App
   Redirect URL.
2. In Home Assistant go to **Settings > Devices & services > Add integration > MyAnimeList**. Enter the
   Client ID and Client Secret, and log in at MyAnimeList.

Options: update interval (default 15 minutes), English titles, and AniList broadcast times.

## Card

```yaml
type: custom:myanimelist-card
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
    entity_id: event.myanimelist_new_episode
actions:
  - action: notify.notify
    data:
      message: >-
        Episode {{ trigger.to_state.attributes.episode }} of
        {{ trigger.to_state.attributes.title }} is out.
```

## Notes

- MyAnimeList requires PKCE with the plain method for logging in; the integration handles that itself.
- Entities are found by the card through their translation key, so renaming them does not break the card.
- `tests/test_models.py` tests the calculations without Home Assistant (`python tests/test_models.py`), and
  `tests/card-preview.html` shows the card with made-up data.
- Not affiliated with MyAnimeList or AniList.
