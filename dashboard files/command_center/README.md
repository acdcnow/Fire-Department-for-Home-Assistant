# Feuerwehr Österreich · EOC Command Center Dashboard

A commercial-grade, single-page operations console for **Fire Department Austria 3.x** built on Home Assistant's modern **Sections** layout, featuring **Standard / Mid / Expert** view modes selectable directly via a **badge button bar at the top of the page**.

---

## View Modes (Top-of-Page Badge Switcher)

The top `badges:` bar combines a 3-mode selector (`Standard` · `Mid` · `Expert`) with five live telemetry badges (operational status, deployed brigades, nearest incident distance, WASTL max alert stage, and sync health).

| Mode | Audience | What is shown |
| :--- | :--- | :--- |
| **Standard** | Wall tablet, mobile, at-a-glance status | Executive status banner, 4 KPI tiles (Active, Brigades, 24 h Completed with Ø/Max duration, Nearest Incident km + compass bearing), Live Geo-Location Map, compact Top-8 live missions list, and segmented category bar. |
| **Mid** | Operational awareness & multi-state overview | Everything from Standard (replacing the compact table with the full table), plus **Severity & Category Matrix**, **Top Alarm Keywords**, **Federal State & District Hotspots**, **WASTL 24-District Live Alert Matrix (NÖ)**, full searchable/sortable **Running Missions** (with street address, sub-type, and mission `#num1`) & **Deployed Brigades** tables, and **24 h History Graph**. |
| **Expert** | EOC / Dispatch & Diagnostics console | Everything from Mid, plus **Proximity & Coordinates Radar** (sorted by distance with `GPS` upstream badge + OpenStreetMap & Google Maps deep links), **Priority & Multi-Unit Watchlist** (with unit dispatch lists), **24 h Hourly Operational Tempo** chart (from pre-aggregated `by_hour`), full **24 h Mission History Ledger**, **Top Brigades & Control Centers (BAZ)** ranking, **System Telemetry & Truncation Diagnostics**, and embedded official **WASTL (NÖ) & LFV OÖ** live maps. |

---

## Quick Setup (2 Steps)

### 1. Create the View-Mode Helper

In Home Assistant:
**Settings → Devices & Services → Helpers → + Create Helper → Dropdown**
- **Name:** `Fire Department View Mode` (Entity ID: `input_select.fire_department_view_mode`)
- **Options:** `Standard`, `Mid`, `Expert`

Or add to `configuration.yaml`:

```yaml
input_select:
  fire_department_view_mode:
    name: Fire Department View Mode
    icon: mdi:fire-station
    options:
      - Standard
      - Mid
      - Expert
    initial: Standard
```

> **Graceful fallback:** Even before the helper is created, the dashboard renders the **Standard** view cleanly and shows an auto-hiding setup hint at the top.

### 2. Import the Dashboard

1. **Settings → Dashboards → + Add dashboard → New dashboard from scratch** (e.g., title `Feuerwehr Leitstelle`, icon `mdi:fire-station`).
2. Open the dashboard → **Edit dashboard (pencil)** → **⋮ → Raw configuration editor**.
3. Paste the full contents of [`fire_department_command_center.yaml`](fire_department_command_center.yaml) and click **Save**.

---

## Required HACS Frontend Cards

Same 4 cards already used by the `pro` dashboard (no extra dependencies):

| Card | Purpose |
| :--- | :--- |
| `mushroom` (v4+) | Top-of-page mode & telemetry badges (`mushroom-template-badge`) + KPI tiles (`mushroom-template-card`) |
| `flex-table-card` | Searchable, sortable mission, brigade, and history tables |
| `auto-entities` | Dynamic sensor discovery via `source_kind` (zero hardcoded entity IDs) |
| `card-mod` *(optional)* | Commercial EOC borders, top severity accent stripes, and subtle gradients |

---

## Automation Tip: Auto-Switch to Expert on High-Severity Alarms

Because the view mode is backed by `input_select.fire_department_view_mode`, you can automatically switch a wall-mounted dashboard to **Expert** when a high-severity alarm (`B2+`, `T2+`, `S2+`) arrives:

```yaml
automation:
  - alias: Fire Department - Auto Expert View on High Severity
    triggers:
      - trigger: event
        event_type: fire_department_new_incident
    conditions:
      - condition: template
        value_template: "{{ trigger.event.data.incident.severity == 'high' }}"
    actions:
      - action: input_select.select_option
        target:
          entity_id: input_select.fire_department_view_mode
        data:
          option: Expert
```
