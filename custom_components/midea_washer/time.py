"""Target finish time, applied by the "start, finish at" button."""

from __future__ import annotations

from datetime import time

from homeassistant.components.time import TimeEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity
from homeassistant.util import dt as dt_util

from . import WasherConfigEntry
from .client import WasherClient
from .entity import WasherEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: WasherConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    async_add_entities([FinishAtTime(entry.runtime_data)])


class FinishAtTime(WasherEntity, TimeEntity, RestoreEntity):
    """Local setting only; nothing is sent until start."""

    def __init__(self, client: WasherClient) -> None:
        super().__init__(client, "finish_at")

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        if (last := await self.async_get_last_state()) and (
            value := dt_util.parse_time(last.state)
        ):
            self.client.finish_at = value

    @property
    def available(self) -> bool:
        return True

    @property
    def native_value(self) -> time | None:
        return self.client.finish_at

    async def async_set_value(self, value: time) -> None:
        self.client.finish_at = value
        self.async_write_ha_state()
