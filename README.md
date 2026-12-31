# Anime Tracker for Home Assistant

<img src="custom_components/anime_tracker/brand/icon.png" alt="Anime Tracker icon" width="96" align="right">

An unofficial Home Assistant integration for your [MyAnimeList](https://myanimelist.net) lists: what you
are watching and reading, how far you are, when the next episodes air, what starts this season, new seasons of
what you watched, and your statistics. Mark episodes and chapters as done from the dashboard card, an
automation or a voice assistant, search and add new anime, and get push messages for new episodes, new seasons,
premieres and a weekly and yearly overview.

## Features

- **Sensors**: Watching (with the list the card uses), Episodes to watch, Next episode (timestamp), Completed,
  Plan to watch, On hold, Days watched, Episodes watched and Mean score. Dropped and Entries on list are
  there too, disabled by default.
- **This year**: the episodes you watched this year, with the time that took, the anime and manga you
  completed, the anime you watched most and your highest scores of the year. For the year you install the
  integration in, this is an estimate from the start and finish dates on your list (MyAnimeList does not
  keep a count per year); from the next year on it counts exactly.
- **Catch-up estimate**: for each anime you are at least 5 episodes behind on, the Watching list (and the card)
  says how many hours of it are left and around which date you are caught up at your own pace. The pace comes
  from the last weeks you watched it, or else from your start date; one new episode a week is taken into
  account for anime that are still airing.
- **Manga** (optional, on by default): Reading (with the list the card uses), Manga completed and Plan to read.
- **This season** (optional, on by default): the most popular anime that start this season, and which of them
  are on your list.
- **Your taste**: from the scores you gave, the integration works out which genres you like more or less than
  usual, and sorts This season by it (or by popularity, whichever you choose). A genre with only a few scores
  counts for less, and the average score on MyAnimeList counts a little too. A heart names the genres that make
  an anime fit; press it to see what you usually give them. You need at least 10 anime with a score. This is
  worked out in your own Home Assistant.
- **New seasons** (optional, on by default): sequels and new seasons of anime you completed or are watching,
  from this season and the next two, as AniList lists them. A season already on your Plan to watch list is
  still shown; one you are watching, completed or dropped is not.
- **Calendar** with the broadcasts of what you watch and the premieres of what you plan to watch.
- **Event entity** that fires once when a new episode of something on your Watching list has aired and you
  have not seen it yet. Handy for automations.
- **New-episode messages** (optional): a push message to the phones you choose, without writing an
  automation. Tapping it can open a dashboard page. The message has a **Watched ep N** button that marks the
  first episode you have not seen yet as watched (when you are behind, that is not the new one). Pressing it
  twice, or on a second phone, does nothing more. If MyAnimeList cannot be reached, you get a message.
- **New-season messages** (optional): a push message when a new season of an anime you watched shows up, with
  a **Plan to watch** button. The first time, one message lists what is known already.
- **Premiere messages** (optional): a push message on the day the first episode of something on your Plan to
  watch list is out, with a **Watched ep 1** button and a button that opens your streaming service.
- **Weekly overview** (optional): every Sunday at 20:00, how many episodes you watched (and how long that
  took) and how many manga chapters you read that week, with the anime you watched most. Nothing is sent for
  a week without any. On 31 December at 20:00 the same option sends your year: episodes, time, completed
  anime, most watched and highest scores.
- **Actions**: `anime_tracker.add_episode` (mark the next episode as watched; moves planned or paused anime to
  Watching and completes it after the last episode), `anime_tracker.set_list_status`,
  `anime_tracker.add_chapter` (the same for manga chapters), `anime_tracker.set_manga_list_status`,
  `anime_tracker.remove_anime` and `anime_tracker.remove_manga` (take it off your list on MyAnimeList, with your
  progress and score; this cannot be undone), `anime_tracker.get_list` (gives one part of your anime or manga list, with genres and
  scores, and the number under each status),
  `anime_tracker.search` (anime or manga by title, with your status for what is on your list) and
  `anime_tracker.get_suggestions` (what MyAnimeList suggests for you, leaving out what is on your list).
- **Dashboard card** `custom:anime-tracker-card`, loaded by the integration itself: covers, progress bars, a
  +1 button (with a small button under it to take it back), coming broadcasts, what you read, this season (with a button to put an anime on Plan to
  watch) and statistics. Every anime and manga has a status picker (Watching, Completed, On hold, Dropped,
  Plan to watch), with undo. The last choice, Remove, takes it off your list, after asking first. Under My list you see the rest of your list (Plan to watch, On hold, Dropped,
  Completed, and the same for manga), the most recently changed first. Filter it by genre, length, type and
  score, and sort it by your taste, average score, your own score, length, season or title. When you finish an anime or manga
  without a score, the card asks for one (1 to 10, or Later). Every anime and manga has a ★ button to give,
  change or remove your score. A search button finds any anime or manga and puts it on Plan to watch or Plan to
  read. A dice button answers "What to watch?" with a random anime from Plan to watch (only what is already
  out) or from the suggestions, with buttons to start watching it; it uses the same filter. New seasons show with their start date.
  Long anime you are behind on show the catch-up estimate. On 31 December and through January the card shows
  your year overview. It follows your theme and language (English and Dutch).
- **Broadcast times and streaming links from [AniList](https://anilist.co)** (optional). Only the MyAnimeList
  IDs of anime you watch or plan to watch are sent, without your user name. When this is off, the weekly
  broadcast slot from MyAnimeList is used. The streaming link of your favourite service comes first
  (Crunchyroll unless you choose another); services that only work in the United States go last when your
  Home Assistant is set to another country.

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

- Update interval (default 15 minutes), English titles, AniList broadcast times, and the streaming service
  whose link comes first (default Crunchyroll; empty keeps AniList's order).
- Manga list, Anime of this season and New seasons (all on by default). Switching one off removes its sensors.
- Message for a new episode: switch it on, choose the phones (with the Home Assistant app), and optionally a
  page to open when the message is tapped, such as `/lovelace/anime`. The message is in English:
  "Frieren: episode 5 is out."
- Message for a new season, Message when something on Plan to watch starts, and Weekly and yearly overview
  (all off by default) go to the same phones. In English too: "Frieren Season 2 starts Jan 16. You watched
  Frieren.", "Frieren has started: episode 1 is out. Watch it on Crunchyroll." and "5 episodes watched
  (2.0 hours)."


## Card

```yaml
type: custom:anime-tracker-card
title: Anime          # optional; empty hides it
max_items: 12         # titles under Watching
upcoming_days: 7      # days under Coming up
season_items: 12      # anime under This season (those on your list come first)
season_sort: taste    # or popular; you can switch in the card too
show_stats: true
show_watching: true
show_upcoming: true
show_reading: true    # hidden when you read nothing
show_list: true       # My list, with the search and What to watch? buttons
show_new_seasons: true  # hidden when there are none
show_season: true
show_year: true       # on 31 December and in January; 'always' shows this year all year round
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
  AniList, without your user name. For New seasons only the season and year are sent (AniList gives the
  anime of that season and the anime that come before them); which of them you watched is worked out in your
  own Home Assistant. Nothing is sent anywhere else.
- Search terms go to MyAnimeList, with your own login, like a search on its website.
- For the weekly and yearly overview and the catch-up pace, the integration keeps the number of episodes and
  chapters per anime and manga at the start of the week and of the year, the episodes per anime of the last 8
  weeks, and last year's overview, in Home Assistant's storage. Nothing else; it is removed with the
  integration.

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
