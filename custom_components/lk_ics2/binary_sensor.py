"""Binary sensors for LK ICS.2 integration."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import override

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import LKICS2ConfigEntry, LKICS2Coordinator
from .entity import LKICS2Entity
from .lk_modbus import MAX_ZONES, SYSTEM_REPORT_NAME, LKICS2Controller


@dataclass(frozen=True, kw_only=True)
class LKICS2BinarySensorDescription(BinarySensorEntityDescription):
    """Describe a binary sensor backed by a device attribute."""

    value_fn: Callable[[LKICS2Controller], bool | None]
    report_name: str  # the name mentioned in the update report
    index: int | None = None  # zone number; None for the receiver itself


ENTITIES: tuple[LKICS2BinarySensorDescription, ...] = (
    *(
        LKICS2BinarySensorDescription(
            key=f"heating_{idx}",
            translation_key="heating",
            report_name=f"zone_{idx}.readings",
            index=idx,
            value_fn=lambda device, idx=idx: device.zones[idx].heating,
        )
        for idx in range(1, MAX_ZONES + 1)
    ),
    *(
        LKICS2BinarySensorDescription(
            key=f"adaptive_control_{idx}",
            translation_key="adaptive_control",
            entity_category=EntityCategory.DIAGNOSTIC,
            report_name=f"zone_{idx}.settings",
            index=idx,
            value_fn=lambda device, idx=idx: device.zones[idx].adaptive_control,
        )
        for idx in range(1, MAX_ZONES + 1)
    ),
    LKICS2BinarySensorDescription(
        key="pump",
        translation_key="pump",
        device_class=BinarySensorDeviceClass.RUNNING,
        report_name=SYSTEM_REPORT_NAME,
        value_fn=lambda device: device.system.pump,
    ),
    LKICS2BinarySensorDescription(
        key="boiler",
        translation_key="boiler",
        device_class=BinarySensorDeviceClass.RUNNING,
        report_name=SYSTEM_REPORT_NAME,
        value_fn=lambda device: device.system.boiler,
    ),
    LKICS2BinarySensorDescription(
        key="bypass_hold",
        translation_key="bypass_hold",
        entity_category=EntityCategory.DIAGNOSTIC,
        report_name=SYSTEM_REPORT_NAME,
        value_fn=lambda device: device.system.bypass_hold,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: LKICS2ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up binary sensors for the LK ICS.2 integration."""
    coordinator = entry.runtime_data
    async_add_entities(
        LKICS2BinarySensor(coordinator, description)
        for description in ENTITIES
        if description.index is None or description.index in coordinator.device.zones
    )


class LKICS2BinarySensor(LKICS2Entity, BinarySensorEntity):
    """Representation of a binary sensor for the LK ICS.2 integration."""

    entity_description: LKICS2BinarySensorDescription

    def __init__(
        self,
        coordinator: LKICS2Coordinator,
        entity_description: LKICS2BinarySensorDescription,
    ) -> None:
        """Initialize the entity."""
        super().__init__(coordinator, entity_description, entity_description.index)
        self.entity_description = entity_description
        self.coordinator = coordinator

    @property
    @override
    def available(self) -> bool:
        """Return True if the binary sensor is available."""
        return (
            super().available
            and self.entity_description.report_name in self.coordinator.data.updated
        )

    @property
    @override
    def is_on(self) -> bool | None:
        """Return the current value of the binary sensor."""
        return self.entity_description.value_fn(self.coordinator.device)
