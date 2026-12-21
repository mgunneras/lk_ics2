"""LK ICS.2 Entity class."""

from typing import TYPE_CHECKING

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import EntityDescription
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import LKICS2Coordinator


class LKICS2Entity(CoordinatorEntity[LKICS2Coordinator]):
    """LK ICS.2 Entity class.

    An entity belongs to a zone device, or to the receiver itself when
    ``idx`` is None.
    """

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: LKICS2Coordinator,
        entity_description: EntityDescription,
        idx: int | None,
    ) -> None:
        """Initialize."""
        super().__init__(coordinator)
        self.entity_description = entity_description
        if TYPE_CHECKING:
            assert coordinator.config_entry
        entry_id = coordinator.config_entry.entry_id
        self._attr_unique_id = f"{entry_id}_{entity_description.key}"
        if idx is None:
            self._attr_device_info = DeviceInfo(
                identifiers={(DOMAIN, entry_id)},
                manufacturer="LK Systems",
                model="ICS.2",
                translation_key="receiver",
            )
            return
        self._attr_device_info = DeviceInfo(
            identifiers={
                (
                    DOMAIN,
                    f"{entry_id}_{idx}",
                ),
            },
            manufacturer="LK Systems",
            model="ICS.2",
            translation_key="zone",
            translation_placeholders={"index": str(idx)},
        )
