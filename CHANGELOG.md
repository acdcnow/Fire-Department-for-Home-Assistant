# Changelog

All notable changes to this project are documented in this file.
Tags in this repository have no `v` prefix.

## 3.1.0 - 2027-01-01

### Added

* **Upper Austria WebExt2 JSON API (`ooe_json`)**: Upper Austria now reads the official
  LFV OÖ JSON feeds (`cf-einsaetze.ooelfv.at/webext2/rss/json_laufend.txt`,
  `json_taeglich.txt`, plus optional `6h` and `48h` sources). Every mission now carries
  exact **WGS84 coordinates**, official **mission number (`num1`)**, dispatch **alarm
  level (`alarmstufe`)**, structured `mission_type` / `sub_type`, `address`, official
  brigade IDs (`fwnr`), and second-accurate timestamps.
* **Lower Austria WASTL District Status (`noe_districts` / `wastl_districts`)**: New
  `district_status` sensor powered by WASTL's public `GetWastlMain.asp` XML feed,
  reporting live alert stages (`nStufe` 0–3), per-district active missions and deployed
  brigades, and BAZ control-center online status across all 24 Lower Austrian zones.
* **Lower Austria automatic district resolution & cross-linking**: Decodes NÖ district
  names/codes from `brigade_code` prefixes and `station` labels, and cross-links active
  missions with deployed brigades in the coordinator (`units`, `unit_count`, `district`).
* **Styria full district names**: Resolves Styrian `dgroup` codes (`LB`, `JU`, `WZ`,
  `LI`, `GU`, ...) to full district names.
* **Direct upstream coordinates on map markers**: `geo_location` markers use upstream
  WGS84 coordinates directly when present (`coordinates_source: upstream`) without
  calling Nominatim, and expose `mission_number`, `alarm_level`, `address`, `sub_type`
  and `units`.
* **High-severity binary sensor**: `binary_sensor.<name>_high_severity_operations`
  turns `on` whenever a running mission has `severity == "high"` or alarm level ≥ 2.
* **Richer operational aggregates**: Sensors now expose `by_severity`, `by_hour`,
  `max_severity`, `high_severity_count`, `multi_unit_count`, `nearest_incident`
  (distance in km + compass bearing), `median_duration_minutes`, `max_duration_minutes`
  and `total_unit_deployments`.
* **Command Center Dashboard** (`dashboard files/command_center/`): Commercial-grade
  Home Assistant Sections dashboard with **Standard / Mid / Expert** view modes
  selectable via a top-of-page badge bar.
* **Interactive detail pop-ups (Bubble Card)**: Every KPI tile and live status badge opens
  a frosted-glass detail pop-up (`#fd-active`, `#fd-brigades`, `#fd-history`,
  `#fd-nearest`, `#fd-districts`) with the full searchable tables, the proximity map and
  the embedded WASTL overview map. They use the Bubble Card **v3.2+ standalone format**
  (`cards` nested in the pop-up, no `vertical-stack` wrapper) with explicit
  `grid_options.rows` on the map and iframe cards so they keep their height in the pop-up
  grid.

## 3.0.2 - 2026-10-14

### Fixed

* **A running mission keeps its marker.** The id of a mission row no longer contains the
  relative age the alerting pages print next to the date (`14.10.2026 < 1 std.`). That
  text grows while a mission is running, so the very same mission looked like a new one
  as soon as it crossed an hour: its `geo_location` marker was dropped and created again
  (each new one ended up as `geo_location.fire_department_info_..._2`, `_3`, ...) and the
  `fire_department_new_incident` / `fire_department_incident_closed` events fired again
  for a mission that had not changed at all.
* **Markers no longer leave dead entities behind.** A marker that disappears now has its
  state removed and its entity registry entry dropped instead of staying in the registry
  as an `unavailable` entity with `restored: true`. Before, every mission ever seen kept
  an entry forever, so Home Assistant wrote an `unavailable` state for all of them again
  on every start - with a busy district that adds up to thousands of entities and enough
  websocket traffic to get slow clients disconnected
  (`Client unable to keep up with pending messages. Reached 4096 pending messages`).

## 3.0.1 - 2026-10-09

### Changed

* **New brand image.** The icon and logo shown for the integration in Home Assistant
  and HACS now use the Austrian fire service artwork. `brand/icon.png` (256x256),
  `brand/icon@2x.png` (512x512), `brand/logo.png` (512x160) and `brand/logo@2x.png`
  (1024x320) were replaced.

## 3.0.0 - 2026-09-24

Everything from `3.0.0-beta.1`, nothing breaking on top of it, plus a ready made
dashboard and map markers.

### Added

* **Map markers**: every running mission is exposed as a `geo_location` entity, so the
  built-in map card shows the current situation without any additional integration
  (`geo_location_sources: [{source: fire_department}]`). The marker sits in the centre
  of the municipality, is named `<keyword> · <town>`, reports the distance from home in
  metres as its state and carries the whole mission as attributes. Markers appear and
  disappear with the missions.
