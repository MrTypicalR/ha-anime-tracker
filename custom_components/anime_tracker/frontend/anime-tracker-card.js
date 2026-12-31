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
 *   season_sort: taste    (optional) taste | popular; how This season is sorted at first
 *   show_stats, show_watching, show_upcoming, show_reading, show_list, show_new_seasons, show_season: true | false
 *   show_year: true | false | always   (optional) the year overview, from 31 December to 31 January
 *   entry_id: ...         (optional) which account, when there are several
 */

const VERSION = '0.9.0';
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
    days: 'Days',
    episodes: 'Episodes',
    mean: 'Mean score',
    completed: 'Completed',
    plan: 'Plan to watch',
    step_undo: 'Take back episode {n} of {title}',
    step_undo_chapter: 'Take back chapter {n} of {title}',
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
    remove: 'Remove…',
    remove_title: 'Remove from your list?',
    remove_question: '{title} will be removed from your list on MyAnimeList.',
    remove_lost: 'You also lose {what}. This cannot be undone.',
    remove_progress: 'your progress ({p})',
    remove_score: 'your score ({n})',
    and: ' and ',
    remove_confirm: 'Remove',
    cancel: 'Cancel',
    removed_toast: '{title} is off your list',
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
    new_seasons: 'New seasons',
    cfg_show_new_seasons: 'New seasons',
    starts: 'Starts {date}',
    airing: 'Airing',
    released: 'Out now',
    after: 'Continues {title}',
    search: 'Search',
    search_label: 'Search anime or manga',
    search_placeholder: 'Title…',
    search_hint: 'Type at least 3 characters.',
    searching: 'Searching…',
    search_none: 'Nothing found for “{q}”.',
    search_failed: 'Searching did not work. Try again.',
    plan_read_label: 'Add {title} to Plan to read',
    planned_read_toast: '{title} is on Plan to read',
    close: 'Close',
    pick: 'What to watch?',
    pick_plan: 'Plan to watch',
    pick_suggested: 'Suggested',
    pick_another: 'Another one',
    pick_start: 'Start watching',
    pick_loading: 'Picking…',
    pick_empty_plan: 'Nothing on Plan to watch that is already out.',
    pick_empty_suggested: 'No suggestions for you yet.',
    pick_failed: 'The tips could not be loaded.',
    catch_time: '{time} to go',
    catch_until: 'caught up around {date}',
    catch_never: 'not caught up at this pace',
    catch_pace: '{n} a week',
    catch_pace_start: '{n} a week since you started',
    hours: '{n} hours',
    minutes: '{n} min',
    year_title: 'Your {year}',
    year_episodes: 'Episodes',
    year_hours: 'Hours',
    year_completed: 'Completed',
    year_chapters: 'Chapters',
    year_most: 'Most watched',
    year_top: 'Top rated',
    year_eps: '{n} ep.',
    year_note: 'Estimated from the start and finish dates on your list. From next year it counts exactly.',
    cfg_show_year: 'Year overview',
    filter: 'Filter',
    filter_genre: 'Genre',
    filter_length: 'Length',
    filter_type: 'Type',
    filter_score: 'Score',
    filter_all: { genre: 'All genres', length: 'Any length', type: 'All types', score: 'Any score' },
    filter_clear: 'Clear',
    filter_count: '{n} of {t}',
    filter_none: 'Nothing matches this filter.',
    lengths: { short: 'Up to 13 eps', medium: '14 to 26 eps', long: 'Over 26 eps' },
    types: { series: 'Series', movie: 'Movies', special: 'OVA and specials' },
    score_others: 'Average on MyAnimeList',
    score_own: 'Your score',
    score_from: '★ {n} or higher',
    score_own_from: 'You gave {n} or higher',
    score_open: 'No score yet',
    average: 'avg. {n}',
    sort: 'Sort by',
    sorts: { recent: 'Last changed', match: 'Your taste', mean: 'Average score', own: 'Your score', short: 'Shortest first', newest: 'Newest first', title: 'Title A–Z' },
    by_taste: 'Your taste',
    by_popular: 'Popular',
    season_sort: 'Sort this season',
    why_label: 'Why {title} fits you',
    why_title: 'Why this fits you',
    why_intro: 'You give anime an average of {m}. For the genres of this one:',
    why_count: '{n} anime with your score',
    why_new: 'no scores yet',
    why_others: 'Others give it an average of {n}. That counts a little too.',
    cfg_season_sort: 'Sort This season by',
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
    days: 'Dagen',
    episodes: 'Afleveringen',
    mean: 'Gem. score',
    completed: 'Voltooid',
    plan: 'Wil ik zien',
    step_undo: 'Aflevering {n} van {title} terugnemen',
    step_undo_chapter: 'Hoofdstuk {n} van {title} terugnemen',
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
    remove: 'Verwijderen…',
    remove_title: 'Van je lijst verwijderen?',
    remove_question: '{title} verdwijnt van je lijst op MyAnimeList.',
    remove_lost: 'Je raakt ook {what} kwijt. Dit kun je niet ongedaan maken.',
    remove_progress: 'je voortgang ({p})',
    remove_score: 'je cijfer ({n})',
    and: ' en ',
    remove_confirm: 'Verwijderen',
    cancel: 'Annuleren',
    removed_toast: '{title} is van je lijst verwijderd',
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
    new_seasons: 'Nieuwe seizoenen',
    cfg_show_new_seasons: 'Nieuwe seizoenen',
    starts: 'Start {date}',
    airing: 'Wordt uitgezonden',
    released: 'Nu te zien',
    after: 'Vervolg op {title}',
    search: 'Zoeken',
    search_label: 'Anime of manga zoeken',
    search_placeholder: 'Titel…',
    search_hint: 'Typ minstens 3 tekens.',
    searching: 'Zoeken…',
    search_none: 'Niets gevonden voor “{q}”.',
    search_failed: 'Zoeken lukte niet. Probeer het opnieuw.',
    plan_read_label: 'Zet {title} op Wil ik lezen',
    planned_read_toast: '{title} staat op Wil ik lezen',
    close: 'Sluiten',
    pick: 'Wat kijk ik nu?',
    pick_plan: 'Wil ik zien',
    pick_suggested: 'Aanraders',
    pick_another: 'Andere tip',
    pick_start: 'Ga kijken',
    pick_loading: 'Even kiezen…',
    pick_empty_plan: 'Niets op Wil ik zien dat al uit is.',
    pick_empty_suggested: 'Nog geen aanraders voor je.',
    pick_failed: 'De tips konden niet worden geladen.',
    catch_time: 'nog {time}',
    catch_until: 'ingehaald rond {date}',
    catch_never: 'in dit tempo haal je het niet in',
    catch_pace: '{n} per week',
    catch_pace_start: '{n} per week sinds je begon',
    hours: '{n} uur',
    minutes: '{n} min',
    year_title: 'Jouw {year}',
    year_episodes: 'Afleveringen',
    year_hours: 'Uur',
    year_completed: 'Voltooid',
    year_chapters: 'Hoofdstukken',
    year_most: 'Meest gekeken',
    year_top: 'Hoogste cijfers',
    year_eps: '{n} afl.',
    year_note: 'Geschat uit de begin- en einddata op je lijst. Vanaf volgend jaar telt het precies.',
    cfg_show_year: 'Jaaroverzicht',
    filter: 'Filter',
    filter_genre: 'Genre',
    filter_length: 'Lengte',
    filter_type: 'Soort',
    filter_score: 'Score',
    filter_all: { genre: 'Alle genres', length: 'Elke lengte', type: 'Alle soorten', score: 'Elke score' },
    filter_clear: 'Wissen',
    filter_count: '{n} van {t}',
    filter_none: 'Niets past bij dit filter.',
    lengths: { short: 'T/m 13 afl.', medium: '14 t/m 26 afl.', long: 'Meer dan 26 afl.' },
    types: { series: 'Series', movie: 'Films', special: 'OVA en specials' },
    score_others: 'Gemiddeld op MyAnimeList',
    score_own: 'Jouw cijfer',
    score_from: '★ {n} of hoger',
    score_own_from: 'Zelf een {n} of hoger',
    score_open: 'Nog geen cijfer',
    average: 'gem. {n}',
    sort: 'Sorteren op',
    sorts: { recent: 'Laatst gewijzigd', match: 'Jouw smaak', mean: 'Gemiddelde score', own: 'Jouw cijfer', short: 'Kortste eerst', newest: 'Nieuwste eerst', title: 'Titel A–Z' },
    by_taste: 'Jouw smaak',
    by_popular: 'Populair',
    season_sort: 'Dit seizoen sorteren',
    why_label: 'Waarom {title} bij je past',
    why_title: 'Waarom dit bij je past',
    why_intro: 'Je geeft anime gemiddeld een {m}. Voor de genres van deze:',
    why_count: '{n} anime met jouw cijfer',
    why_new: 'nog geen cijfers',
    why_others: 'Anderen geven hem gemiddeld een {n}. Dat telt een beetje mee.',
    cfg_season_sort: 'Dit seizoen sorteren op',
  },
};

// The parts of the list under My list; Watching and Reading have their own section.
const LIST_TABS = {
  anime: ['plan_to_watch', 'on_hold', 'dropped', 'completed'],
  manga: ['plan_to_read', 'on_hold', 'dropped', 'completed'],
};
// The last choice in the status picker: not a status, but taking it off the list.
const REMOVE = 'remove';
// The sensors whose change means the list itself changed.
const LIST_SENSORS = ['watching', 'completed', 'plan_to_watch', 'on_hold', 'dropped', 'total_entries', 'reading', 'manga_completed', 'plan_to_read'];

