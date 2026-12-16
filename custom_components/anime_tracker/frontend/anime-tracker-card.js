/*
 * Anime Tracker card for Home Assistant.
 *
 * Comes with the Anime Tracker integration, which loads it on every dashboard: no resource has
 * to be added. It finds the integration's entities by their translation key, so renamed
 * entities keep working.
 *
 *   type: custom:anime-tracker-card
 *   title: Anime          (optional; empty hides it)
 *   max_items: 12         (optional) titles under Watching
 *   upcoming_days: 7      (optional) days under Coming up
 *   season_items: 12      (optional) anime under This season
 *   show_stats, show_watching, show_upcoming, show_reading, show_season: true | false
 *   entry_id: ...         (optional) which account, when there are several
 */

const VERSION = '0.5.0';
const DOMAIN = 'anime_tracker';

const STRINGS = {
  en: {
    title: 'Anime',
    watching: 'Watching',
    upcoming: 'Coming up',
    nothing_watching: 'Nothing on your Watching list.',
    nothing_upcoming: 'No broadcasts in the next {n} days.',
    ep: 'Ep. {n}',
    ep_of: 'Ep. {n} of {t}',
    new_n: '{n} new',
    left_n: '{n} to go',
    next: 'Ep. {e} · {when}',
    next_slot: 'Next: {when}',
    on_air: 'Airing now',
    live: 'Live',
    today: 'today',
    tomorrow: 'tomorrow',
    Today: 'Today',
    Tomorrow: 'Tomorrow',
    premiere: 'Premiere',
    rewatch: 'Rewatch',
    your_score: 'Your score',
    days: 'Days',
    episodes: 'Episodes',
    mean: 'Mean score',
    completed: 'Completed',
    plan: 'Plan to watch',
    watched_toast: '{title}: episode {n} watched',
    completed_toast: '{title} completed',
    undo: 'Undo',
    undone: 'Undone',
    add_label: 'Mark episode {n} of {title} as watched',
    more: 'All {n} on MyAnimeList',
    not_found: 'Anime Tracker was not found. Add the Anime Tracker integration first.',
    unavailable: 'MyAnimeList cannot be reached right now.',
    cfg_title: 'Title',
    cfg_max_items: 'Titles under Watching',
    cfg_upcoming_days: 'Days under Coming up',
    cfg_show_stats: 'Statistics',
    cfg_show_watching: 'Watching',
    cfg_show_upcoming: 'Coming up',
    cfg_entry_id: 'Account (only with several)',
    cfg_season_items: 'Anime under This season',
    cfg_show_reading: 'Reading',
    cfg_show_season: 'This season',
    reading: 'Reading',
    ch: 'Ch. {n}',
    ch_of: 'Ch. {n} of {t}',
    vol: 'Vol. {n}',
    vol_of: 'Vol. {n} of {t}',
    reread: 'Reread',
    chapter_toast: '{title}: chapter {n} read',
    manga_completed_toast: '{title} completed',
    chapter_label: 'Mark chapter {n} of {title} as read',
    more_manga: 'All {n} on MyAnimeList',
    season: 'This season',
    seasons: { winter: 'Winter', spring: 'Spring', summer: 'Summer', fall: 'Fall' },
    season_more: 'The whole season on MyAnimeList',
    nothing_season: 'MyAnimeList has no anime for this season yet.',
    eps: '{n} eps',
    movie: 'Movie',
    plan_label: 'Add {title} to Plan to watch',
    planned_toast: '{title} is on Plan to watch',
    status_anime: { watching: 'Watching', completed: 'Completed', on_hold: 'On hold', dropped: 'Dropped', plan_to_watch: 'Plan to watch' },
    status_manga: { reading: 'Reading', completed: 'Completed', on_hold: 'On hold', dropped: 'Dropped', plan_to_read: 'Plan to read' },
    status_label: 'Status of {title}',
    status_toast: '{title} is now on {status}',
    my_list: 'My list',
    anime: 'Anime',
    manga: 'Manga',
    show_more: 'Show more',
    list_empty: 'Nothing under {status}.',
    list_loading: 'Loading…',
    list_failed: 'The list could not be loaded.',
    cfg_show_list: 'My list',
    rate_done_anime: 'Completed!',
    rate_done_manga: 'Finished!',
    rate_title: 'Your score',
    rate_question: 'What score do you give {title}?',
    rate_hint: '1 = appalling · 10 = masterpiece',
    score_names: ['Appalling', 'Horrible', 'Very bad', 'Bad', 'Average', 'Fine', 'Good', 'Very good', 'Great', 'Masterpiece'],
    scores: 'Score',
    rate_later: 'Later',
    rate_clear: 'Remove score',
    rate_add: 'Rate',
    rate_add_label: 'Give {title} a score',
    rate_change_label: 'Change the score of {title}',
    rated_toast: '{title}: score {n}',
    rate_cleared: '{title}: score removed',
  },
  nl: {
    title: 'Anime',
    watching: 'Aan het kijken',
    upcoming: 'Binnenkort',
    nothing_watching: 'Je kijkt nu niets.',
    nothing_upcoming: 'Geen uitzendingen in de komende {n} dagen.',
    ep: 'Afl. {n}',
    ep_of: 'Afl. {n} van {t}',
    new_n: '{n} nieuw',
    left_n: 'nog {n}',
    next: 'Afl. {e} · {when}',
    next_slot: 'Volgende: {when}',
    on_air: 'Wordt nu uitgezonden',
    live: 'Nu',
    today: 'vandaag',
    tomorrow: 'morgen',
    Today: 'Vandaag',
    Tomorrow: 'Morgen',
    premiere: 'Première',
    rewatch: 'Opnieuw',
    your_score: 'Jouw score',
    days: 'Dagen',
    episodes: 'Afleveringen',
    mean: 'Gem. score',
    completed: 'Voltooid',
    plan: 'Wil ik zien',
    watched_toast: '{title}: aflevering {n} gekeken',
    completed_toast: '{title} voltooid',
    undo: 'Ongedaan maken',
    undone: 'Teruggezet',
    add_label: 'Aflevering {n} van {title} gekeken',
    more: 'Alle {n} op MyAnimeList',
    not_found: 'Anime Tracker niet gevonden. Voeg eerst de integratie Anime Tracker toe.',
    unavailable: 'MyAnimeList is nu niet bereikbaar.',
    cfg_title: 'Titel',
    cfg_max_items: 'Titels onder Aan het kijken',
    cfg_upcoming_days: 'Dagen onder Binnenkort',
    cfg_show_stats: 'Statistieken',
    cfg_show_watching: 'Aan het kijken',
    cfg_show_upcoming: 'Binnenkort',
    cfg_entry_id: 'Account (alleen bij meerdere)',
    cfg_season_items: 'Anime onder Dit seizoen',
    cfg_show_reading: 'Aan het lezen',
    cfg_show_season: 'Dit seizoen',
    reading: 'Aan het lezen',
    ch: 'Hfst. {n}',
    ch_of: 'Hfst. {n} van {t}',
    vol: 'Deel {n}',
    vol_of: 'Deel {n} van {t}',
    reread: 'Opnieuw',
    chapter_toast: '{title}: hoofdstuk {n} gelezen',
    manga_completed_toast: '{title} uitgelezen',
    chapter_label: 'Hoofdstuk {n} van {title} gelezen',
    more_manga: 'Alle {n} op MyAnimeList',
    season: 'Dit seizoen',
    seasons: { winter: 'Winter', spring: 'Lente', summer: 'Zomer', fall: 'Herfst' },
    season_more: 'Het hele seizoen op MyAnimeList',
    nothing_season: 'MyAnimeList heeft nog geen anime voor dit seizoen.',
    eps: '{n} afl.',
    movie: 'Film',
    plan_label: 'Zet {title} op Wil ik zien',
    planned_toast: '{title} staat op Wil ik zien',
    status_anime: { watching: 'Aan het kijken', completed: 'Voltooid', on_hold: 'Gepauzeerd', dropped: 'Gestopt', plan_to_watch: 'Wil ik zien' },
    status_manga: { reading: 'Aan het lezen', completed: 'Uitgelezen', on_hold: 'Gepauzeerd', dropped: 'Gestopt', plan_to_read: 'Wil ik lezen' },
    status_label: 'Status van {title}',
    status_toast: '{title} staat nu op {status}',
    my_list: 'Mijn lijst',
    anime: 'Anime',
    manga: 'Manga',
    show_more: 'Meer tonen',
    list_empty: 'Niets onder {status}.',
    list_loading: 'Laden…',
    list_failed: 'De lijst kon niet worden geladen.',
    cfg_show_list: 'Mijn lijst',
    rate_done_anime: 'Voltooid!',
    rate_done_manga: 'Uitgelezen!',
    rate_title: 'Jouw cijfer',
    rate_question: 'Welk cijfer geef je {title}?',
    rate_hint: '1 = verschrikkelijk · 10 = meesterwerk',
    score_names: ['Verschrikkelijk', 'Vreselijk', 'Heel slecht', 'Slecht', 'Gemiddeld', 'Redelijk', 'Goed', 'Heel goed', 'Geweldig', 'Meesterwerk'],
    scores: 'Cijfer',
    rate_later: 'Later',
    rate_clear: 'Cijfer wissen',
    rate_add: 'Cijfer geven',
    rate_add_label: 'Geef {title} een cijfer',
    rate_change_label: 'Cijfer van {title} wijzigen',
    rated_toast: '{title}: cijfer {n}',
    rate_cleared: '{title}: cijfer gewist',
  },
};