* **Pro dashboard** (`dashboard files/pro/fire_department_pro.yaml`): five views with
  KPI tiles, live map, group bars, searchable and sortable tables and two iframe
  fallbacks. It finds the sensors through their attributes, so it works with any
  language, entry name and number of federal states. Needs the HACS cards
  `flex-table-card`, `auto-entities` and `mushroom`.
* Attributes `source_kind` and `source_region` on every sensor, so dashboards can pick
  the sensors of a kind without knowing their entity ids.

### Notes

* **Map markers are on by default.** The municipality of a mission is looked up at
  `nominatim.openstreetmap.org`, throttled to one request per second and cached
  permanently in `.storage/fire_department_geocoding` - after the first few days it is
  effectively offline. It can be switched off in *Configure → General settings → Map
  markers*, then no lookup happens at all.
* Map tiles are served by the `map_tiles` system integration of Home Assistant 2026.9,
  which proxies the OpenStreetMap tiles through your own instance - no API key.
* The test suite now covers 26 test functions, including the name variants used for the
  municipality lookup, marker creation, marker removal when a mission ends and the
  "switched off" path.

## 3.0.0-beta.1 - 2026-09-19

Home Assistant 2026.9 base, three federal states, new data model.
**Breaking:** requires Home Assistant 2026.9+, `data_list` is replaced by `incidents`.

### Added

* **Upper Austria** support: running missions, deployed brigades (derived from the
  mission list) and the last 24 hours from `einsaetze.ooelfv.at`, including district
  code/name, the colour chip of the source and the per-brigade times.
* **Styria** support: running and finished missions from the public list of the
  LFV Steiermark (delimited data, 24 h window, `assigned_units` drives the state).
* **Colour option**: `color` on every row and a `color_legend` attribute, selectable
  per entry (`severity`, `category`, `source`, `source_color`, `none`).
* **Category filter** option (`fire`, `technical`, `hazardous`, `exercise`, `special`,
  `other`).
* **`Operations running` binary sensor** (`device_class: safety`) per active source.
* **Automation events** `fire_department_new_incident` and
  `fire_department_incident_closed`.
* **Diagnostics** support and **brand icons** (`custom_components/fire_department/brand`).
* **Custom sources** can be added in the options (four parsers to choose from).
* New attributes: `latest_incident`, `longest_running`, `average_duration`,
  `by_category`, `by_district`, `by_keyword`, `brigades`, `truncated`, `source_*`,
  `fetched_at`, `last_error`.
* `tests/` with a Home Assistant stub, fixtures and 272 assertions in 22 test functions -
  runnable with a plain Python interpreter, plus live validation of the real pages.
* Wiki restructured: landing page, architecture and software design documents, workflow
  diagrams and the archived 2.2.0 documentation.

### Changed

* Requires **Home Assistant 2026.9 or newer**; `ConfigFlowResult`, `entry.runtime_data`,
  `DeviceInfo` from `homeassistant.helpers.device_registry`, `asyncio.timeout`.
* **No Python requirements** any more (a small stdlib HTML parser replaces
  BeautifulSoup), so nothing is installed during setup.
* All three sensors of a state are one device, with working documentation and issue
  tracker links.
* Config flow stores everything in options, sets a unique id per federal state and
  only offers regions that really have a source.
* Options flow rewritten: `general`, `sources`, `add_page`, `remove_page`, every change
  saves and **reloads** the integration; translations for every step and abort reason.
* Interval default 30 minutes, minimum 5 (was 60/15), number of missions kept in the
  attributes is configurable (default 25, `0` = counts only).

### Fixed

* `manifest.json` documentation/issue tracker pointed to the non existing
  `acdcnow/fire-department`.
* WASTL columns are labelled correctly (`station` = control centre, `municipality`,
  `type`) instead of calling the control centre a district.
* The WASTL brigade number is kept (`brigade_code`, e.g. `140302`).
* ÖO end times without a date (`19.09. 15:10 – 15:34`) are parsed, so durations work.
* Relative WASTL timestamps (`< 1 std.`) are no longer mistaken for real times.
* `aiohttp.ClientSession` is no longer created per entry (and never closed);
  the Home Assistant shared session is used.
* `async_timeout` removed - it is not a Home Assistant dependency any more.
* Data is stored in `entry.runtime_data` instead of `hass.data`.
* `add_page` / `remove_page` and the `no_pages` abort are translated.
* Config entries can no longer be created twice for the same federal state.
* Existing 1.x/2.x entries are migrated automatically.

### Migration

* Update the integration, restart Home Assistant - the config entry is migrated on the
  first start and reloads itself.
* Replace `data_list` with `incidents` in your own dashboards (the shipped dashboard
  files are updated). `row[0]` becomes `mission.date`, `row[4]` becomes `mission.type`.

## 2.2.0

* Lower Austria (WASTL) with active operations, deployed brigades and history.
* First release with translations and dashboards.