// How long the button to take back a +1 stays, after the last +1.
const STEP_UNDO_MS = 15000;
// Dutch names of the genres, themes and demographics of MyAnimeList that differ from the English ones.
const GENRES_NL = {
  Action: 'Actie', Adventure: 'Avontuur', 'Avant Garde': 'Avant-garde', 'Award Winning': 'Bekroond', Comedy: 'Komedie', Gourmet: 'Eten en koken',
  Mystery: 'Mysterie', Romance: 'Romantiek', Sports: 'Sport', Supernatural: 'Bovennatuurlijk', Suspense: 'Spanning', Erotica: 'Erotiek',
  'Adult Cast': 'Volwassen personages', Anthropomorphic: 'Pratende dieren', Childcare: 'Kinderen opvoeden', 'Combat Sports': 'Vechtsport',
  Delinquents: 'Straatjeugd', Educational: 'Leerzaam', 'Gag Humor': 'Slapstick', 'High Stakes Game': 'Spel op leven en dood', Historical: 'Historisch',
  'Idols (Female)': 'Idols (vrouwen)', 'Idols (Male)': 'Idols (mannen)', 'Love Polygon': 'Liefdesdriehoek', 'Magical Sex Shift': 'Van geslacht veranderd',
  'Martial Arts': 'Vechtkunsten', Medical: 'Medisch', Military: 'Leger', Music: 'Muziek', Mythology: 'Mythologie', 'Organized Crime': 'Misdaad',
  'Otaku Culture': 'Otaku-cultuur', Parody: 'Parodie', 'Performing Arts': 'Podiumkunsten', Pets: 'Huisdieren', Psychological: 'Psychologisch',
  Racing: 'Racen', Reincarnation: 'Reïncarnatie', School: 'School', Showbiz: 'Showbizz', Space: 'Ruimte', 'Strategy Game': 'Strategisch spel',
  'Super Power': 'Superkrachten', Survival: 'Overleven', 'Team Sports': 'Teamsport', 'Time Travel': 'Tijdreizen', 'Video Game': 'Videogame',
  'Visual Arts': 'Beeldende kunst', Workplace: 'Werk', Kids: 'Kinderen',
};
const NO_FILTER = { genre: '', length: '', type: '', score: '' };
const LENGTHS = { short: [1, 13], medium: [14, 26], long: [27, Infinity] };
const SCORES = ['others-8', 'others-7.5', 'others-7', 'own-9', 'own-8', 'own-7', 'open'];

/* The number of episodes; for something still running without a known total, those that aired. */
const episodesOf = (item) => Number(item.total) || Number(item.aired) || 0;
const typeOf = (kind, item) => {
  const type = String(item.media_type || '');
  if (kind === 'manga') return type;
  if (type === 'movie') return 'movie';
  return ['tv', 'ona', ''].includes(type) ? 'series' : 'special';
};
/* Whether an anime or manga passes the filter; "without" leaves one part of the filter out. */
const passes = (kind, item, filter, without = '') => {
  const on = (key) => (key === without ? '' : filter[key]);
  if (on('genre') && !(Array.isArray(item.genres) && item.genres.includes(filter.genre))) return false;
  if (on('type') && typeOf(kind, item) !== filter.type) return false;
  if (on('length') && kind === 'anime') {
    const [from, to] = LENGTHS[filter.length];
    const count = episodesOf(item);
    if (!count || count < from || count > to) return false;
  }
  const score = on('score');
  if (score === 'open') return !(Number(item.score) > 0);
  if (score) {
    const [whose, from] = score.split('-');
    return Number(whose === 'own' ? item.score : item.mean) >= Number(from);
  }
  return true;
};
const SEASON_ORDER = { winter: 0, spring: 1, summer: 2, fall: 3 };
const seasonRank = (item) => {
  const [season, year] = String(item.season || '').split(' ');
  return Number(year) > 0 ? Number(year) * 4 + (SEASON_ORDER[season] ?? 0) : 0;
};
const runtimeOf = (item) => (episodesOf(item) ? episodesOf(item) * (Number(item.minutes) || 24) : Infinity);
/* How each order compares two items. The list comes in the order of the last change, which stays the order of what is equal. */
const SORTS = {
  match: (a, b) => (b.match ?? -99) - (a.match ?? -99),
  mean: (a, b) => (Number(b.mean) || 0) - (Number(a.mean) || 0),
  own: (a, b) => (Number(b.score) || 0) - (Number(a.score) || 0),
  short: (a, b) => (runtimeOf(a) === runtimeOf(b) ? 0 : runtimeOf(a) - runtimeOf(b)),
  newest: (a, b) => seasonRank(b) - seasonRank(a),
  title: (a, b) => String(a.title).localeCompare(String(b.title), undefined, { sensitivity: 'base', numeric: true }),
};

