"""Start / pause buttons."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import WasherConfigEntry
from .client import WasherClient
from .const import DOMAIN
from .entity import WasherEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: WasherConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    client = entry.runtime_data
    async_add_entities([StartButton(client), StartFinishAtButton(client), PauseButton(client)])


class StartButton(WasherEntity, ButtonEntity):
    def __init__(self, client: WasherClient) -> None:
        super().__init__(client, "start")

    async def async_press(self) -> None:
        await self.client.async_start(self.client.delay_minutes)
        self.client.set_delay(0)  # one-shot, so a forgotten delay never hits the next wash


class StartFinishAtButton(WasherEntity, ButtonEntity):
    """Start delayed so that the cycle ends at the "finish at" time."""

    def __init__(self, client: WasherClient) -> None:
        super().__init__(client, "start_finish_at")

    async def async_press(self) -> None:
        if self.client.finish_at is None:
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key="finish_at_not_set"
            )
        await self.client.async_start(finish_at=self.client.finish_at)


class PauseButton(WasherEntity, ButtonEntity):
    def __init__(self, client: WasherClient) -> None:
        super().__init__(client, "pause")

    async def async_press(self) -> None:
        await self.client.async_pause()
