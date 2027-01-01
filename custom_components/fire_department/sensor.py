"""Sensor platform for the Fire Department Austria integration."""

from __future__ import annotations

import logging
from statistics import median
from typing import Any

from homeassistant.components.sensor import SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util.location import distance

from . import provider
from .const import KIND_ACTIVE, KIND_DISTRICTS, KIND_HISTORY, KIND_ICONS
from .coordinator import FireDepartmentCoordinator
from .entity import FireDepartmentEntity

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Create one sensor per configured source."""
    coordinator: FireDepartmentCoordinator = entry.runtime_data
    entities = [
        FireDepartmentSensor(coordinator, entry, source) for source in coordinator.sources
    ]
    if entities:
        async_add_entities(entities)


class FireDepartmentSensor(FireDepartmentEntity, SensorEntity):
    """Number of rows of one source (or max alert stage for district status)."""

    _attr_should_poll = False
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(
        self,
        coordinator: FireDepartmentCoordinator,
        entry: ConfigEntry,
        source: dict[str, Any],
    ) -> None:
        """Initialise the sensor."""
        super().__init__(coordinator, entry, source)
        self._attr_unique_id = f"{entry.entry_id}_{source['id']}"
        self._attr_icon = KIND_ICONS.get(source["kind"], "mdi:fire-station")
        if source["id"].startswith("custom_"):
            self._attr_name = source.get("label") or "Custom source"
        else:
            self._attr_translation_key = source["kind"]

    @property
    def native_value(self) -> int:
        """Number of incidents / brigades, or highest WASTL alert stage."""
        if self._source["kind"] == KIND_DISTRICTS:
            return max((int(row.get("alert_stage") or 0) for row in self.rows), default=0)
        return self.row_count

    @property
    def available(self) -> bool:
        """Unavailable when this source could not be read at all."""
        return super().available and self._source_id in (self.coordinator.data or {})

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Expose the parsed rows plus aggregates for dashboards."""
        attributes = self.source_attributes
        if self._source["kind"] == KIND_DISTRICTS:
            summary = provider.summarize_districts(self.rows)
            attributes.update(summary)
            attributes["count"] = len(self.rows)
            attributes["districts"] = self.rows
            return attributes

        attributes.update(self.rows_attributes)
        if self._source["kind"] == KIND_HISTORY:
            durations = [
                row["duration_minutes"]
                for row in self.rows
                if row.get("duration_minutes") is not None
            ]
            if durations:
                attributes["average_duration_minutes"] = round(sum(durations) / len(durations))
                attributes["average_duration"] = provider.humanize_duration(
                    attributes["average_duration_minutes"]
                )
                attributes["median_duration_minutes"] = round(median(durations))
                attributes["max_duration_minutes"] = max(durations)
            total_units = sum(int(row.get("unit_count") or 0) for row in self.rows)
            if total_units:
                attributes["total_unit_deployments"] = total_units
        if self._source["kind"] == KIND_ACTIVE:
            attributes["longest_running"] = _longest_running(self.rows)
            nearest = _nearest_incident(self.hass, self.rows)
            if nearest is not None:
                attributes["nearest_incident"] = nearest
        return attributes


def _longest_running(rows: list[dict[str, Any]]) -> dict[str, Any] | None:
    """Oldest still running incident."""
    running = [row for row in rows if row.get("started") or row.get("age")]
    if not running:
        return None
    candidates = [row for row in rows if row.get("started")]
    if candidates:
        return min(candidates, key=lambda row: row["started"])
    return running[0]


def _nearest_incident(hass: HomeAssistant, rows: list[dict[str, Any]]) -> dict[str, Any] | None:
    """Closest incident with coordinates relative to Home Assistant's home location."""
    config = getattr(hass, "config", None)
    if config is None or config.latitude is None or config.longitude is None:
        return None
    best: tuple[float, dict[str, Any]] | None = None
    for row in rows:
        lat, lon = row.get("latitude"), row.get("longitude")
        if lat is None or lon is None:
            continue
        dist_m = distance(lat, lon, config.latitude, config.longitude)
        if dist_m is None:
            continue
        if best is None or dist_m < best[0]:
            best = (dist_m, row)
    if best is None:
        return None
    dist_m, row = best
    return {
        "id": row.get("id"),
        "keyword": row.get("keyword"),
        "municipality": row.get("municipality"),
        "district": row.get("district"),
        "type": row.get("type"),
        "severity": row.get("severity"),
        "distance_m": round(dist_m),
        "distance_km": round(dist_m / 1000.0, 2),
        "bearing": provider.compass_bearing(
            config.latitude, config.longitude, row["latitude"], row["longitude"]
        ),
        "latitude": row["latitude"],
        "longitude": row["longitude"],
    }