// The parts of the list under My list; Watching and Reading have their own section.
const LIST_TABS = {
  anime: ['plan_to_watch', 'on_hold', 'dropped', 'completed'],
  manga: ['plan_to_read', 'on_hold', 'dropped', 'completed'],
};
// The sensors whose change means the list itself changed.
const LIST_SENSORS = ['watching', 'completed', 'plan_to_watch', 'on_hold', 'dropped', 'total_entries', 'reading', 'manga_completed', 'plan_to_read'];

const strings = (lang) => STRINGS[String(lang || 'en').toLowerCase().startsWith('nl') ? 'nl' : 'en'];
const esc = (value) =>
  String(value ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const httpsUrl = (value) => (typeof value === 'string' && /^https:\/\//i.test(value) ? value : '');
const fill = (text, vars) => text.replace(/\{(\w+)\}/g, (_, key) => String(vars[key] ?? ''));
const DAY = 864e5;
// Number formats of the Home Assistant profile; 'language' follows the language, 'system' the browser.
const NUMBER_LOCALES = { comma_decimal: 'en-US', decimal_comma: 'de-DE', space_comma: 'fr-FR' };

const clockOptions = (format) => {
  if (format === '24') return { hourCycle: 'h23' };
  if (format === '12') return { hour12: true };
  if (format === 'system') {
    const cycle = new Intl.DateTimeFormat(undefined, { hour: 'numeric' }).resolvedOptions().hourCycle;
    return cycle === 'h11' || cycle === 'h12' ? { hour12: true } : { hourCycle: 'h23' };
  }
  return {};
};

/* Dates and numbers in the language, time zone and clock style of the user. */
class Fmt {
  constructor(hass) {
    const locale = hass.locale || {};
    this.lang = locale.language || hass.language || 'en';
    this.t = strings(this.lang);
    const zone = locale.time_zone === 'server' && hass.config?.time_zone ? { timeZone: hass.config.time_zone } : {};
    this._numberLang = locale.number_format === 'system' ? undefined : NUMBER_LOCALES[locale.number_format] || this.lang;
    this._grouping = locale.number_format !== 'none';
    this._time = new Intl.DateTimeFormat(this.lang, { hour: 'numeric', minute: '2-digit', ...clockOptions(locale.time_format), ...zone });
    this._weekday = new Intl.DateTimeFormat(this.lang, { weekday: 'short', ...zone });
    this._date = new Intl.DateTimeFormat(this.lang, { weekday: 'short', day: 'numeric', month: 'short', ...zone });
    this._key = new Intl.DateTimeFormat('en-CA', { year: 'numeric', month: '2-digit', day: '2-digit', ...zone });
    this._relative = new Intl.RelativeTimeFormat(this.lang, { numeric: 'always', style: 'short' });
  }

  time(date) {
    return this._time.format(date);
  }

  dayKey(date) {
    return this._key.format(date);
  }

  number(value, digits) {
    return new Intl.NumberFormat(this._numberLang, {
      minimumFractionDigits: digits,
      maximumFractionDigits: digits,
      useGrouping: this._grouping,
    }).format(value);
  }

  /* Today and tomorrow as day keys. Tomorrow is the first day after today within 23 to 25 hours,
     so it is also right on the days that daylight saving time starts or ends. */
  days() {
    const now = Date.now();
    const today = this.dayKey(new Date(now));
    const later = [23, 24, 25].map((hours) => this.dayKey(new Date(now + hours * 36e5))).filter((key) => key > today);
    return { today, tomorrow: later.sort()[0] };
  }

  dayLabel(date) {
    const key = this.dayKey(date);
    const { today, tomorrow } = this.days();
    if (key === today) return this.t.Today;
    if (key === tomorrow) return this.t.Tomorrow;
    return this._date.format(date);
  }

  when(date) {
    const diff = date.getTime() - Date.now();
    if (diff < 36e5) return this._relative.format(Math.max(1, Math.round(diff / 6e4)), 'minute');
    const key = this.dayKey(date);
    const { today, tomorrow } = this.days();
    if (key === today) return `${this.t.today} ${this.time(date)}`;
    if (key === tomorrow) return `${this.t.tomorrow} ${this.time(date)}`;
    if (diff < 6 * DAY) return `${this._weekday.format(date)} ${this.time(date)}`;
    return this._date.format(date);
  }
}

const CSS = `
  :host { display: block; --tracker-tile: color-mix(in srgb, var(--primary-text-color) 6%, transparent); }
  [hidden] { display: none !important; }
  ha-card { overflow: hidden; }
  a { -webkit-tap-highlight-color: transparent; }
  .wrap { padding: 16px; display: flex; flex-direction: column; gap: 18px; }
  .head { display: flex; align-items: center; gap: 12px; }
  .logo { width: 40px; height: 40px; flex: none; border-radius: 12px; display: grid; place-items: center;
    background: color-mix(in srgb, var(--primary-color) 15%, transparent); color: var(--primary-color); }
  .title { font-size: 18px; font-weight: 600; line-height: 1.3; color: var(--primary-text-color); }
  .user { font-size: 13px; color: var(--secondary-text-color); text-decoration: none; }
  .user:hover, .name:hover, .slot-title:hover, .more:hover { text-decoration: underline; }
  .stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(88px, 1fr)); gap: 8px; }
  .stat { background: var(--tracker-tile); border-radius: 12px; padding: 10px 12px; min-width: 0; }
  .stat-value { font-size: 20px; font-weight: 600; line-height: 1.2; color: var(--primary-text-color); font-variant-numeric: tabular-nums; }
  .stat-label { font-size: 12px; color: var(--secondary-text-color); margin-top: 2px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  section { display: flex; flex-direction: column; gap: 8px; }
  h2 { margin: 0; font-size: 14px; font-weight: 600; color: var(--primary-text-color); display: flex; align-items: center; gap: 8px; }
  .count { font-size: 12px; font-weight: 500; color: var(--secondary-text-color); background: var(--tracker-tile);
    border-radius: 999px; padding: 1px 8px; font-variant-numeric: tabular-nums; }
  .list { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 320px), 1fr)); gap: 8px; }
  .item { display: flex; align-items: center; gap: 12px; padding: 8px; border-radius: 14px; background: var(--tracker-tile); min-width: 0; }
  .item.has-new { box-shadow: inset 3px 0 0 var(--accent-color, var(--primary-color)); }
  .cover { flex: none; width: 56px; aspect-ratio: 2 / 3; border-radius: 8px; overflow: hidden; background: var(--divider-color);
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.2); }
  .cover img { width: 100%; height: 100%; object-fit: cover; display: block; }
  .body { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 5px; }
  .name { color: var(--primary-text-color); font-size: 14px; font-weight: 600; line-height: 1.3; text-decoration: none;
    display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
  .meta { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; font-size: 12px; color: var(--secondary-text-color);
    font-variant-numeric: tabular-nums; }
  .score { color: var(--secondary-text-color); white-space: nowrap; }
  .pill { border-radius: 999px; padding: 1px 7px; font-size: 11px; font-weight: 600; border: 1px solid var(--divider-color); white-space: nowrap; }
  .pill.new { border-color: transparent; background: var(--accent-color, var(--primary-color));
    color: var(--text-accent-color, var(--text-primary-color, #fff)); }
  .pill.premiere { border-color: transparent; background: color-mix(in srgb, var(--primary-color) 18%, transparent); color: var(--primary-color); }
  .bar { position: relative; height: 6px; border-radius: 3px; overflow: hidden;
    background: color-mix(in srgb, var(--secondary-text-color) 18%, transparent); }
  .bar span { position: absolute; top: 0; bottom: 0; left: 0; border-radius: 3px; }
  .bar .aired { background: color-mix(in srgb, var(--primary-color) 35%, transparent); }
  .bar .seen { background: var(--primary-color); }
  .foot { display: flex; align-items: center; justify-content: space-between; gap: 8px; font-size: 12px;
    color: var(--secondary-text-color); min-height: 18px; }
  .next { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .next.live, .time.live { color: var(--error-color, #db4437); font-weight: 600; }
  .stream { display: inline-flex; align-items: center; gap: 3px; flex: none; color: var(--primary-color); text-decoration: none; white-space: nowrap; }
  .stream ha-icon { --mdc-icon-size: 16px; }
  .add { flex: none; width: 44px; height: 44px; border: none; border-radius: 50%; cursor: pointer; display: grid; place-items: center;
    background: var(--primary-color); color: var(--text-primary-color, #fff); font: 700 15px/1 var(--ha-font-family-body, inherit);
    transition: transform 0.1s ease, opacity 0.2s ease; }
  .add:hover { filter: brightness(1.08); }
  .add:active { transform: scale(0.94); }
  .add:disabled { opacity: 0.6; cursor: default; }
  .add:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 2px; }
  .spin { width: 16px; height: 16px; border: 2px solid currentColor; border-right-color: transparent; border-radius: 50%;
    animation: spin 0.8s linear infinite; }
  @keyframes spin { to { transform: rotate(360deg); } }
  @media (prefers-reduced-motion: reduce) { .spin { animation-duration: 2s; } .add, .plan { transition: none; } }
  .more { font-size: 13px; color: var(--primary-color); text-decoration: none; align-self: flex-start; }
  .days { display: flex; flex-direction: column; gap: 12px; }
  .day-label { font-size: 12px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.04em; color: var(--secondary-text-color);
    margin-bottom: 2px; }
  .slot { display: flex; align-items: center; gap: 10px; padding: 4px 0; min-width: 0; }
  .time { flex: none; min-width: 48px; font-size: 13px; color: var(--secondary-text-color); font-variant-numeric: tabular-nums; }
  .thumb { flex: none; width: 28px; height: 40px; border-radius: 4px; object-fit: cover; background: var(--divider-color); }
  .slot-main { flex: 1; min-width: 0; display: flex; align-items: center; gap: 6px; }
  .slot-title { flex: 0 1 auto; min-width: 0; color: var(--primary-text-color); font-size: 14px; text-decoration: none;
    overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .ep { flex: none; font-size: 13px; color: var(--secondary-text-color); font-variant-numeric: tabular-nums; }
  .empty { font-size: 14px; color: var(--secondary-text-color); }
  .season { display: grid; grid-template-columns: repeat(auto-fill, minmax(104px, 1fr)); gap: 12px 10px; }
  .tile { display: flex; flex-direction: column; gap: 4px; min-width: 0; }
  .poster-wrap { position: relative; }
  .poster { display: block; aspect-ratio: 2 / 3; border-radius: 10px; overflow: hidden; background: var(--divider-color);
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.2); }
  .poster img { width: 100%; height: 100%; object-fit: cover; display: block; }
  .badge { position: absolute; left: 6px; top: 6px; max-width: calc(100% - 12px); border-radius: 999px; padding: 1px 7px;
    font-size: 11px; font-weight: 600; background: var(--primary-color); color: var(--text-primary-color, #fff);
    overflow: hidden; text-overflow: ellipsis; white-space: nowrap; box-shadow: 0 1px 3px rgba(0, 0, 0, 0.3); }
  .plan { position: absolute; right: 6px; bottom: 6px; width: 40px; height: 40px; border: none; border-radius: 50%; cursor: pointer;
    display: grid; place-items: center; background: var(--card-background-color, #fff); color: var(--primary-color);
    box-shadow: 0 1px 4px rgba(0, 0, 0, 0.35); transition: transform 0.1s ease; }
  .plan ha-icon { --mdc-icon-size: 22px; }
  .plan:active { transform: scale(0.94); }
  .plan:disabled { opacity: 0.7; cursor: default; }
  .plan:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 2px; }
  .tile-title { font-size: 13px; font-weight: 600; line-height: 1.3; color: var(--primary-text-color); text-decoration: none;
    display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
  .tile-title:hover { text-decoration: underline; }
  .tile-meta { font-size: 12px; color: var(--secondary-text-color); font-variant-numeric: tabular-nums;
    overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .status-wrap { position: relative; display: inline-flex; align-items: center; max-width: 100%; min-width: 0; }
  .status-wrap::after { content: ''; position: absolute; right: 10px; top: 50%; width: 5px; height: 5px; margin-top: -4px;
    border-right: 1.5px solid currentColor; border-bottom: 1.5px solid currentColor; transform: rotate(45deg); pointer-events: none;
    color: var(--secondary-text-color); }
  select.status { appearance: none; -webkit-appearance: none; margin: 0; max-width: 100%; min-width: 0; min-height: 28px; cursor: pointer;
    font: inherit; font-size: 12px; font-weight: 500; line-height: 1.2; color: var(--primary-text-color); background: transparent;
    border: 1px solid var(--divider-color); border-radius: 999px; padding: 4px 24px 4px 10px; text-overflow: ellipsis; }
  select.status:hover { border-color: var(--secondary-text-color); }
  select.status:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 1px; }
  select.status:disabled { opacity: 0.6; cursor: default; }
  select.status option { color: var(--primary-text-color); background: var(--card-background-color, #fff); }
  .status-wrap.on-tile { position: absolute; left: 6px; top: 6px; max-width: calc(100% - 12px); }
  .status-wrap.on-tile::after { color: var(--text-primary-color, #fff); }
  .on-tile select.status { min-height: 24px; padding: 2px 20px 2px 8px; font-size: 11px; font-weight: 600; border-color: transparent;
    background: var(--primary-color); color: var(--text-primary-color, #fff); box-shadow: 0 1px 3px rgba(0, 0, 0, 0.3); }
  .on-tile select.status option { color: var(--primary-text-color); }
  .list-head { display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap; }
  .media { display: inline-flex; padding: 2px; border-radius: 999px; background: var(--tracker-tile); }
  .media button { border: none; background: transparent; color: var(--secondary-text-color); font: inherit; font-size: 12px; font-weight: 600;
    border-radius: 999px; padding: 5px 12px; min-height: 28px; cursor: pointer; }
  .media button[aria-pressed='true'] { background: var(--card-background-color, #fff); color: var(--primary-text-color);
    box-shadow: 0 1px 2px rgba(0, 0, 0, 0.2); }
  .tabs { display: flex; flex-wrap: wrap; gap: 6px; }
  .tab { display: inline-flex; align-items: center; gap: 6px; min-height: 32px; padding: 4px 12px; border-radius: 999px; cursor: pointer;
    border: 1px solid var(--divider-color); background: transparent; color: var(--primary-text-color); font: inherit; font-size: 13px; }
  .tab .n { font-size: 12px; color: var(--secondary-text-color); font-variant-numeric: tabular-nums; }
  .tab[aria-pressed='true'] { background: var(--primary-color); border-color: transparent; color: var(--text-primary-color, #fff); }
  .tab[aria-pressed='true'] .n { color: inherit; opacity: 0.85; }
  .tab:focus-visible, .media button:focus-visible, .more-btn:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 2px; }
  .more-btn { align-self: flex-start; border: none; background: none; padding: 6px 0; cursor: pointer; font: inherit; font-size: 13px;
    color: var(--primary-color); }
  .more-btn:hover { text-decoration: underline; }
  .rate-btn { display: inline-flex; align-items: center; gap: 4px; min-height: 28px; padding: 3px 10px; border-radius: 999px; cursor: pointer;
    border: 1px solid var(--divider-color); background: transparent; color: var(--primary-text-color); font: inherit; font-size: 12px;
    font-weight: 500; white-space: nowrap; font-variant-numeric: tabular-nums; }
  .rate-btn.empty { color: var(--primary-color); border-color: color-mix(in srgb, var(--primary-color) 45%, transparent); }
  .rate-btn:hover { border-color: var(--primary-color); }
  .rate-btn:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 2px; }
  dialog.rate-dialog { border: none; border-radius: 24px; padding: 0; width: min(92vw, 400px); max-width: 92vw;
    background: var(--ha-card-background, var(--card-background-color, #fff)); color: var(--primary-text-color);
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.35); font-family: var(--ha-font-family-body, inherit); }
  dialog.rate-dialog::backdrop { background: rgba(0, 0, 0, 0.45); }
  .rate { padding: 20px; display: flex; flex-direction: column; gap: 16px; outline: none; }
  .rate-head { display: flex; align-items: center; gap: 14px; }
  .rate-cover { flex: none; width: 52px; aspect-ratio: 2 / 3; border-radius: 8px; object-fit: cover; background: var(--divider-color); }
  .rate-title { font-size: 18px; font-weight: 600; line-height: 1.3; }
  .rate-sub { font-size: 14px; line-height: 1.4; color: var(--secondary-text-color); margin-top: 2px; }
  .scores { display: grid; grid-template-columns: repeat(5, 1fr); gap: 8px; }
  .score-btn { min-height: 44px; border-radius: 12px; border: 1px solid var(--divider-color); background: transparent; cursor: pointer;
    color: var(--primary-text-color); font-family: inherit; font-size: 16px; font-weight: 600; font-variant-numeric: tabular-nums;
    transition: transform 0.1s ease; }
  .score-btn:hover { border-color: var(--primary-color); }
  .score-btn:active { transform: scale(0.95); }
  .score-btn[aria-pressed='true'] { background: var(--primary-color); border-color: transparent; color: var(--text-primary-color, #fff); }
  .score-btn:focus-visible, .text-btn:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 2px; }
  .score-btn:disabled, .text-btn:disabled { opacity: 0.6; cursor: default; }
  .rate-hint { min-height: 18px; text-align: center; font-size: 13px; color: var(--secondary-text-color); }
  .rate-actions { display: flex; justify-content: flex-end; flex-wrap: wrap; gap: 4px; }
  .text-btn { min-height: 36px; padding: 8px 14px; border: none; border-radius: 999px; background: transparent; cursor: pointer;
    color: var(--primary-color); font-family: inherit; font-size: 14px; font-weight: 500; }
  .text-btn:hover { background: color-mix(in srgb, var(--primary-color) 10%, transparent); }
  @media (prefers-reduced-motion: reduce) { .score-btn { transition: none; } }
  .notice { font-size: 14px; padding: 10px 12px; border-radius: 12px; color: var(--primary-text-color);
    background: color-mix(in srgb, var(--warning-color, #ffa600) 15%, transparent); }
`;

class AnimeTrackerCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: 'open' });
    // The card is drawn into .main; the score dialog lives next to it, so a redraw does not close it.
    this.shadowRoot.innerHTML = `<style>${CSS}</style><div class="main"></div><dialog class="rate-dialog"></dialog>`;
    this._main = this.shadowRoot.querySelector('.main');
    this._dialog = this.shadowRoot.querySelector('dialog');
    this._dialog.addEventListener('close', () => {
      this._rating = null;
    });
    // A click on the dimmed backdrop closes the dialog; the content fills the dialog itself.
    this._dialog.addEventListener('click', (event) => {
      if (event.target === this._dialog) this._dialog.close();
    });
    this._dialog.addEventListener('pointerover', (event) => this._hintScore(event));
    this._dialog.addEventListener('focusin', (event) => this._hintScore(event));
    this._dialog.addEventListener('pointerleave', () => this._hintScore(null));
    this._rating = null;
    this._pending = new Set();
    this._signature = '';
    this._items = [];
    this._manga = [];
    this._season = [];
    this._list = { media: 'anime', status: 'plan_to_watch', shown: 0, data: null, key: '', loading: '', failed: false };
    this.shadowRoot.addEventListener('click', (event) => this._onClick(event));
    this.shadowRoot.addEventListener('change', (event) => this._onChange(event));
  }

  static getStubConfig() {
    return {};
  }

  static getConfigForm() {
    const lang = document.querySelector('home-assistant')?.hass?.locale?.language || document.documentElement.lang || navigator.language;
    const t = strings(lang);
    return {
      schema: [
        { name: 'title', default: t.title, selector: { text: {} } },
        {
          type: 'grid',
          name: '',
          schema: [
            { name: 'max_items', default: 12, selector: { number: { min: 1, max: 50, mode: 'box' } } },
            { name: 'upcoming_days', default: 7, selector: { number: { min: 1, max: 14, mode: 'box' } } },
            { name: 'season_items', default: 12, selector: { number: { min: 1, max: 30, mode: 'box' } } },
          ],
        },
        {
          type: 'grid',
          name: '',
          schema: [
            { name: 'show_stats', default: true, selector: { boolean: {} } },
            { name: 'show_watching', default: true, selector: { boolean: {} } },
            { name: 'show_upcoming', default: true, selector: { boolean: {} } },
            { name: 'show_reading', default: true, selector: { boolean: {} } },
            { name: 'show_list', default: true, selector: { boolean: {} } },
            { name: 'show_season', default: true, selector: { boolean: {} } },
          ],
        },
        { name: 'entry_id', selector: { config_entry: { integration: DOMAIN } } },
      ],
      computeLabel: (schema) => t[`cfg_${schema.name}`] || schema.name,
    };
  }

  setConfig(config) {
    this._config = {
      max_items: 12,
      upcoming_days: 7,
      season_items: 12,
      show_stats: true,
      show_watching: true,
      show_upcoming: true,
      show_reading: true,
      show_list: true,
      show_season: true,
      ...(config || {}),
    };
    this._signature = '';
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    this._render();
  }

  connectedCallback() {
    clearInterval(this._timer);
    this._timer = setInterval(() => this._tick(), 30000);
    this._render(true);
  }

  disconnectedCallback() {
    clearInterval(this._timer);
    this._timer = undefined;
  }

  getCardSize() {
    return 8;
  }

  getGridOptions() {
    return { columns: 12, min_columns: 6 };
  }

  /* The entity IDs of one account, by translation key. */
  _find() {
    const hass = this._hass;
    if (this._groupsOf !== hass.entities) {
      const groups = {};
      for (const reg of Object.values(hass.entities || {})) {
        if (reg.platform !== DOMAIN || !reg.translation_key) continue;
        (groups[reg.device_id || reg.entity_id] ||= {})[reg.translation_key] = reg.entity_id;
      }
      this._groups = Object.values(groups);
      this._groupsOf = hass.entities;
    }
    const wanted = this._config.entry_id;
    for (const keys of this._groups) {
      const watching = keys.watching && hass.states[keys.watching];
      if (!watching) continue;
      if (wanted && watching.attributes.config_entry_id !== wanted) continue;
      return keys;
    }
    return null;
  }

  _render(force = false) {
    if (!this._hass || !this._config) return;
    const keys = this._find();
    const signature = JSON.stringify([
      this._hass.locale,
      this._config,
      keys,
      keys ? Object.values(keys).map((id) => this._hass.states[id]?.last_updated) : null,
      [...this._pending],
      [this._list.media, this._list.status, this._list.shown, this._list.key, this._list.loading, this._list.failed],
    ]);
    if (!force && signature === this._signature) return;
    this._signature = signature;

    const fmt = new Fmt(this._hass);
    const t = fmt.t;
    this._fmt = fmt;
    this._renderedDay = fmt.dayKey(new Date());
    this._renderedAt = Date.now();

    if (!keys) {
      this._items = [];
      this._manga = [];
      this._season = [];
      this._main.innerHTML = `<ha-card><div class="wrap"><div class="empty">${esc(t.not_found)}</div></div></ha-card>`;
      return;
    }

    const watchingState = this._hass.states[keys.watching];
    const attrs = watchingState.attributes || {};
    const items = Array.isArray(attrs.items) ? attrs.items : [];
    this._items = items;
    this._entryId = attrs.config_entry_id;

    const title = this._config.title ?? t.title;
    const profile = httpsUrl(attrs.profile_url);
    const header = `
      <div class="head">
        <div class="logo"><ha-icon icon="mdi:television-play"></ha-icon></div>
        <div>
          ${title ? `<div class="title">${esc(title)}</div>` : ''}
          ${attrs.user ? `<a class="user" href="${esc(profile)}" target="_blank" rel="noreferrer">${esc(attrs.user)}</a>` : ''}
        </div>
      </div>`;

    const sections = [];
    if (watchingState.state === 'unavailable') {
      sections.push(`<div class="notice">${esc(t.unavailable)}</div>`);
    } else {
      if (this._config.show_stats !== false) sections.push(this._stats(keys, fmt));
      if (this._config.show_watching !== false) sections.push(this._watching(items, attrs, fmt));
      if (this._config.show_upcoming !== false) sections.push(this._upcoming(keys, fmt));
      if (this._config.show_reading !== false) sections.push(this._reading(keys, attrs, fmt));
      if (this._config.show_list !== false) sections.push(this._myList(keys, fmt));
      if (this._config.show_season !== false) sections.push(this._seasonSection(keys, fmt));
    }
    this._main.innerHTML = `<ha-card><div class="wrap">${header}${sections.join('')}</div></ha-card>`;
    this._hideBrokenImages();
    this._updateTimes();
  }

  /* A cover that does not load leaves the plain placeholder instead of a broken-image icon. */
  _hideBrokenImages(root = this._main) {
    // Only the error event: some browsers report lazy images that have not loaded yet as complete.
    for (const img of root.querySelectorAll('img')) {
      img.addEventListener('error', () => img.remove(), { once: true });
    }
  }

  _stats(keys, fmt) {
    const t = fmt.t;
    const cell = (key, label, digits) => {
      const state = keys[key] && this._hass.states[keys[key]];
      const value = state ? Number(state.state) : NaN;
      if (!state || state.state === '' || !Number.isFinite(value)) return '';
      return `<div class="stat"><div class="stat-value">${esc(fmt.number(value, digits))}</div><div class="stat-label">${esc(label)}</div></div>`;
    };
    const html =
      cell('days_watched', t.days, 1) +
      cell('episodes_watched', t.episodes, 0) +
      cell('mean_score', t.mean, 2) +
      cell('completed', t.completed, 0) +
      cell('plan_to_watch', t.plan, 0);
    return html ? `<div class="stats">${html}</div>` : '';
  }

  _watching(items, attrs, fmt) {
    const t = fmt.t;
    const max = Math.max(1, Number(this._config.max_items) || 12);
    const rows = items.slice(0, max).map((item) => this._item(item, fmt)).join('');
    const more =
      items.length > max && attrs.user
        ? `<a class="more" href="https://myanimelist.net/animelist/${encodeURIComponent(attrs.user)}?status=1" target="_blank" rel="noreferrer">${esc(fill(t.more, { n: items.length }))}</a>`
        : '';
    return `
      <section>
        <h2>${esc(t.watching)}<span class="count">${items.length}</span></h2>
        ${rows ? `<div class="list">${rows}</div>` : `<div class="empty">${esc(t.nothing_watching)}</div>`}
        ${more}
      </section>`;
  }

  _item(item, fmt) {
    const t = fmt.t;
    const id = Number(item.id);
    const watched = Number(item.watched) || 0;
    const total = Number(item.total) || 0;
    const aired = item.aired == null ? null : Number(item.aired);
    const scale = total || (aired != null ? Math.max(aired, watched) : 0);
    const pct = (n) => (scale ? Math.min(100, Math.max(0, (n / scale) * 100)) : 0);
    const behind = Number(item.behind) || 0;
    const url = httpsUrl(item.url);
    const picture = httpsUrl(item.picture);
    const progress = total ? fill(t.ep_of, { n: watched, t: total }) : fill(t.ep, { n: watched });
    const score = Number(item.score) > 0 ? `<span class="score" title="${esc(t.your_score)}">★ ${esc(Number(item.score))}</span>` : '';
    const pills =
      (behind > 0 ? `<span class="pill new">${esc(fill(item.airing === 'currently_airing' ? t.new_n : t.left_n, { n: behind }))}</span>` : '') +
      (item.rewatching ? `<span class="pill">${esc(t.rewatch)}</span>` : '');
    const status = this._statusSelect('anime', item, t);
    const bar = scale
      ? `<div class="bar"><span class="aired" style="width:${aired != null ? pct(aired) : 0}%"></span><span class="seen" style="width:${pct(watched)}%"></span></div>`
      : '';
    const next = item.next_airing
      ? `<span class="next" data-at="${esc(item.next_airing)}" data-kind="next" data-ep="${esc(item.next_episode ?? '')}"></span>`
      : '<span></span>';
    const link = Array.isArray(item.streaming) ? item.streaming.find((s) => httpsUrl(s?.url)) : null;
    const stream = link
      ? `<a class="stream" href="${esc(httpsUrl(link.url))}" target="_blank" rel="noreferrer"><ha-icon icon="mdi:play-circle-outline"></ha-icon>${esc(link.site)}</a>`
      : '';
    const label = fill(t.add_label, { n: watched + 1, title: item.title });
    const pending = this._pending.has(`a${id}`);
    const button =
      total && watched >= total
        ? ''
        : `<button class="add" data-action="add" data-id="${id}" ${pending ? 'disabled' : ''} aria-label="${esc(label)}" title="${esc(label)}">${pending ? '<span class="spin"></span>' : '+1'}</button>`;
    return `
      <div class="item${behind > 0 ? ' has-new' : ''}">
        <a class="cover" href="${esc(url)}" target="_blank" rel="noreferrer" tabindex="-1" aria-hidden="true">${
          picture ? `<img src="${esc(picture)}" alt="" loading="lazy" referrerpolicy="no-referrer">` : ''
        }</a>
        <div class="body">
          <a class="name" href="${esc(url)}" target="_blank" rel="noreferrer">${esc(item.title)}</a>
          <div class="meta"><span>${esc(progress)}</span>${score}${pills}${status}</div>
          ${bar}
          <div class="foot">${next}${stream}</div>
        </div>
        ${button}
      </div>`;
  }

  _reading(keys, attrs, fmt) {
    const t = fmt.t;
    const state = keys.reading && this._hass.states[keys.reading];
    const items = Array.isArray(state?.attributes?.items) ? state.attributes.items : [];
    this._manga = items;
    if (!items.length) return '';
    const max = Math.max(1, Number(this._config.max_items) || 12);
    const rows = items.slice(0, max).map((item) => this._mangaItem(item, fmt)).join('');
    const more =
      items.length > max && attrs.user
        ? `<a class="more" href="https://myanimelist.net/mangalist/${encodeURIComponent(attrs.user)}?status=1" target="_blank" rel="noreferrer">${esc(fill(t.more_manga, { n: items.length }))}</a>`
        : '';
    return `
      <section>
        <h2>${esc(t.reading)}<span class="count">${items.length}</span></h2>
        <div class="list">${rows}</div>
        ${more}
      </section>`;
  }

  _mangaItem(item, fmt) {
    const t = fmt.t;
    const id = Number(item.id);
    const read = Number(item.chapters) || 0;
    const total = Number(item.total_chapters) || 0;
    const volumes = Number(item.volumes) || 0;
    const totalVolumes = Number(item.total_volumes) || 0;
    const url = httpsUrl(item.url);
    const picture = httpsUrl(item.picture);
    const progress = total ? fill(t.ch_of, { n: read, t: total }) : fill(t.ch, { n: read });
    const volumeText = totalVolumes ? fill(t.vol_of, { n: volumes, t: totalVolumes }) : volumes ? fill(t.vol, { n: volumes }) : '';
    const score = Number(item.score) > 0 ? `<span class="score" title="${esc(t.your_score)}">★ ${esc(Number(item.score))}</span>` : '';
    const pills = item.rereading ? `<span class="pill">${esc(t.reread)}</span>` : '';
    const status = this._statusSelect('manga', item, t);
    const bar = total
      ? `<div class="bar"><span class="seen" style="width:${Math.min(100, Math.max(0, (read / total) * 100))}%"></span></div>`
      : '';
    const label = fill(t.chapter_label, { n: read + 1, title: item.title });
    const pending = this._pending.has(`m${id}`);
    const button =
      total && read >= total
        ? ''
        : `<button class="add" data-action="chapter" data-id="${id}" ${pending ? 'disabled' : ''} aria-label="${esc(label)}" title="${esc(label)}">${pending ? '<span class="spin"></span>' : '+1'}</button>`;
    return `
      <div class="item">
        <a class="cover" href="${esc(url)}" target="_blank" rel="noreferrer" tabindex="-1" aria-hidden="true">${
          picture ? `<img src="${esc(picture)}" alt="" loading="lazy" referrerpolicy="no-referrer">` : ''
        }</a>
        <div class="body">
          <a class="name" href="${esc(url)}" target="_blank" rel="noreferrer">${esc(item.title)}</a>
          <div class="meta"><span>${esc(progress)}</span>${score}${pills}${status}</div>
          ${bar}
          ${volumeText ? `<div class="foot"><span>${esc(volumeText)}</span></div>` : ''}
        </div>
        ${button}
      </div>`;
  }

  _seasonSection(keys, fmt) {
    const t = fmt.t;
    const state = keys.season && this._hass.states[keys.season];
    if (!state || state.state === 'unavailable') {
      this._season = [];
      return '';
    }
    const attrs = state.attributes || {};
    const items = Array.isArray(attrs.items) ? attrs.items : [];
    this._season = items;
    const max = Math.max(1, Number(this._config.season_items) || 12);
    // Anime on your list first, then the most popular others, in the order MyAnimeList gives.
    const shown = [...items.filter((item) => item.status), ...items.filter((item) => !item.status)].slice(0, Math.max(max, items.filter((item) => item.status).length));
    const name = t.seasons[attrs.season] ? `${t.seasons[attrs.season]} ${attrs.year}` : '';
    const link = httpsUrl(attrs.url);
    const body = shown.length
      ? `<div class="season">${shown.map((item) => this._tile(item, fmt)).join('')}</div>`
      : `<div class="empty">${esc(t.nothing_season)}</div>`;
    return `
      <section>
        <h2>${esc(t.season)}${name ? `<span class="count">${esc(name)}</span>` : ''}</h2>
        ${body}
        ${link ? `<a class="more" href="${esc(link)}" target="_blank" rel="noreferrer">${esc(t.season_more)}</a>` : ''}
      </section>`;
  }

  _tile(item, fmt) {
    const t = fmt.t;
    const id = Number(item.id);
    const url = httpsUrl(item.url);
    const picture = httpsUrl(item.picture);
    const type = item.media_type === 'movie' ? t.movie : String(item.media_type || '').replace('_', ' ').toUpperCase();
    const meta = [
      Number(item.mean) > 0 ? `★ ${fmt.number(Number(item.mean), 2)}` : '',
      type,
      Number(item.episodes) > 0 && item.media_type !== 'movie' ? fill(t.eps, { n: Number(item.episodes) }) : '',
    ].filter(Boolean);
    const status = item.status ? this._statusSelect('anime', item, t, 'on-tile') : '';
    const pending = this._pending.has(`p${id}`);
    const label = fill(t.plan_label, { title: item.title });
    const action = item.status
      ? ''
      : `<button class="plan" data-action="plan" data-id="${id}" ${pending ? 'disabled' : ''} aria-label="${esc(label)}" title="${esc(label)}">${
          pending ? '<span class="spin"></span>' : '<ha-icon icon="mdi:bookmark-plus-outline"></ha-icon>'
        }</button>`;
    return `
      <div class="tile">
        <div class="poster-wrap">
          <a class="poster" href="${esc(url)}" target="_blank" rel="noreferrer" tabindex="-1" aria-hidden="true">${
            picture ? `<img src="${esc(picture)}" alt="" loading="lazy" referrerpolicy="no-referrer">` : ''
          }</a>
          ${status}
          ${action}
        </div>
        <a class="tile-title" href="${esc(url)}" target="_blank" rel="noreferrer">${esc(item.title)}</a>
        ${meta.length ? `<div class="tile-meta">${esc(meta.join(' · '))}</div>` : ''}
      </div>`;
  }

  /* A picker for the list status. A rewatch or reread shows as Watching or Reading, as on MyAnimeList. */
  _statusSelect(kind, item, t, extra = '') {
    const id = Number(item.id);
    const manga = kind === 'manga';
    const labels = manga ? t.status_manga : t.status_anime;
    const again = manga ? item.rereading : item.rewatching;
    const current = item.status === 'completed' && again ? (manga ? 'reading' : 'watching') : item.status;
    const pending = this._pending.has(`s${kind}${id}`);
    const options = Object.entries(labels)
      .map(([value, label]) => `<option value="${value}"${value === current ? ' selected' : ''}>${esc(label)}</option>`)
      .join('');
    return `<span class="status-wrap${extra ? ` ${extra}` : ''}"><select class="status" data-kind="${kind}" data-id="${id}" ${
      pending ? 'disabled' : ''
    } aria-label="${esc(fill(t.status_label, { title: item.title }))}">${options}</select></span>`;
  }

  /* My list: the other parts of the list (Plan to watch, On hold, Dropped, Completed), loaded when shown. */
  _myList(keys, fmt) {
    const t = fmt.t;
    const list = this._list;
    const mangaOn = Boolean(keys.reading && this._hass.states[keys.reading]);
    if (!mangaOn && list.media === 'manga') Object.assign(list, { media: 'anime', status: LIST_TABS.anime[0], shown: 0 });
    const step = Math.max(1, Number(this._config.max_items) || 12);
    if (!list.shown) list.shown = step;
    const stamp = LIST_SENSORS.map((key) => (keys[key] && this._hass.states[keys[key]]?.last_updated) || '').join('|');
    const want = `${list.media}|${list.status}|${stamp}`;
    if (list.key !== want && list.loading !== want) this._fetchList(want);

    const labels = list.media === 'manga' ? t.status_manga : t.status_anime;
    const counts = list.data?.media === list.media ? list.data.counts || {} : {};
    const tabs = LIST_TABS[list.media]
      .map((status) => {
        const n = counts[status];
        return `<button class="tab" data-action="list-status" data-status="${status}" aria-pressed="${status === list.status}">${esc(labels[status])}${
          n != null ? `<span class="n">${esc(fmt.number(n, 0))}</span>` : ''
        }</button>`;
      })
      .join('');
    const media = mangaOn
      ? `<div class="media" role="group">${['anime', 'manga']
          .map((m) => `<button data-action="list-media" data-media="${m}" aria-pressed="${m === list.media}">${esc(t[m])}</button>`)
          .join('')}</div>`
      : '';
    const data = list.data && list.data.media === list.media && list.data.status === list.status ? list.data : null;
    let body;
    if (data) {
      const items = Array.isArray(data.items) ? data.items : [];
      const rest = items.length - list.shown;
      body = items.length
        ? `<div class="list">${items.slice(0, list.shown).map((item) => this._listItem(list.media, item, fmt)).join('')}</div>${
            rest > 0 ? `<button class="more-btn" data-action="list-more">${esc(t.show_more)} (${esc(fmt.number(rest, 0))})</button>` : ''
          }`
        : `<div class="empty">${esc(fill(t.list_empty, { status: labels[list.status] }))}</div>`;
    } else {
      body = `<div class="empty">${esc(list.failed ? t.list_failed : t.list_loading)}</div>`;
    }
    return `
      <section>
        <div class="list-head"><h2>${esc(t.my_list)}</h2>${media}</div>
        <div class="tabs" role="group" aria-label="${esc(t.my_list)}">${tabs}</div>
        ${body}
      </section>`;
  }

  _listItem(kind, item, fmt) {
    const t = fmt.t;
    const url = httpsUrl(item.url);
    const picture = httpsUrl(item.picture);
    let progress = '';
    if (kind === 'manga') {
      const read = Number(item.chapters) || 0;
      const total = Number(item.total_chapters) || 0;
      if (read) progress = total ? fill(t.ch_of, { n: read, t: total }) : fill(t.ch, { n: read });
    } else {
      const watched = Number(item.watched) || 0;
      const total = Number(item.total) || 0;
      if (watched) progress = total ? fill(t.ep_of, { n: watched, t: total }) : fill(t.ep, { n: watched });
      else if (total && item.media_type !== 'movie') progress = fill(t.eps, { n: total });
      else if (item.media_type === 'movie') progress = t.movie;
    }
    const scored = Number(item.score) > 0;
    let score = scored ? `<span class="score" title="${esc(t.your_score)}">★ ${esc(Number(item.score))}</span>` : '';
    if (item.status === 'completed') {
      const label = fill(scored ? t.rate_change_label : t.rate_add_label, { title: item.title });
      score = `<button class="rate-btn${scored ? '' : ' empty'}" data-action="rate" data-kind="${kind}" data-id="${Number(item.id)}" aria-label="${esc(label)}" title="${esc(label)}">★ ${
        scored ? esc(Number(item.score)) : esc(t.rate_add)
      }</button>`;
    }
    return `
      <div class="item">
        <a class="cover" href="${esc(url)}" target="_blank" rel="noreferrer" tabindex="-1" aria-hidden="true">${
          picture ? `<img src="${esc(picture)}" alt="" loading="lazy" referrerpolicy="no-referrer">` : ''
        }</a>
        <div class="body">
          <a class="name" href="${esc(url)}" target="_blank" rel="noreferrer">${esc(item.title)}</a>
          <div class="meta">${progress ? `<span>${esc(progress)}</span>` : ''}${score}${this._statusSelect(kind, item, t)}</div>
        </div>
      </div>`;
  }

  async _fetchList(want) {
    const list = this._list;
    if (!this._hass) return;
    list.loading = want;
    const [media, status] = want.split('|');
    try {
      const result = await this._hass.callService(DOMAIN, 'get_list', this._serviceData({ media, status }), undefined, false, true);
      if (list.loading !== want) return;
      list.data = { ...(result?.response || {}), media, status };
      list.failed = false;
    } catch (err) {
      if (list.loading !== want) return;
      list.failed = true;
    } finally {
      if (list.loading === want) {
        list.loading = '';
        list.key = want;
        this._render(true);
      }
    }
  }

  _findItem(kind, id) {
    const lists = kind === 'manga' ? [this._manga] : [this._items, this._season];
    if (this._list.data?.media === kind && Array.isArray(this._list.data.items)) lists.push(this._list.data.items);
    for (const list of lists) {
      const item = list.find((entry) => Number(entry.id) === id);
      if (item) return item;
    }
    return null;
  }

  _onChange(event) {
    const select = event.composedPath().find((el) => el instanceof HTMLSelectElement && el.classList.contains('status'));
    if (!select || select.disabled) return;
    this._setStatus(select.dataset.kind, Number(select.dataset.id), select.value);
  }

  async _setStatus(kind, id, status) {
    const item = this._findItem(kind, id);
    const key = `s${kind}${id}`;
    if (!item || !this._hass || this._pending.has(key)) return;
    const t = strings(this._hass.locale?.language);
    const manga = kind === 'manga';
    const again = Boolean(manga ? item.rereading : item.rewatching);
    const before = manga
      ? { status: item.status, chapters: item.chapters, volumes: item.volumes, again }
      : { status: item.status, episodes: item.watched, again };
    const data = manga ? { manga_id: id, status } : { anime_id: id, status };
    // Choosing a status ends a rewatch or reread; staying on Watching or Reading is no change.
    if (again) data[manga ? 'is_rereading' : 'is_rewatching'] = false;
    this._pending.add(key);
    this._render(true);
    try {
      await this._hass.callService(DOMAIN, manga ? 'set_manga_list_status' : 'set_list_status', this._serviceData(data));
      const label = (manga ? t.status_manga : t.status_anime)[status] || status;
      this._toast(fill(t.status_toast, { title: item.title, status: label }), {
        text: t.undo,
        action: () => this._undoStatus(kind, id, before),
      });
      if (status === 'completed' && before.status !== 'completed' && !(Number(item.score) > 0)) this._openRating(kind, item, true);
    } catch (err) {
      // Home Assistant shows the error itself; the picker goes back to the real status.
    } finally {
      this._pending.delete(key);
      this._list.key = '';
      this._render(true);
    }
  }

  async _undoStatus(kind, id, before) {
    if (!this._hass || !before.status) return;
    const t = strings(this._hass.locale?.language);
    const manga = kind === 'manga';
    const data = manga
      ? { manga_id: id, status: before.status, is_rereading: before.again }
      : { anime_id: id, status: before.status, is_rewatching: before.again };
    const count = manga ? before.chapters : before.episodes;
    if (count != null && Number.isFinite(Number(count))) data[manga ? 'chapters' : 'episodes'] = Number(count);
    if (manga && before.volumes != null && Number.isFinite(Number(before.volumes))) data.volumes = Number(before.volumes);
    try {
      await this._hass.callService(DOMAIN, manga ? 'set_manga_list_status' : 'set_list_status', this._serviceData(data));
      this._toast(t.undone);
    } catch (err) {
      // Home Assistant shows the error itself.
    } finally {
      this._list.key = '';
      this._render(true);
    }
  }

  _upcoming(keys, fmt) {
    const t = fmt.t;
    const days = Math.max(1, Number(this._config.upcoming_days) || 7);
    const state = keys.next_episode && this._hass.states[keys.next_episode];
    const list = Array.isArray(state?.attributes?.upcoming) ? state.attributes.upcoming : [];
    const now = Date.now();
    const horizon = now + days * DAY;
    const groups = [];
    for (const slot of list) {
      const at = new Date(slot.airing_at);
      const start = at.getTime();
      if (!Number.isFinite(start) || start > horizon || start + (Number(slot.minutes) || 24) * 6e4 <= now) continue;
      const key = fmt.dayKey(at);
      let group = groups[groups.length - 1];
      if (!group || group.key !== key) {
        group = { key, label: fmt.dayLabel(at), rows: [] };
        groups.push(group);
      }
      group.rows.push(this._slot(slot, at, fmt));
    }
    const body = groups.length
      ? `<div class="days">${groups
          .map((group) => `<div class="day"><div class="day-label">${esc(group.label)}</div>${group.rows.join('')}</div>`)
          .join('')}</div>`
      : `<div class="empty">${esc(fill(t.nothing_upcoming, { n: days }))}</div>`;
    return `<section><h2>${esc(t.upcoming)}</h2>${body}</section>`;
  }

  _slot(slot, at, fmt) {
    const t = fmt.t;
    const url = httpsUrl(slot.url);
    const picture = httpsUrl(slot.picture);
    const end = at.getTime() + (Number(slot.minutes) || 24) * 6e4;
    return `
      <div class="slot" data-end="${end}">
        <span class="time" data-at="${esc(slot.airing_at)}" data-kind="slot"></span>
        ${picture ? `<img class="thumb" src="${esc(picture)}" alt="" loading="lazy" referrerpolicy="no-referrer">` : '<span class="thumb"></span>'}
        <div class="slot-main">
          <a class="slot-title" href="${esc(url)}" target="_blank" rel="noreferrer">${esc(slot.title)}</a>
          ${slot.episode != null ? `<span class="ep">#${esc(Number(slot.episode))}</span>` : ''}
          ${slot.premiere ? `<span class="pill premiere">${esc(t.premiere)}</span>` : ''}
        </div>
      </div>`;
  }

  /* Text that depends on the clock: "Ep. 10 · today 21:00", "Airing now", "21:00". */
  _timeText(iso, kind, episode) {
    const fmt = this._fmt;
    const t = fmt.t;
    const at = new Date(iso);
    if (Number.isNaN(at.getTime())) return '';
    const started = at.getTime() <= Date.now();
    if (kind === 'slot') return started ? t.live : fmt.time(at);
    if (started) return t.on_air;
    const when = fmt.when(at);
    return episode !== '' && episode != null ? fill(t.next, { e: episode, when }) : fill(t.next_slot, { when });
  }

  _updateTimes() {
    if (!this._fmt) return;
    const now = Date.now();
    for (const el of this.shadowRoot.querySelectorAll('[data-at]')) {
      el.textContent = this._timeText(el.dataset.at, el.dataset.kind, el.dataset.ep);
      el.classList.toggle('live', Date.parse(el.dataset.at) <= now);
    }
    for (const el of this.shadowRoot.querySelectorAll('[data-end]')) {
      el.hidden = Number(el.dataset.end) <= now;
    }
  }

  _tick() {
    if (!this._hass || !this._fmt) return;
    if (this._fmt.dayKey(new Date()) !== this._renderedDay || Date.now() - this._renderedAt > 15 * 6e4) this._render(true);
    else this._updateTimes();
  }

  _onClick(event) {
    const button = event.composedPath().find((el) => el instanceof HTMLElement && el.dataset?.action);
    if (!button || button.disabled) return;
    event.preventDefault();
    event.stopPropagation();
    const action = button.dataset.action;
    const list = this._list;
    if (action === 'list-status') {
      Object.assign(list, { status: button.dataset.status, shown: 0, failed: false });
      this._render(true);
      return;
    }
    if (action === 'list-media') {
      const media = button.dataset.media;
      if (media !== list.media && LIST_TABS[media]) Object.assign(list, { media, status: LIST_TABS[media][0], shown: 0, failed: false });
      this._render(true);
      return;
    }
    if (action === 'list-more') {
      list.shown += Math.max(1, Number(this._config.max_items) || 12);
      this._render(true);
      return;
    }
    if (action === 'rate-score') {
      this._saveScore(Number(button.dataset.score));
      return;
    }
    if (action === 'rate-later') {
      this._dialog.close();
      return;
    }
    const id = Number(button.dataset.id);
    if (action === 'rate') {
      const item = this._findItem(button.dataset.kind, id);
      if (item) this._openRating(button.dataset.kind, item, false);
      return;
    }
    if (button.dataset.action === 'add') this._add(id);
    else if (button.dataset.action === 'chapter') this._addChapter(id);
    else if (button.dataset.action === 'plan') this._plan(id);
  }

  _serviceData(data) {
    return this._entryId ? { config_entry_id: this._entryId, ...data } : data;
  }

  async _add(id) {
    const item = this._items.find((entry) => Number(entry.id) === id);
    if (!item || !this._hass || this._pending.has(`a${id}`)) return;
    const t = strings(this._hass.locale?.language);
    const before = { status: item.status, episodes: Number(item.watched) || 0, is_rewatching: Boolean(item.rewatching) };
    this._pending.add(`a${id}`);
    this._render(true);
    try {
      const result = await this._hass.callService(DOMAIN, 'add_episode', this._serviceData({ anime_id: id, count: 1 }), undefined, true, true);
      const response = result?.response;
      const completed = response?.status === 'completed' && (before.status !== 'completed' || before.is_rewatching);
      const message = completed
        ? fill(t.completed_toast, { title: item.title })
        : fill(t.watched_toast, { title: item.title, n: response?.episodes ?? before.episodes + 1 });
      this._toast(message, { text: t.undo, action: () => this._undo(id, before) });
      if (completed && !(Number(response?.score) > 0)) this._openRating('anime', item, true);
    } catch (err) {
      // Home Assistant shows the error itself.
    } finally {
      this._pending.delete(`a${id}`);
      this._render(true);
    }
  }

  async _addChapter(id) {
    const item = this._manga.find((entry) => Number(entry.id) === id);
    if (!item || !this._hass || this._pending.has(`m${id}`)) return;
    const t = strings(this._hass.locale?.language);
    const before = {
      status: item.status,
      chapters: Number(item.chapters) || 0,
      volumes: Number(item.volumes) || 0,
      is_rereading: Boolean(item.rereading),
    };
    this._pending.add(`m${id}`);
    this._render(true);
    try {
      const result = await this._hass.callService(DOMAIN, 'add_chapter', this._serviceData({ manga_id: id, count: 1 }), undefined, true, true);
      const response = result?.response;
      const completed = response?.status === 'completed' && (before.status !== 'completed' || before.is_rereading);
      const message = completed
        ? fill(t.manga_completed_toast, { title: item.title })
        : fill(t.chapter_toast, { title: item.title, n: response?.chapters ?? before.chapters + 1 });
      this._toast(message, {
        text: t.undo,
        action: () => this._undoManga(id, before),
      });
      if (completed && !(Number(response?.score) > 0)) this._openRating('manga', item, true);
    } catch (err) {
      // Home Assistant shows the error itself.
    } finally {
      this._pending.delete(`m${id}`);
      this._render(true);
    }
  }

  async _undoManga(id, before) {
    if (!this._hass) return;
    const t = strings(this._hass.locale?.language);
    try {
      await this._hass.callService(
        DOMAIN,
        'set_manga_list_status',
        this._serviceData({ manga_id: id, status: before.status, chapters: before.chapters, volumes: before.volumes, is_rereading: before.is_rereading })
      );
      this._toast(t.undone);
    } catch (err) {
      // Home Assistant shows the error itself.
    }
  }

  async _plan(id) {
    const item = this._season.find((entry) => Number(entry.id) === id);
    if (!item || !this._hass || this._pending.has(`p${id}`)) return;
    const t = strings(this._hass.locale?.language);
    this._pending.add(`p${id}`);
    this._render(true);
    try {
      await this._hass.callService(DOMAIN, 'set_list_status', this._serviceData({ anime_id: id, status: 'plan_to_watch' }));
      this._toast(fill(t.planned_toast, { title: item.title }));
    } catch (err) {
      // Home Assistant shows the error itself.
    } finally {
      this._pending.delete(`p${id}`);
      this._render(true);
    }
  }

  async _undo(id, before) {
    if (!this._hass) return;
    const t = strings(this._hass.locale?.language);
    try {
      await this._hass.callService(
        DOMAIN,
        'set_list_status',
        this._serviceData({ anime_id: id, status: before.status, episodes: before.episodes, is_rewatching: before.is_rewatching })
      );
      this._toast(t.undone);
    } catch (err) {
      // Home Assistant shows the error itself.
    }
  }

  /* The score dialog: after finishing an anime or manga, or from a Completed item under My list. */
  _openRating(kind, item, finished) {
    if (!this._hass) return;
    this._rating = {
      kind,
      id: Number(item.id),
      title: item.title,
      picture: httpsUrl(item.picture),
      score: Number(item.score) > 0 ? Number(item.score) : 0,
      finished,
      saving: false,
    };
    this._renderRating();
    if (!this._dialog.open) {
      try {
        this._dialog.showModal();
      } catch (err) {
        this._dialog.show();
      }
    }
    // Focus the dialog itself, so no score looks chosen before you pick one.
    this._dialog.querySelector('.rate')?.focus();
  }

  _renderRating() {
    const rating = this._rating;
    if (!rating) return;
    const t = strings(this._hass?.locale?.language);
    const heading = rating.finished ? (rating.kind === 'manga' ? t.rate_done_manga : t.rate_done_anime) : t.rate_title;
    const buttons = Array.from({ length: 10 }, (_, i) => i + 1)
      .map(
        (n) =>
          `<button class="score-btn" data-action="rate-score" data-score="${n}" aria-pressed="${n === rating.score}" title="${esc(
            `${n} · ${t.score_names[n - 1]}`
          )}" aria-label="${esc(`${n}, ${t.score_names[n - 1]}`)}" ${rating.saving ? 'disabled' : ''}>${n}</button>`
      )
      .join('');
    this._dialog.setAttribute('aria-label', heading);
    this._dialog.innerHTML = `
      <div class="rate" tabindex="-1" autofocus>
        <div class="rate-head">
          ${rating.picture ? `<img class="rate-cover" src="${esc(rating.picture)}" alt="" referrerpolicy="no-referrer">` : ''}
          <div>
            <div class="rate-title">${esc(heading)}</div>
            <div class="rate-sub">${esc(fill(t.rate_question, { title: rating.title }))}</div>
          </div>
        </div>
        <div class="scores" role="group" aria-label="${esc(t.scores)}">${buttons}</div>
        <div class="rate-hint">${esc(this._hintText(rating.score))}</div>
        <div class="rate-actions">
          ${rating.score ? `<button class="text-btn" data-action="rate-score" data-score="0" ${rating.saving ? 'disabled' : ''}>${esc(t.rate_clear)}</button>` : ''}
          <button class="text-btn" data-action="rate-later">${esc(t.rate_later)}</button>
        </div>
      </div>`;
    this._hideBrokenImages(this._dialog);
  }

  _hintText(score) {
    const t = strings(this._hass?.locale?.language);
    return score >= 1 && score <= 10 ? `${score} · ${t.score_names[score - 1]}` : t.rate_hint;
  }

  _hintScore(event) {
    const hint = this._dialog.querySelector('.rate-hint');
    if (!hint || !this._rating) return;
    const button = event?.composedPath?.().find((el) => el instanceof HTMLElement && el.classList.contains('score-btn'));
    hint.textContent = this._hintText(button ? Number(button.dataset.score) : this._rating.score);
  }

  async _saveScore(score) {
    const rating = this._rating;
    if (!rating || rating.saving || !this._hass || !(score >= 0 && score <= 10)) return;
    const t = strings(this._hass.locale?.language);
    const manga = rating.kind === 'manga';
    rating.saving = true;
    this._renderRating();
    try {
      await this._hass.callService(
        DOMAIN,
        manga ? 'set_manga_list_status' : 'set_list_status',
        this._serviceData(manga ? { manga_id: rating.id, score } : { anime_id: rating.id, score })
      );
      this._toast(score ? fill(t.rated_toast, { title: rating.title, n: score }) : fill(t.rate_cleared, { title: rating.title }));
      if (this._rating === rating) this._dialog.close();
      this._list.key = '';
      this._render(true);
    } catch (err) {
      // Home Assistant shows the error itself; the dialog stays open to try again.
      if (this._rating === rating) {
        rating.saving = false;
        this._renderRating();
      }
    }
  }

  _toast(message, action) {
    this.dispatchEvent(
      new CustomEvent('hass-notification', {
        bubbles: true,
        composed: true,
        detail: action ? { message, action, duration: 8000 } : { message },
      })
    );
  }
}

if (!customElements.get('anime-tracker-card')) {
  customElements.define('anime-tracker-card', AnimeTrackerCard);
  window.customCards = window.customCards || [];
  window.customCards.push({
    type: 'anime-tracker-card',
    name: 'Anime Tracker',
    description: 'Your MyAnimeList lists: what you watch and read, with progress, +1 buttons and the list status, upcoming broadcasts, this season and statistics.',
    preview: true,
  });
  console.info(`%c ANIME-TRACKER-CARD %c ${VERSION} `, 'color:#fff;background:#455a64;font-weight:700', 'color:#455a64;background:#fff');
}