const strings = (lang) => STRINGS[String(lang || 'en').toLowerCase().startsWith('nl') ? 'nl' : 'en'];
const esc = (value) =>
  String(value ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const httpsUrl = (value) => (typeof value === 'string' && /^https:\/\//i.test(value) ? value : '');
const fill = (text, vars) => text.replace(/\{(\w+)\}/g, (_, key) => String(vars[key] ?? ''));
const shuffle = (list) => {
  for (let i = list.length - 1; i > 0; i -= 1) {
    const j = Math.floor(Math.random() * (i + 1));
    [list[i], list[j]] = [list[j], list[i]];
  }
  return list;
};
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

  genre(name) {
    return (this.t === STRINGS.nl && GENRES_NL[name]) || String(name);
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

  /* A calendar date (YYYY-MM-DD) such as "Jan 9", with the year when it is not this year. */
  calendarDay(iso) {
    const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(iso || ''));
    if (!match) return '';
    const date = new Date(Date.UTC(Number(match[1]), Number(match[2]) - 1, Number(match[3]), 12));
    const options = { day: 'numeric', month: 'short', timeZone: 'UTC' };
    if (Number(match[1]) !== new Date().getFullYear()) options.year = 'numeric';
    return new Intl.DateTimeFormat(this.lang, options).format(date);
  }

  /* A date (YYYY-MM-DD) within two months as "Jan 9", further away as "October 2027". */
  roughDay(iso) {
    const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(iso || ''));
    if (!match) return '';
    const date = new Date(Date.UTC(Number(match[1]), Number(match[2]) - 1, Number(match[3]), 12));
    if (date.getTime() - Date.now() < 60 * DAY) return this.calendarDay(iso);
    return new Intl.DateTimeFormat(this.lang, { month: 'long', year: 'numeric', timeZone: 'UTC' }).format(date);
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
  .catch { font-size: 12px; color: var(--secondary-text-color); line-height: 1.35; }
  .catch .pace { white-space: nowrap; }
  .year-head { display: flex; align-items: center; gap: 8px; }
  .year-head ha-icon { --mdc-icon-size: 20px; color: var(--primary-color); }
  .year-lists { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px 16px; }
  .year-lists h3 { margin: 0 0 4px; font-size: 12px; font-weight: 600; color: var(--secondary-text-color);
    text-transform: uppercase; letter-spacing: 0.04em; }
  .rank { display: flex; align-items: center; gap: 10px; padding: 4px 0; min-width: 0; text-decoration: none; }
  .rank-pic { flex: none; width: 32px; aspect-ratio: 2 / 3; border-radius: 6px; overflow: hidden; background: var(--divider-color); }
  .rank-pic img { width: 100%; height: 100%; object-fit: cover; display: block; }
  .rank-title { flex: 1; min-width: 0; font-size: 14px; color: var(--primary-text-color); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .rank:hover .rank-title { text-decoration: underline; }
  .rank-value { flex: none; font-size: 13px; color: var(--secondary-text-color); font-variant-numeric: tabular-nums; }
  .year-note { font-size: 12px; color: var(--secondary-text-color); }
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
  /* The button to take a +1 back hangs under it, so the +1 stays where it is while you press it again. */
  .item.steps { min-height: 120px; box-sizing: border-box; }
  .steps-wrap { position: relative; flex: none; }
  .back { position: absolute; top: calc(100% + 2px); left: 50%; transform: translateX(-50%); width: 34px; height: 34px; padding: 0; border: none;
    border-radius: 50%; cursor: pointer; display: grid; place-items: center; background: transparent; color: var(--primary-color); }
  .back ha-icon { --mdc-icon-size: 20px; }
  .back:hover { background: color-mix(in srgb, var(--primary-color) 12%, transparent); }
  .back:disabled { opacity: 0.4; cursor: default; }
  .back:focus-visible { outline: 2px solid var(--primary-color); outline-offset: -2px; }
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
  .list-tools { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; }
  .filters { display: grid; grid-template-columns: repeat(auto-fit, minmax(130px, 1fr)); gap: 6px; }
  .filters .status-wrap, .filters select.status { width: 100%; }
  select.status.pick { min-height: 34px; font-size: 13px; padding: 5px 26px 5px 12px; box-sizing: border-box; }
  select.status.pick.on { border-color: var(--primary-color); color: var(--primary-color); font-weight: 600; }
  select.status optgroup { color: var(--secondary-text-color); background: var(--card-background-color, #fff); }
  .filter-btn { display: inline-flex; align-items: center; gap: 6px; min-height: 34px; padding: 4px 12px; border-radius: 999px; cursor: pointer;
    border: 1px solid var(--divider-color); background: transparent; color: var(--primary-text-color); font: inherit; font-size: 13px; }
  .filter-btn ha-icon { --mdc-icon-size: 18px; }
  .filter-btn[aria-expanded='true'] { background: var(--tracker-tile); }
  .filter-btn.on { border-color: var(--primary-color); color: var(--primary-color); font-weight: 600; }
  .filter-btn:focus-visible, .why:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 2px; }
  .filter-line { display: flex; align-items: center; justify-content: space-between; gap: 8px; min-height: 32px; font-size: 13px;
    color: var(--secondary-text-color); font-variant-numeric: tabular-nums; }
  .filter-line .text-btn { min-height: 32px; padding: 4px 10px; font-size: 13px; }
  .genres { font-size: 12px; color: var(--secondary-text-color); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .why { display: flex; align-items: center; gap: 4px; min-width: 0; max-width: 100%; align-self: flex-start; padding: 3px 0; border: none; cursor: pointer;
    background: transparent; color: var(--primary-color); font: inherit; font-size: 12px; font-weight: 500; text-align: start; border-radius: 6px; }
  .why span { min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .why ha-icon { flex: none; --mdc-icon-size: 14px; }
  .why:hover span { text-decoration: underline; }
  .why-list { display: flex; flex-direction: column; gap: 10px; }
  .why-row { display: grid; grid-template-columns: 1fr auto; gap: 2px 12px; font-size: 14px; }
  .why-row .n { font-weight: 600; font-variant-numeric: tabular-nums; }
  .why-row .c { font-size: 12px; color: var(--secondary-text-color); font-variant-numeric: tabular-nums; }
  .why-row .up { color: var(--primary-color); }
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
  .head-actions { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
  .icon-btn { width: 36px; height: 36px; flex: none; border-radius: 50%; border: none; cursor: pointer; display: grid; place-items: center;
    background: var(--tracker-tile); color: var(--primary-text-color); }
  .icon-btn ha-icon { --mdc-icon-size: 20px; }
  .icon-btn:hover { color: var(--primary-color); }
  .icon-btn:focus-visible, .fill-btn:focus-visible, .chip-btn:focus-visible, .search-input:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 2px; }
  dialog.rate-dialog.wide { width: min(94vw, 520px); }
  .panel { padding: 20px; display: flex; flex-direction: column; gap: 14px; outline: none; max-height: calc(100dvh - 48px); box-sizing: border-box; }
  .panel-head { display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap; }
  .search-input { width: 100%; box-sizing: border-box; min-height: 44px; padding: 10px 14px; border-radius: 12px; font: inherit; font-size: 16px;
    border: 1px solid var(--divider-color); background: var(--tracker-tile); color: var(--primary-text-color); }
  .search-input::placeholder { color: var(--secondary-text-color); }
  .results { display: flex; flex-direction: column; gap: 8px; overflow-y: auto; min-height: 60px; max-height: min(60dvh, 520px);
    overscroll-behavior: contain; }
  .results .meta { row-gap: 6px; }
  .chip-btn { display: inline-flex; align-items: center; gap: 4px; min-height: 28px; padding: 3px 10px; border-radius: 999px; cursor: pointer;
    border: 1px solid transparent; background: var(--primary-color); color: var(--text-primary-color, #fff); font: inherit; font-size: 12px;
    font-weight: 600; white-space: nowrap; }
  .chip-btn ha-icon { --mdc-icon-size: 16px; }
  .chip-btn:disabled { opacity: 0.6; cursor: default; }
  .pick-card { display: flex; gap: 14px; align-items: flex-start; min-height: 150px; }
  .pick-cover { flex: none; width: 100px; aspect-ratio: 2 / 3; border-radius: 10px; overflow: hidden; background: var(--divider-color);
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.2); }
  .pick-cover img { width: 100%; height: 100%; object-fit: cover; display: block; }
  .pick-body { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 6px; }
  .pick-title { color: var(--primary-text-color); font-size: 17px; font-weight: 600; line-height: 1.3; text-decoration: none; }
  .pick-title:hover { text-decoration: underline; }
  .fill-btn { min-height: 36px; padding: 8px 16px; border: none; border-radius: 999px; cursor: pointer; font-family: inherit; font-size: 14px;
    font-weight: 600; background: var(--primary-color); color: var(--text-primary-color, #fff); }
  .fill-btn:disabled { opacity: 0.6; cursor: default; }
  .fill-btn.danger { background: var(--error-color, #db4437); color: #fff; }
  .notice { font-size: 14px; padding: 10px 12px; border-radius: 12px; color: var(--primary-text-color);
    background: color-mix(in srgb, var(--warning-color, #ffa600) 15%, transparent); }
`;

class AnimeTrackerCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: 'open' });
    // The card is drawn into .main; the dialogs live next to it, so a redraw does not close them.
    this.shadowRoot.innerHTML = `<style>${CSS}</style><div class="main"></div><dialog class="rate-dialog"></dialog><dialog class="rate-dialog confirm-dialog"></dialog>`;
    this._main = this.shadowRoot.querySelector('.main');
    this._dialog = this.shadowRoot.querySelector('dialog');
    this._dialog.addEventListener('close', () => {
      // The close event comes a moment later; when the dialog was opened again meanwhile, keep what it shows.
      if (this._dialog.open) return;
      this._rating = null;
      this._panel = null;
      clearTimeout(this._searchTimer);
      this._dialog.classList.remove('wide');
    });
    // Searching: after a short pause in typing, or right away with Enter.
    this._dialog.addEventListener('input', (event) => {
      if (!event.target?.classList?.contains('search-input')) return;
      clearTimeout(this._searchTimer);
      const value = event.target.value;
      this._searchTimer = setTimeout(() => this._search(value), 450);
    });
    this._dialog.addEventListener('keydown', (event) => {
      if (event.key !== 'Enter' || !event.target?.classList?.contains('search-input')) return;
      event.preventDefault();
      clearTimeout(this._searchTimer);
      this._search(event.target.value);
    });
    // A click on the dimmed backdrop closes the dialog; the content fills the dialog itself.
    this._dialog.addEventListener('click', (event) => {
      if (event.target === this._dialog) this._dialog.close();
    });
    this._dialog.addEventListener('pointerover', (event) => this._hintScore(event));
    this._dialog.addEventListener('focusin', (event) => this._hintScore(event));
    this._dialog.addEventListener('pointerleave', () => this._hintScore(null));
    // Asks before removing; a dialog of its own, so it can open on top of the search dialog.
    this._confirm = this.shadowRoot.querySelector('.confirm-dialog');
    this._confirm.addEventListener('close', () => {
      if (!this._confirm.open) this._removing = null;
    });
    this._confirm.addEventListener('click', (event) => {
      if (event.target === this._confirm) this._confirm.close();
    });
    this._removing = null;
    this._rating = null;
    this._panel = null;
    this._pending = new Set();
    this._signature = '';
    this._items = [];
    this._manga = [];
    this._season = [];
    this._newSeasons = [];
    this._list = { media: 'anime', status: 'plan_to_watch', shown: 0, data: null, key: '', loading: '', failed: false, open: false };
    // The filter and the order of My list, for anime and manga apart; the tips use the filter for anime too.
    this._filters = { anime: { ...NO_FILTER }, manga: { ...NO_FILTER } };
    this._sorts = { anime: 'recent', manga: 'recent' };
    this._seasonSort = '';
    // What each +1 changed, to take them back one by one: "a21" -> { steps: [...], timer }.
    this._steps = new Map();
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
            {
              name: 'season_sort',
              default: 'taste',
              selector: {
                select: {
                  mode: 'dropdown',
                  options: [
                    { value: 'taste', label: t.by_taste },
                    { value: 'popular', label: t.by_popular },
                  ],
                },
              },
            },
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
            { name: 'show_new_seasons', default: true, selector: { boolean: {} } },
            { name: 'show_season', default: true, selector: { boolean: {} } },
            { name: 'show_year', default: true, selector: { boolean: {} } },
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
      season_sort: 'taste',
      show_stats: true,
      show_watching: true,
      show_upcoming: true,
      show_reading: true,
      show_list: true,
      show_new_seasons: true,
      show_season: true,
      show_year: true,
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
      [this._list.media, this._list.status, this._list.shown, this._list.key, this._list.loading, this._list.failed, this._list.open],
      [this._filters, this._sorts, this._seasonSort, [...this._steps].map(([key, { steps }]) => [key, steps.length])],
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
      this._newSeasons = [];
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
      if (this._config.show_year !== false) sections.push(this._yearSection(keys, fmt));
      if (this._config.show_watching !== false) sections.push(this._watching(items, attrs, fmt));
      if (this._config.show_upcoming !== false) sections.push(this._upcoming(keys, fmt));
      if (this._config.show_reading !== false) sections.push(this._reading(keys, attrs, fmt));
      if (this._config.show_list !== false) sections.push(this._myList(keys, fmt));
      if (this._config.show_new_seasons !== false) sections.push(this._newSeasonsSection(keys, fmt));
      else this._newSeasons = [];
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
    const score = this._rateButton('anime', item, t);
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
        : `<div class="steps-wrap">
            <button class="add" data-action="add" data-id="${id}" ${pending ? 'disabled' : ''} aria-label="${esc(label)}" title="${esc(label)}">${pending ? '<span class="spin"></span>' : '+1'}</button>
            ${this._backButton('a', id, pending, fill(t.step_undo, { n: watched, title: item.title }))}
          </div>`;
    return `
      <div class="item${button ? ' steps' : ''}${behind > 0 ? ' has-new' : ''}">
        <a class="cover" href="${esc(url)}" target="_blank" rel="noreferrer" tabindex="-1" aria-hidden="true">${
          picture ? `<img src="${esc(picture)}" alt="" loading="lazy" referrerpolicy="no-referrer">` : ''
        }</a>
        <div class="body">
          <a class="name" href="${esc(url)}" target="_blank" rel="noreferrer">${esc(item.title)}</a>
          <div class="meta"><span>${esc(progress)}</span>${score}${pills}${status}</div>
          ${bar}
          <div class="foot">${next}${stream}</div>
          ${this._catchUp(item.catch_up, fmt)}
        </div>
        ${button}
      </div>`;
  }

  /* After a +1: a small button that takes the last one back. */
  _backButton(kind, id, pending, label) {
    if (!this._steps.has(`${kind}${id}`)) return '';
    return `<button class="back" data-action="step-back" data-kind="${kind}" data-id="${id}" ${pending ? 'disabled' : ''} aria-label="${esc(label)}" title="${esc(
      label
    )}"><ha-icon icon="mdi:undo"></ha-icon></button>`;
  }

  /* Remembers what a +1 changed, for STEP_UNDO_MS after the last one. */
  _keepStep(key, before) {
    const known = this._steps.get(key);
    clearTimeout(known?.timer);
    this._steps.set(key, { steps: [...(known?.steps || []), before], timer: setTimeout(() => this._dropSteps(key), STEP_UNDO_MS) });
  }

  _dropSteps(key) {
    clearTimeout(this._steps.get(key)?.timer);
    if (this._steps.delete(key)) this._render();
  }

  async _stepBack(kind, id) {
    const key = `${kind}${id}`;
    const known = this._steps.get(key);
    if (!known || !this._hass || this._pending.has(key)) return;
    clearTimeout(known.timer);
    this._pending.add(key);
    this._render(true);
    const before = known.steps[known.steps.length - 1];
    const done = await (kind === 'm' ? this._undoManga(id, before) : this._undo(id, before));
    const steps = done ? known.steps.slice(0, -1) : known.steps;
    if (steps.length) this._steps.set(key, { steps, timer: setTimeout(() => this._dropSteps(key), STEP_UNDO_MS) });
    else this._steps.delete(key);
    this._pending.delete(key);
    this._render(true);
  }

  /* How long it takes to catch up, and when you are caught up at your pace (from the integration). */
  _catchUp(info, fmt) {
    if (!info || !(Number(info.episodes) > 0)) return '';
    const t = fmt.t;
    const minutes = Number(info.minutes) || 0;
    const time = minutes >= 120 ? fill(t.hours, { n: fmt.number(Math.round(minutes / 60), 0) }) : fill(t.minutes, { n: fmt.number(minutes, 0) });
    const parts = [fill(t.catch_time, { time })];
    if (info.never) parts.push(t.catch_never);
    else if (info.until) parts.push(fill(t.catch_until, { date: fmt.roughDay(info.until) }));
    const pace = info.per_week == null ? NaN : Number(info.per_week);
    const paceText = Number.isFinite(pace)
      ? fill(info.source === 'since_start' ? t.catch_pace_start : t.catch_pace, { n: fmt.number(pace, pace < 10 ? 1 : 0) })
      : '';
    return `<div class="catch">${esc(parts.join(' · '))}${paceText ? ` <span class="pace">(${esc(paceText)})</span>` : ''}</div>`;
  }

  /* The year overview: this year on 31 December, the year before in January (or always, if asked). */
  _yearSection(keys, fmt) {
    const t = fmt.t;
    const state = keys.year && this._hass.states[keys.year];
    if (!state || state.state === 'unavailable' || state.state === 'unknown') return '';
    const attrs = state.attributes || {};
    const today = fmt.dayKey(new Date());
    const current = { ...attrs, episodes: Number(state.state) || 0 };
    let summary = null;
    if (this._config.show_year === 'always' || today.slice(5) === '12-31') summary = current;
    else if (today.slice(5, 7) === '01' && attrs.previous && typeof attrs.previous === 'object') summary = attrs.previous;
    if (!summary) return '';
    const stat = (value, label) =>
      `<div class="stat"><div class="stat-value">${esc(fmt.number(value, 0))}</div><div class="stat-label">${esc(label)}</div></div>`;
    const chapters = Number(summary.chapters) || 0;
    const stats =
      stat(Number(summary.episodes) || 0, t.year_episodes) +
      stat(Math.round((Number(summary.minutes) || 0) / 60), t.year_hours) +
      stat(Number(summary.completed) || 0, t.year_completed) +
      (chapters ? stat(chapters, t.year_chapters) : '');
    const row = (item, value) => {
      const url = httpsUrl(item.url);
      const picture = httpsUrl(item.picture);
      return `<a class="rank" href="${esc(url)}" target="_blank" rel="noreferrer">
          <span class="rank-pic">${picture ? `<img src="${esc(picture)}" alt="" loading="lazy" referrerpolicy="no-referrer">` : ''}</span>
          <span class="rank-title">${esc(item.title)}</span>
          <span class="rank-value">${esc(value)}</span>
        </a>`;
    };
    const most = (Array.isArray(summary.most_watched) ? summary.most_watched : [])
      .map((item) => row(item, fill(t.year_eps, { n: fmt.number(Number(item.episodes) || 0, 0) })))
      .join('');
    const top = (Array.isArray(summary.top_rated) ? summary.top_rated : []).map((item) => row(item, `★ ${Number(item.score) || ''}`)).join('');
    const lists =
      most || top
        ? `<div class="year-lists">${most ? `<div><h3>${esc(t.year_most)}</h3>${most}</div>` : ''}${
            top ? `<div><h3>${esc(t.year_top)}</h3>${top}</div>` : ''
          }</div>`
        : '';
    return `
      <section class="year">
        <h2 class="year-head"><ha-icon icon="mdi:party-popper"></ha-icon>${esc(fill(t.year_title, { year: summary.year ?? '' }))}</h2>
        <div class="stats">${stats}</div>
        ${lists}
        ${summary.exact ? '' : `<div class="year-note">${esc(t.year_note)}</div>`}
      </section>`;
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
    const score = this._rateButton('manga', item, t);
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
        : `<div class="steps-wrap">
            <button class="add" data-action="chapter" data-id="${id}" ${pending ? 'disabled' : ''} aria-label="${esc(label)}" title="${esc(label)}">${pending ? '<span class="spin"></span>' : '+1'}</button>
            ${this._backButton('m', id, pending, fill(t.step_undo_chapter, { n: read, title: item.title }))}
          </div>`;
    return `
      <div class="item${button ? ' steps' : ''}">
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
    // Anime on your list first, then the others: what fits your taste best, or the most popular (the order MyAnimeList gives).
    const taste = attrs.taste && typeof attrs.taste === 'object' ? attrs.taste : null;
    if (taste) this._taste = taste;
    const byTaste = Boolean(taste) && (this._seasonSort || this._config.season_sort) !== 'popular';
    const mine = items.filter((item) => item.status);
    const others = items.filter((item) => !item.status);
    if (byTaste) others.sort(SORTS.match);
    const shown = [...mine, ...others].slice(0, Math.max(max, mine.length));
    const order = taste
      ? `<div class="media" role="group" aria-label="${esc(t.season_sort)}">${[
          ['taste', t.by_taste],
          ['popular', t.by_popular],
        ]
          .map(([sort, label]) => `<button data-action="season-sort" data-sort="${sort}" aria-pressed="${(sort === 'taste') === byTaste}">${esc(label)}</button>`)
          .join('')}</div>`
      : '';
    const name = t.seasons[attrs.season] ? `${t.seasons[attrs.season]} ${attrs.year}` : '';
    const link = httpsUrl(attrs.url);
    const body = shown.length
      ? `<div class="season">${shown.map((item) => this._tile(item, fmt)).join('')}</div>`
      : `<div class="empty">${esc(t.nothing_season)}</div>`;
    return `
      <section>
        <div class="list-head"><h2>${esc(t.season)}${name ? `<span class="count">${esc(name)}</span>` : ''}</h2>${order}</div>
        ${body}
        ${link ? `<a class="more" href="${esc(link)}" target="_blank" rel="noreferrer">${esc(t.season_more)}</a>` : ''}
      </section>`;
  }

  _tile(item, fmt, when = '') {
    const t = fmt.t;
    const id = Number(item.id);
    const url = httpsUrl(item.url);
    const picture = httpsUrl(item.picture);
    const type = item.media_type === 'movie' ? t.movie : String(item.media_type || '').replace('_', ' ').toUpperCase();
    const meta = [
      when,
      Number(item.mean) > 0 ? `★ ${fmt.number(Number(item.mean), 2)}` : '',
      type,
      Number(item.episodes) > 0 && item.media_type !== 'movie' ? fill(t.eps, { n: Number(item.episodes) }) : '',
    ].filter(Boolean);
    const hint = item.prequel_title ? fill(t.after, { title: item.prequel_title }) : '';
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
        <a class="tile-title" href="${esc(url)}" target="_blank" rel="noreferrer"${hint ? ` title="${esc(hint)}"` : ''}>${esc(item.title)}</a>
        ${meta.length ? `<div class="tile-meta">${esc(meta.join(' · '))}</div>` : ''}
        ${this._whyButton(item, fmt)}
      </div>`;
  }

  /* The genres that make an anime fit your taste; opens the explanation. Nothing when it does not stand out. */
  _whyButton(item, fmt) {
    if (!(Number(item.match) > 0) || !Array.isArray(item.why) || !item.why.length) return '';
    const label = fill(fmt.t.why_label, { title: item.title });
    return `<button class="why" data-action="why" data-id="${Number(item.id)}" title="${esc(label)}" aria-label="${esc(
      `${item.why.map((name) => fmt.genre(name)).join(', ')}. ${label}`
    )}"><ha-icon icon="mdi:heart"></ha-icon><span>${esc(item.why.map((name) => fmt.genre(name)).join(', '))}</span></button>`;
  }

  /* New seasons and sequels of anime you completed or are watching; hidden when there are none. */
  _newSeasonsSection(keys, fmt) {
    const t = fmt.t;
    const state = keys.new_seasons && this._hass.states[keys.new_seasons];
    const items = state && state.state !== 'unavailable' && Array.isArray(state.attributes?.items) ? state.attributes.items : [];
    this._newSeasons = items;
    if (!items.length) return '';
    const max = Math.max(1, Number(this._config.season_items) || 12);
    return `
      <section>
        <h2>${esc(t.new_seasons)}<span class="count">${esc(fmt.number(items.length, 0))}</span></h2>
        <div class="season">${items.slice(0, max).map((item) => this._tile(item, fmt, this._startText(item, fmt))).join('')}</div>
      </section>`;
  }

  _startText(item, fmt) {
    const t = fmt.t;
    if (item.start && item.start > fmt.dayKey(new Date())) return fill(t.starts, { date: fmt.calendarDay(item.start) });
    if (item.airing === 'currently_airing') return t.airing;
    if (item.airing === 'finished_airing') return t.released;
    const [season, year] = String(item.season || '').split(' ');
    return t.seasons[season] && year ? `${t.seasons[season]} ${year}` : '';
  }

  /* A picker for the list status, with Remove as the last choice. A rewatch or reread shows as Watching or Reading, as on MyAnimeList. */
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
    } aria-label="${esc(fill(t.status_label, { title: item.title }))}">${options}<hr><option value="${REMOVE}">${esc(t.remove)}</option></select></span>`;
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
    let tools = '';
    if (data) {
      const all = Array.isArray(data.items) ? data.items : [];
      if (data.taste) this._taste = data.taste;
      const filter = this._filters[list.media];
      const sorts = this._sortsFor(data, all);
      const sort = sorts.includes(this._sorts[list.media]) ? this._sorts[list.media] : 'recent';
      const items = all.filter((item) => passes(list.media, item, filter));
      if (SORTS[sort]) items.sort(SORTS[sort]);
      const rest = items.length - list.shown;
      if (all.length) tools = this._listTools(all, items.length, sorts, sort, fmt);
      if (!all.length) body = `<div class="empty">${esc(fill(t.list_empty, { status: labels[list.status] }))}</div>`;
      else if (!items.length) body = `<div class="empty">${esc(t.filter_none)}</div>`;
      else {
        body = `<div class="list">${items.slice(0, list.shown).map((item) => this._listItem(list.media, item, fmt, sort === 'match')).join('')}</div>${
          rest > 0 ? `<button class="more-btn" data-action="list-more">${esc(t.show_more)} (${esc(fmt.number(rest, 0))})</button>` : ''
        }`;
      }
    } else {
      body = `<div class="empty">${esc(list.failed ? t.list_failed : t.list_loading)}</div>`;
    }
    return `
      <section>
        <div class="list-head"><h2>${esc(t.my_list)}</h2><div class="head-actions">${media}<button class="icon-btn" data-action="open-pick" aria-label="${esc(
          t.pick
        )}" title="${esc(t.pick)}"><ha-icon icon="mdi:dice-5-outline"></ha-icon></button><button class="icon-btn" data-action="open-search" aria-label="${esc(
          t.search_label
        )}" title="${esc(t.search_label)}"><ha-icon icon="mdi:magnify"></ha-icon></button></div></div>
        <div class="tabs" role="group" aria-label="${esc(t.my_list)}">${tabs}</div>
        ${tools}
        ${body}
      </section>`;
  }

  /* The orders that make sense for what is shown. */
  _sortsFor(data, items) {
    const anime = data.media === 'anime';
    return [
      'recent',
      ...(anime && data.taste && data.status !== 'completed' ? ['match'] : []),
      'mean',
      ...(items.some((item) => Number(item.score) > 0) ? ['own'] : []),
      ...(anime ? ['short', 'newest'] : []),
      'title',
    ];
  }

  /* Under the tabs: the filter (folded away until asked for) and the order. */
  _listTools(all, found, sorts, sort, fmt) {
    const t = fmt.t;
    const list = this._list;
    const active = Object.values(this._filters[list.media]).filter(Boolean).length;
    const options = sorts.map((key) => `<option value="${key}"${key === sort ? ' selected' : ''}>${esc(t.sorts[key])}</option>`).join('');
    return `
      <div class="list-tools">
        <button class="filter-btn${active ? ' on' : ''}" data-action="list-filter" aria-expanded="${list.open}"><ha-icon icon="mdi:filter-variant"></ha-icon>${esc(
          t.filter
        )}${active ? ` · ${active}` : ''}</button>
        <span class="status-wrap"><select class="status pick${sort === 'recent' ? '' : ' on'}" data-sort-of="${list.media}" aria-label="${esc(t.sort)}">
          <optgroup label="${esc(t.sort)}">${options}</optgroup></select></span>
      </div>
      ${list.open ? this._filterSelects(list.media, all, fmt) : ''}
      ${active ? this._filterLine(list.media, found, all.length, fmt) : ''}`;
  }

  _filterLine(media, found, total, fmt) {
    const t = fmt.t;
    return `<div class="filter-line"><span aria-live="polite">${esc(
      fill(t.filter_count, { n: fmt.number(found, 0), t: fmt.number(total, 0) })
    )}</span><button class="text-btn" data-action="filter-clear" data-media="${media}">${esc(t.filter_clear)}</button></div>`;
  }

  /* The pickers of the filter. Each choice says how many there are with the rest of the filter; choices without any are left out. */
  _filterSelects(media, all, fmt) {
    const t = fmt.t;
    const filter = this._filters[media];
    const under = (key) => all.filter((item) => passes(media, item, filter, key));
    const count = (key, value, items) => items.filter((item) => passes(media, item, { ...NO_FILTER, [key]: value })).length;
    const option = (key, value, label, items) => {
      const n = count(key, value, items);
      const chosen = filter[key] === value;
      return n || chosen ? `<option value="${esc(value)}"${chosen ? ' selected' : ''}>${esc(label)} (${esc(fmt.number(n, 0))})</option>` : '';
    };
    const select = (key, options) =>
      `<span class="status-wrap"><select class="status pick${filter[key] ? ' on' : ''}" data-filter="${key}" data-media="${media}" aria-label="${esc(
        t[`filter_${key}`]
      )}"><option value="">${esc(filter[key] ? t.filter_all[key] : t[`filter_${key}`])}</option>${options}</select></span>`;

    const forGenre = under('genre');
    const names = new Set(forGenre.flatMap((item) => (Array.isArray(item.genres) ? item.genres : [])));
    if (filter.genre) names.add(filter.genre);
    const genres = [...names]
      .map((name) => [name, fmt.genre(name)])
      .sort((a, b) => a[1].localeCompare(b[1], fmt.lang))
      .map(([name, label]) => option('genre', name, label, forGenre))
      .join('');

    const forType = under('type');
    const kinds = media === 'anime' ? Object.keys(t.types) : [...new Set([...all.map((item) => typeOf(media, item)), filter.type])].filter(Boolean).sort();
    const typeLabel = (value) => t.types[value] || value.replace(/_/g, ' ').replace(/^./, (c) => c.toUpperCase());
    const types = kinds.map((value) => option('type', value, typeLabel(value), forType)).join('');

    const forLength = media === 'anime' ? under('length') : [];
    const lengths = Object.keys(LENGTHS)
      .map((value) => option('length', value, t.lengths[value], forLength))
      .join('');

    const forScore = under('score');
    const scores = (whose) =>
      SCORES.filter((value) => value.startsWith(`${whose}-`))
        .map((value) => option('score', value, fill(whose === 'own' ? t.score_own_from : t.score_from, { n: fmt.number(Number(value.split('-')[1]), value.includes('.') ? 1 : 0) }), forScore))
        .join('');
    const others = scores('others');
    const scored = all.some((item) => Number(item.score) > 0);
    const own = scored || filter.score.startsWith('own') || filter.score === 'open' ? scores('own') + (scored || filter.score === 'open' ? option('score', 'open', t.score_open, forScore) : '') : '';
    const score =
      (others ? `<optgroup label="${esc(t.score_others)}">${others}</optgroup>` : '') + (own ? `<optgroup label="${esc(t.score_own)}">${own}</optgroup>` : '');

    return `<div class="filters" role="group" aria-label="${esc(t.filter)}">${select('genre', genres)}${media === 'anime' ? select('length', lengths) : ''}${select(
      'type',
      types
    )}${select('score', score)}</div>`;
  }

  /* A choice in the filter or the order. */
  _onPick(select) {
    const root = this._dialog.contains(select) ? this._dialog : this._main;
    const { filter: key, media, sortOf } = select.dataset;
    if (sortOf) this._sorts[sortOf] = select.value;
    else this._filters[media] = { ...this._filters[media], [key]: select.value };
    this._afterFilter();
    root.querySelector(sortOf ? '[data-sort-of]' : `[data-filter="${key}"]`)?.focus({ preventScroll: true });
  }

  _afterFilter() {
    this._list.shown = 0;
    this._render(true);
    if (this._panel?.mode === 'pick') {
      this._pickFilter();
      this._renderPanel();
    }
  }

  /* The score of an anime or manga: a button that opens the score dialog, with the score or "Rate". */
  _rateButton(kind, item, t) {
    const scored = Number(item.score) > 0;
    const label = fill(scored ? t.rate_change_label : t.rate_add_label, { title: item.title });
    return `<button class="rate-btn${scored ? '' : ' empty'}" data-action="rate" data-kind="${kind}" data-id="${Number(item.id)}" aria-label="${esc(
      label
    )}" title="${esc(label)}">★ ${scored ? esc(Number(item.score)) : esc(t.rate_add)}</button>`;
  }

  _listItem(kind, item, fmt, byTaste = false) {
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
    const score = this._rateButton(kind, item, t);
    const facts = [Number(item.mean) > 0 ? fill(t.average, { n: fmt.number(Number(item.mean), 2) }) : '', this._genresText(item, fmt)].filter(Boolean).join(' · ');
    return `
      <div class="item">
        <a class="cover" href="${esc(url)}" target="_blank" rel="noreferrer" tabindex="-1" aria-hidden="true">${
          picture ? `<img src="${esc(picture)}" alt="" loading="lazy" referrerpolicy="no-referrer">` : ''
        }</a>
        <div class="body">
          <a class="name" href="${esc(url)}" target="_blank" rel="noreferrer">${esc(item.title)}</a>
          ${(byTaste && this._whyButton(item, fmt)) || (facts ? `<div class="genres">${esc(facts)}</div>` : '')}
          <div class="meta">${progress ? `<span>${esc(progress)}</span>` : ''}${score}${this._statusSelect(kind, item, t)}</div>
        </div>
      </div>`;
  }

  _genresText(item, fmt) {
    return (Array.isArray(item.genres) ? item.genres : []).map((name) => fmt.genre(name)).join(', ');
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

  /* The anime or manga shown in the search or tip dialog. */
  _panelItems(kind) {
    const panel = this._panel;
    if (!panel) return [];
    if (panel.mode === 'search') return panel.media === kind && Array.isArray(panel.items) ? panel.items : [];
    return kind === 'anime' && panel.current ? [panel.current] : [];
  }

  _findItem(kind, id) {
    const lists = kind === 'manga' ? [this._manga] : [this._items, this._season, this._newSeasons];
    if (this._list.data?.media === kind && Array.isArray(this._list.data.items)) lists.push(this._list.data.items);
    lists.push(this._panelItems(kind));
    for (const list of lists) {
      const item = list.find((entry) => Number(entry.id) === id);
      if (item) return item;
    }
    return null;
  }

  _onChange(event) {
    const select = event.composedPath().find((el) => el instanceof HTMLSelectElement && el.classList.contains('status'));
    if (!select || select.disabled) return;
    if (select.classList.contains('pick')) {
      this._onPick(select);
      return;
    }
    if (select.value === REMOVE) {
      // Nothing has changed yet, so the picker shows the real status again; the dialog asks first.
      select.value = [...select.options].find((option) => option.defaultSelected)?.value ?? '';
      this._openRemove(select.dataset.kind, Number(select.dataset.id));
      return;
    }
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
    this._renderResults();
    try {
      await this._hass.callService(DOMAIN, manga ? 'set_manga_list_status' : 'set_list_status', this._serviceData(data));
      const label = (manga ? t.status_manga : t.status_anime)[status] || status;
      this._toast(fill(t.status_toast, { title: item.title, status: label }), {
        text: t.undo,
        action: () => this._undoStatus(kind, id, before),
      });
      // The dialog keeps its own copy of what it shows.
      for (const shown of this._panelItems(kind)) if (Number(shown.id) === id) shown.status = status;
      if (!this._panel && status === 'completed' && before.status !== 'completed' && !(Number(item.score) > 0)) this._openRating(kind, item, true);
    } catch (err) {
      // Home Assistant shows the error itself; the picker goes back to the real status.
    } finally {
      this._pending.delete(key);
      this._list.key = '';
      this._render(true);
      this._renderResults();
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

  /* Asks whether to take an anime or manga off the list, and says what goes with it. */
  _openRemove(kind, id) {
    const item = this._findItem(kind, id);
    if (!item || !this._hass || this._pending.has(`s${kind}${id}`)) return;
    const t = strings(this._hass.locale?.language);
    const manga = kind === 'manga';
    const count = Number(manga ? item.chapters : item.watched) || 0;
    const total = Number(manga ? item.total_chapters : item.total) || 0;
    const progress = fill(total ? (manga ? t.ch_of : t.ep_of) : manga ? t.ch : t.ep, { n: count, t: total }).toLowerCase();
    const lost = [
      count ? fill(t.remove_progress, { p: progress }) : '',
      Number(item.score) > 0 ? fill(t.remove_score, { n: Number(item.score) }) : '',
    ].filter(Boolean);
    this._removing = { kind, id, title: item.title, picture: httpsUrl(item.picture), lost: lost.join(t.and), busy: false };
    this._renderRemove();
    if (!this._confirm.open) {
      try {
        this._confirm.showModal();
      } catch (err) {
        this._confirm.show();
      }
    }
    // Focus the dialog itself, so Enter does not remove anything by accident.
    this._confirm.querySelector('.rate')?.focus();
  }

  _renderRemove() {
    const removing = this._removing;
    if (!removing) return;
    const t = strings(this._hass?.locale?.language);
    const busy = removing.busy ? 'disabled' : '';
    this._confirm.setAttribute('aria-label', t.remove_title);
    this._confirm.innerHTML = `
      <div class="rate" tabindex="-1" autofocus>
        <div class="rate-head">
          ${removing.picture ? `<img class="rate-cover" src="${esc(removing.picture)}" alt="" referrerpolicy="no-referrer">` : ''}
          <div>
            <div class="rate-title">${esc(t.remove_title)}</div>
            <div class="rate-sub">${esc(fill(t.remove_question, { title: removing.title }))}</div>
            ${removing.lost ? `<div class="rate-sub">${esc(fill(t.remove_lost, { what: removing.lost }))}</div>` : ''}
          </div>
        </div>
        <div class="rate-actions">
          <button class="text-btn" data-action="remove-cancel">${esc(t.cancel)}</button>
          <button class="fill-btn danger" data-action="remove-confirm" ${busy}>${esc(t.remove_confirm)}</button>
        </div>
      </div>`;
    this._hideBrokenImages(this._confirm);
  }

  async _remove() {
    const removing = this._removing;
    if (!removing || removing.busy || !this._hass) return;
    const { kind, id, title } = removing;
    const key = `s${kind}${id}`;
    const t = strings(this._hass.locale?.language);
    const manga = kind === 'manga';
    removing.busy = true;
    this._pending.add(key);
    this._renderRemove();
    this._render(true);
    this._renderResults();
    try {
      await this._hass.callService(DOMAIN, manga ? 'remove_manga' : 'remove_anime', this._serviceData(manga ? { manga_id: id } : { anime_id: id }));
      // The search dialog keeps its own copy of what it shows; there it can be added again.
      for (const shown of this._panelItems(kind)) {
        if (Number(shown.id) === id) Object.assign(shown, { status: null, score: null, ...(manga ? { chapters: 0, volumes: 0, rereading: false } : { watched: 0, rewatching: false }) });
      }
      this._toast(fill(t.removed_toast, { title }));
      if (this._removing === removing) this._confirm.close();
    } catch (err) {
      // Home Assistant shows the error itself; the dialog stays open to try again.
      removing.busy = false;
      if (this._removing === removing) this._renderRemove();
    } finally {
      this._pending.delete(key);
      this._list.key = '';
      this._render(true);
      this._renderResults();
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
    if (action === 'list-filter') {
      list.open = !list.open;
      this._render(true);
      this._main.querySelector('.filter-btn')?.focus({ preventScroll: true });
      return;
    }
    if (action === 'filter-clear') {
      this._filters[button.dataset.media] = { ...NO_FILTER };
      this._afterFilter();
      return;
    }
    if (action === 'season-sort') {
      this._seasonSort = button.dataset.sort;
      this._render(true);
      return;
    }
    if (action === 'step-back') {
      this._stepBack(button.dataset.kind, Number(button.dataset.id));
      return;
    }
    if (action === 'why') {
      this._openWhy(Number(button.dataset.id));
      return;
    }
    if (action === 'rate-score') {
      this._saveScore(Number(button.dataset.score));
      return;
    }
    if (action === 'rate-later' || action === 'dialog-close') {
      this._dialog.close();
      return;
    }
    if (action === 'remove-cancel') {
      this._confirm.close();
      return;
    }
    if (action === 'remove-confirm') {
      this._remove();
      return;
    }
    if (action === 'open-search' || action === 'open-pick') {
      this._openPanel(action === 'open-search' ? 'search' : 'pick');
      return;
    }
    if (action === 'search-media') {
      const panel = this._panel;
      if (panel?.mode === 'search' && button.dataset.media !== panel.media) {
        const value = this._dialog.querySelector('.search-input')?.value || '';
        Object.assign(panel, { media: button.dataset.media, items: null, query: '' });
        this._renderPanel();
        this._search(value);
      }
      return;
    }
    if (action === 'pick-source') {
      if (this._panel?.mode === 'pick' && button.dataset.source !== this._panel.source) this._pickLoad(button.dataset.source);
      return;
    }
    if (action === 'pick-next') {
      this._pickNext();
      return;
    }
    if (action === 'pick-set') {
      this._pickSet(button.dataset.status);
      return;
    }
    if (action === 'search-add') {
      this._searchAdd(button.dataset.kind, Number(button.dataset.id));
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
      if (!completed) this._keepStep(`a${id}`, before);
      else {
        // It leaves the Watching list, and the button to take it back with it.
        this._dropSteps(`a${id}`);
        this._toast(fill(t.completed_toast, { title: item.title }), { text: t.undo, action: () => this._undo(id, before, true) });
        if (!(Number(response?.score) > 0)) this._openRating('anime', item, true);
      }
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
      if (!completed) this._keepStep(`m${id}`, before);
      else {
        this._dropSteps(`m${id}`);
        this._toast(fill(t.manga_completed_toast, { title: item.title }), { text: t.undo, action: () => this._undoManga(id, before, true) });
        if (!(Number(response?.score) > 0)) this._openRating('manga', item, true);
      }
    } catch (err) {
      // Home Assistant shows the error itself.
    } finally {
      this._pending.delete(`m${id}`);
      this._render(true);
    }
  }

  async _undoManga(id, before, say = false) {
    if (!this._hass) return false;
    const t = strings(this._hass.locale?.language);
    try {
      await this._hass.callService(
        DOMAIN,
        'set_manga_list_status',
        this._serviceData({ manga_id: id, status: before.status, chapters: before.chapters, volumes: before.volumes, is_rereading: before.is_rereading })
      );
      if (say) this._toast(t.undone);
      return true;
    } catch (err) {
      // Home Assistant shows the error itself.
      return false;
    }
  }

  async _plan(id) {
    const item = [...this._season, ...this._newSeasons].find((entry) => Number(entry.id) === id);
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

  async _undo(id, before, say = false) {
    if (!this._hass) return false;
    const t = strings(this._hass.locale?.language);
    try {
      await this._hass.callService(
        DOMAIN,
        'set_list_status',
        this._serviceData({ anime_id: id, status: before.status, episodes: before.episodes, is_rewatching: before.is_rewatching })
      );
      if (say) this._toast(t.undone);
      return true;
    } catch (err) {
      // Home Assistant shows the error itself.
      return false;
    }
  }

  /* The score dialog: after finishing an anime or manga, or from a Completed item under My list. */
  _openRating(kind, item, finished) {
    if (!this._hass) return;
    this._panel = null;
    this._dialog.classList.remove('wide');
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

  /* The search dialog and the "What to watch?" dialog share the dialog of the score. */
  _openPanel(mode) {
    if (!this._hass) return;
    this._rating = null;
    const mangaOn = Boolean(this._find()?.reading);
    this._panel =
      mode === 'search'
        ? { mode, media: mangaOn && this._list.media === 'manga' ? 'manga' : 'anime', mangaOn, query: '', items: null, loading: false, failed: false, seq: 0 }
        : { mode, source: 'plan', all: [], pool: [], queue: [], current: null, loading: false, failed: false, busy: false, seq: 0 };
    this._dialog.classList.toggle('wide', mode === 'search');
    this._renderPanel();
    this._showDialog();
    if (mode === 'search') this._dialog.querySelector('.search-input')?.focus();
    else {
      this._dialog.querySelector('.panel')?.focus();
      this._pickLoad('plan');
    }
  }

  _showDialog() {
    if (this._dialog.open) return;
    try {
      this._dialog.showModal();
    } catch (err) {
      this._dialog.show();
    }
  }

  /* Why an anime fits your taste: what you usually give its genres. */
  _openWhy(id) {
    const list = this._list.data?.media === 'anime' && Array.isArray(this._list.data.items) ? this._list.data.items : [];
    const item = [...this._season, ...list].find((entry) => Number(entry.id) === id && Array.isArray(entry.why));
    if (!item || !this._taste || !this._hass) return;
    this._rating = null;
    this._panel = { mode: 'why', item, taste: this._taste };
    this._dialog.classList.remove('wide');
    this._renderPanel();
    this._showDialog();
    this._dialog.querySelector('.panel')?.focus();
  }

  _renderWhy({ item, taste }) {
    const fmt = this._fmt || new Fmt(this._hass);
    const t = fmt.t;
    const usual = Number(taste.mean) || 0;
    const known = (name) => taste.genres?.[name];
    const rows = [...(item.genres || [])]
      .sort((a, b) => (known(b)?.mean ?? 0) - (known(a)?.mean ?? 0))
      .map((name) => {
        const genre = known(name);
        const mean = genre ? fmt.number(Number(genre.mean), 1) : '–';
        const count = genre ? fill(t.why_count, { n: fmt.number(Number(genre.count), 0) }) : t.why_new;
        return `<div class="why-row"><span>${esc(fmt.genre(name))}</span><span class="n${item.why.includes(name) ? ' up' : ''}">${
          item.why.includes(name) ? '♥ ' : ''
        }${esc(mean)}</span><span class="c">${esc(count)}</span></div>`;
      })
      .join('');
    const picture = httpsUrl(item.picture);
    this._dialog.setAttribute('aria-label', t.why_title);
    this._dialog.innerHTML = `
      <div class="panel" tabindex="-1">
        <div class="rate-head">
          ${picture ? `<img class="rate-cover" src="${esc(picture)}" alt="" referrerpolicy="no-referrer">` : ''}
          <div>
            <div class="rate-title">${esc(t.why_title)}</div>
            <div class="rate-sub">${esc(item.title)}</div>
          </div>
        </div>
        <div class="rate-sub">${esc(fill(t.why_intro, { m: fmt.number(usual, 1) }))}</div>
        <div class="why-list">${rows}</div>
        ${Number(item.mean) > 0 ? `<div class="rate-sub">${esc(fill(t.why_others, { n: fmt.number(Number(item.mean), 1) }))}</div>` : ''}
        <div class="rate-actions"><button class="text-btn" data-action="dialog-close">${esc(t.close)}</button></div>
      </div>`;
    this._hideBrokenImages(this._dialog);
  }

  _renderPanel() {
    const panel = this._panel;
    if (!panel) return;
    if (panel.mode === 'why') {
      this._renderWhy(panel);
      return;
    }
    const t = strings(this._hass?.locale?.language);
    if (panel.mode === 'search') {
      const input = this._dialog.querySelector('.search-input');
      const value = input ? input.value : panel.query;
      const media = panel.mangaOn
        ? `<div class="media" role="group">${['anime', 'manga']
            .map((m) => `<button data-action="search-media" data-media="${m}" aria-pressed="${m === panel.media}">${esc(t[m])}</button>`)
            .join('')}</div>`
        : '';
      this._dialog.setAttribute('aria-label', t.search_label);
      this._dialog.innerHTML = `
        <div class="panel" tabindex="-1">
          <div class="panel-head"><div class="rate-title">${esc(t.search)}</div>${media}</div>
          <input class="search-input" type="search" enterkeyhint="search" autocomplete="off" spellcheck="false"
            placeholder="${esc(t.search_placeholder)}" aria-label="${esc(t.search_label)}" value="${esc(value)}">
          <div class="results" aria-live="polite"></div>
          <div class="rate-actions"><button class="text-btn" data-action="dialog-close">${esc(t.close)}</button></div>
        </div>`;
      this._renderResults();
      return;
    }
    this._dialog.setAttribute('aria-label', t.pick);
    const sources = `<div class="media" role="group">${[
      ['plan', t.pick_plan],
      ['suggested', t.pick_suggested],
    ]
      .map(([source, label]) => `<button data-action="pick-source" data-source="${source}" aria-pressed="${source === panel.source}">${esc(label)}</button>`)
      .join('')}</div>`;
    const item = panel.current;
    let body;
    if (panel.loading) body = `<div class="empty">${esc(t.pick_loading)}</div>`;
    else if (panel.failed) body = `<div class="empty">${esc(t.pick_failed)}</div>`;
    else if (!item && panel.all.length) body = `<div class="empty">${esc(t.filter_none)}</div>`;
    else if (!item) body = `<div class="empty">${esc(panel.source === 'plan' ? t.pick_empty_plan : t.pick_empty_suggested)}</div>`;
    else body = this._pickCard(item, t);
    const fmt = this._fmt || new Fmt(this._hass);
    const filtered = Object.values(this._filters.anime).some(Boolean);
    const filters =
      !panel.loading && panel.all.length
        ? `${this._filterSelects('anime', panel.all, fmt)}${filtered ? this._filterLine('anime', panel.pool.length, panel.all.length, fmt) : ''}`
        : '';
    const busy = panel.busy ? 'disabled' : '';
    const buttons =
      item && !panel.loading
        ? `${panel.pool.length > 1 ? `<button class="text-btn" data-action="pick-next" ${busy}>${esc(t.pick_another)}</button>` : ''}${
            item.status ? '' : `<button class="text-btn" data-action="pick-set" data-status="plan_to_watch" ${busy}>${esc(t.plan)}</button>`
          }<button class="fill-btn" data-action="pick-set" data-status="watching" ${busy}>${esc(t.pick_start)}</button>`
        : '';
    this._dialog.innerHTML = `
      <div class="panel" tabindex="-1">
        <div class="panel-head"><div class="rate-title">${esc(t.pick)}</div>${sources}</div>
        ${filters}
        ${body}
        <div class="rate-actions"><button class="text-btn" data-action="dialog-close">${esc(t.close)}</button>${buttons}</div>
      </div>`;
    this._hideBrokenImages(this._dialog);
  }

  _pickCard(item, t) {
    const fmt = this._fmt || new Fmt(this._hass);
    const url = httpsUrl(item.url);
    const picture = httpsUrl(item.picture);
    const stream = (Array.isArray(item.streaming) ? item.streaming : []).find((link) => httpsUrl(link?.url));
    return `
      <div class="pick-card">
        <a class="pick-cover" href="${esc(url)}" target="_blank" rel="noreferrer" tabindex="-1" aria-hidden="true">${
          picture ? `<img src="${esc(picture)}" alt="" referrerpolicy="no-referrer">` : ''
        }</a>
        <div class="pick-body">
          <a class="pick-title" href="${esc(url)}" target="_blank" rel="noreferrer">${esc(item.title)}</a>
          <div class="meta">${esc(this._animeFacts(item, fmt).join(' · '))}</div>
          ${this._genresText(item, fmt) ? `<div class="meta">${esc(this._genresText(item, fmt))}</div>` : ''}
          ${
            stream
              ? `<div class="meta"><a class="stream" href="${esc(httpsUrl(stream.url))}" target="_blank" rel="noreferrer"><ha-icon icon="mdi:play-circle-outline"></ha-icon>${esc(
                  stream.site
                )}</a></div>`
              : ''
          }
        </div>
      </div>`;
  }

  /* Type, length, season and mean score of an anime, for the dialogs. */
  _animeFacts(item, fmt) {
    const t = fmt.t;
    const type = item.media_type === 'movie' ? t.movie : String(item.media_type || '').replace('_', ' ').toUpperCase();
    const [season, year] = String(item.season || '').split(' ');
    return [
      type,
      Number(item.total) > 0 && item.media_type !== 'movie' ? fill(t.eps, { n: Number(item.total) }) : '',
      t.seasons[season] && year ? `${t.seasons[season]} ${year}` : '',
      Number(item.mean) > 0 ? `★ ${fmt.number(Number(item.mean), 2)}` : '',
    ].filter(Boolean);
  }

  /* The results under the search field; drawn on their own, so the field keeps its focus and text. */
  _renderResults() {
    const panel = this._panel;
    const box = panel?.mode === 'search' ? this._dialog.querySelector('.results') : null;
    if (!box) return;
    const t = strings(this._hass?.locale?.language);
    const fmt = this._fmt || new Fmt(this._hass);
    if (panel.loading) box.innerHTML = `<div class="empty">${esc(t.searching)}</div>`;
    else if (panel.failed) box.innerHTML = `<div class="empty">${esc(t.search_failed)}</div>`;
    else if (!panel.items || panel.query.length < 3) box.innerHTML = `<div class="empty">${esc(t.search_hint)}</div>`;
    else if (!panel.items.length) box.innerHTML = `<div class="empty">${esc(fill(t.search_none, { q: panel.query }))}</div>`;
    else box.innerHTML = panel.items.map((item) => this._resultItem(panel.media, item, fmt)).join('');
    this._hideBrokenImages(box);
  }

  _resultItem(kind, item, fmt) {
    const t = fmt.t;
    const id = Number(item.id);
    const url = httpsUrl(item.url);
    const picture = httpsUrl(item.picture);
    const facts =
      kind === 'manga'
        ? [
            String(item.media_type || '').replace('_', ' ').toUpperCase(),
            Number(item.total_chapters) > 0 ? fill(t.ch, { n: Number(item.total_chapters) }) : '',
            Number(item.mean) > 0 ? `★ ${fmt.number(Number(item.mean), 2)}` : '',
          ].filter(Boolean)
        : this._animeFacts(item, fmt);
    let action;
    if (item.status) action = this._statusSelect(kind, item, t);
    else {
      const pending = this._pending.has(`s${kind}${id}`);
      const label = fill(kind === 'manga' ? t.plan_read_label : t.plan_label, { title: item.title });
      const text = kind === 'manga' ? t.status_manga.plan_to_read : t.plan;
      action = `<button class="chip-btn" data-action="search-add" data-kind="${kind}" data-id="${id}" ${pending ? 'disabled' : ''} aria-label="${esc(
        label
      )}">${pending ? '<span class="spin"></span>' : '<ha-icon icon="mdi:bookmark-plus-outline"></ha-icon>'}${esc(text)}</button>`;
    }
    return `
      <div class="item">
        <a class="cover" href="${esc(url)}" target="_blank" rel="noreferrer" tabindex="-1" aria-hidden="true">${
          picture ? `<img src="${esc(picture)}" alt="" loading="lazy" referrerpolicy="no-referrer">` : ''
        }</a>
        <div class="body">
          <a class="name" href="${esc(url)}" target="_blank" rel="noreferrer">${esc(item.title)}</a>
          ${facts.length ? `<div class="meta">${esc(facts.join(' · '))}</div>` : ''}
          <div class="meta">${action}</div>
        </div>
      </div>`;
  }

  async _search(raw) {
    const panel = this._panel;
    if (!panel || panel.mode !== 'search' || !this._hass) return;
    const query = String(raw || '').trim();
    // The same text again (Enter after the pause) does not search twice.
    if (query === panel.query && (panel.items || panel.loading)) return;
    panel.query = query;
    const seq = (panel.seq += 1);
    if (query.length < 3) {
      Object.assign(panel, { items: null, loading: false, failed: false });
      this._renderResults();
      return;
    }
    Object.assign(panel, { loading: true, failed: false });
    this._renderResults();
    try {
      const result = await this._hass.callService(DOMAIN, 'search', this._serviceData({ media: panel.media, query }), undefined, false, true);
      if (this._panel !== panel || panel.seq !== seq) return;
      panel.items = Array.isArray(result?.response?.items) ? result.response.items : [];
    } catch (err) {
      if (this._panel !== panel || panel.seq !== seq) return;
      Object.assign(panel, { items: null, failed: true });
    }
    panel.loading = false;
    this._renderResults();
  }

  async _searchAdd(kind, id) {
    const panel = this._panel;
    const item = this._panelItems(kind).find((entry) => Number(entry.id) === id);
    const key = `s${kind}${id}`;
    if (!item || !this._hass || this._pending.has(key)) return;
    const t = strings(this._hass.locale?.language);
    const manga = kind === 'manga';
    const status = manga ? 'plan_to_read' : 'plan_to_watch';
    this._pending.add(key);
    this._renderResults();
    try {
      await this._hass.callService(
        DOMAIN,
        manga ? 'set_manga_list_status' : 'set_list_status',
        this._serviceData(manga ? { manga_id: id, status } : { anime_id: id, status })
      );
      item.status = status;
      this._toast(fill(manga ? t.planned_read_toast : t.planned_toast, { title: item.title }));
    } catch (err) {
      // Home Assistant shows the error itself.
    } finally {
      this._pending.delete(key);
      this._list.key = '';
      this._render(true);
      if (this._panel === panel) this._renderResults();
    }
  }

  /* "What to watch?": a random anime from Plan to watch (only what is already out) or from the suggestions. */
  async _pickLoad(source) {
    const panel = this._panel;
    if (!panel || panel.mode !== 'pick' || !this._hass) return;
    const seq = (panel.seq += 1);
    Object.assign(panel, { source, loading: true, failed: false, busy: false, current: null, all: [], pool: [], queue: [] });
    this._renderPanel();
    try {
      const result =
        source === 'plan'
          ? await this._hass.callService(DOMAIN, 'get_list', this._serviceData({ media: 'anime', status: 'plan_to_watch' }), undefined, false, true)
          : await this._hass.callService(DOMAIN, 'get_suggestions', this._serviceData({}), undefined, false, true);
      if (this._panel !== panel || panel.seq !== seq) return;
      let items = Array.isArray(result?.response?.items) ? result.response.items : [];
      if (source === 'plan') items = items.filter((item) => item.airing !== 'not_yet_aired');
      panel.all = items;
      this._pickFilter();
    } catch (err) {
      if (this._panel !== panel || panel.seq !== seq) return;
      panel.failed = true;
    }
    panel.loading = false;
    this._renderPanel();
  }

  /* The tips that pass the filter; the one shown stays when it still fits. */
  _pickFilter() {
    const panel = this._panel;
    panel.pool = panel.all.filter((item) => passes('anime', item, this._filters.anime));
    if (!panel.pool.includes(panel.current)) panel.current = null;
    panel.queue = shuffle(panel.pool.filter((item) => item !== panel.current));
    panel.current ||= panel.queue.shift() || null;
  }

  _pickNext() {
    const panel = this._panel;
    if (!panel || panel.mode !== 'pick' || panel.pool.length < 2 || panel.busy) return;
    // Every tip once before any comes back; never the same one twice in a row.
    if (!panel.queue.length) panel.queue = shuffle(panel.pool.filter((item) => item !== panel.current));
    panel.current = panel.queue.shift();
    this._renderPanel();
  }

  async _pickSet(status) {
    const panel = this._panel;
    const item = panel?.current;
    if (!item || panel.busy || !this._hass) return;
    const t = strings(this._hass.locale?.language);
    panel.busy = true;
    this._renderPanel();
    try {
      await this._hass.callService(DOMAIN, 'set_list_status', this._serviceData({ anime_id: Number(item.id), status }));
      this._toast(fill(t.status_toast, { title: item.title, status: t.status_anime[status] || status }));
      if (this._panel === panel) this._dialog.close();
      this._list.key = '';
      this._render(true);
    } catch (err) {
      // Home Assistant shows the error itself; the dialog stays open to try again.
      if (this._panel === panel) {
        panel.busy = false;
        this._renderPanel();
      }
    }
  }

  _toast(message, action) {
    this.dispatchEvent(
      new CustomEvent('hass-notification', {
        bubbles: true,
        composed: true,
        // One message at a time: with the same id, a new one takes the place of the one before.
        detail: { id: DOMAIN, message, ...(action ? { action, duration: 8000 } : {}) },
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
    description: 'Your MyAnimeList lists: what you watch and read, with progress, +1 buttons and the list status, search, a random tip, upcoming broadcasts, new seasons, this season and statistics.',
    preview: true,
  });
  console.info(`%c ANIME-TRACKER-CARD %c ${VERSION} `, 'color:#fff;background:#455a64;font-weight:700', 'color:#455a64;background:#fff');
}
