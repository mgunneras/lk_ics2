"""Sensors for LK ICS.2 integration."""

from collections.abc import Callable
from dataclasses import dataclass
import logging
from typing import override

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import EntityCategory, UnitOfRatio, UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import LKICS2ConfigEntry, LKICS2Coordinator
from .entity import LKICS2Entity
from .lk_modbus import ACTUATOR_COUNT, MAX_ZONES, SYSTEM_REPORT_NAME, LKICS2Controller

_LOGGER = logging.getLogger(__name__)


@dataclass(frozen=True, kw_only=True)
class LKICS2SensorEntityDescription(SensorEntityDescription):
    """Describe a sensor backed by a device attribute."""

    value_fn: Callable[[LKICS2Controller], float | None]
    report_name: str  # the name mentioned in the update report
    index: int | None = None  # zone number; None for the receiver itself


ENTITIES: tuple[LKICS2SensorEntityDescription, ...] = (
    *(
        LKICS2SensorEntityDescription(
            key=f"temperature_{idx}",
            device_class=SensorDeviceClass.TEMPERATURE,
            native_unit_of_measurement=UnitOfTemperature.CELSIUS,
            report_name=f"zone_{idx}.readings",
            index=idx,
            value_fn=lambda device, idx=idx: device.zones[idx].current_temperature,
        )
        for idx in range(1, MAX_ZONES + 1)
    ),
    *(
        LKICS2SensorEntityDescription(
            key=f"battery_{idx}",
            device_class=SensorDeviceClass.BATTERY,
            native_unit_of_measurement=UnitOfRatio.PERCENTAGE,
            entity_category=EntityCategory.DIAGNOSTIC,
            entity_registry_enabled_default=False,
            report_name=f"zone_{idx}.readings",
            index=idx,
            value_fn=lambda device, idx=idx: device.zones[idx].battery_level,
        )
        for idx in range(1, MAX_ZONES + 1)
    ),
    *(
        LKICS2SensorEntityDescription(
            key=f"regulator_output_{idx}",
            translation_key="regulator_output",
            native_unit_of_measurement=UnitOfRatio.PERCENTAGE,
            state_class=SensorStateClass.MEASUREMENT,
            report_name=f"zone_{idx}.readings",
            index=idx,
            value_fn=lambda device, idx=idx: device.zones[idx].regulator_output,
        )
        for idx in range(1, MAX_ZONES + 1)
    ),
    *(
        LKICS2SensorEntityDescription(
            key=f"regulator_setpoint_{idx}",
            translation_key="regulator_setpoint",
            device_class=SensorDeviceClass.TEMPERATURE,
            native_unit_of_measurement=UnitOfTemperature.CELSIUS,
            state_class=SensorStateClass.MEASUREMENT,
            report_name=f"zone_{idx}.readings",
            index=idx,
            value_fn=lambda device, idx=idx: device.zones[idx].regulator_setpoint,
        )
        for idx in range(1, MAX_ZONES + 1)
    ),
    *(
        LKICS2SensorEntityDescription(
            key=f"floor_temperature_{idx}",
            translation_key="floor_temperature",
            device_class=SensorDeviceClass.TEMPERATURE,
            native_unit_of_measurement=UnitOfTemperature.CELSIUS,
            state_class=SensorStateClass.MEASUREMENT,
            entity_registry_enabled_default=False,
            report_name=f"zone_{idx}.readings",
            index=idx,
            value_fn=lambda device, idx=idx: device.zones[idx].floor_temperature,
        )
        for idx in range(1, MAX_ZONES + 1)
    ),
    *(
        LKICS2SensorEntityDescription(
            key=f"link_quality_{idx}",
            translation_key="link_quality",
            state_class=SensorStateClass.MEASUREMENT,
            entity_category=EntityCategory.DIAGNOSTIC,
            report_name=f"zone_{idx}.readings",
            index=idx,
            value_fn=lambda device, idx=idx: device.zones[idx].link_quality,
        )
        for idx in range(1, MAX_ZONES + 1)
    ),
    *(
        LKICS2SensorEntityDescription(
            key=f"zone_alarms_{idx}",
            translation_key="zone_alarms",
            entity_category=EntityCategory.DIAGNOSTIC,
            report_name=f"zone_{idx}.readings",
            index=idx,
            value_fn=lambda device, idx=idx: device.zones[idx].alarms,
        )
        for idx in range(1, MAX_ZONES + 1)
    ),
    *(
        LKICS2SensorEntityDescription(
            key=f"fireplace_compensation_{idx}",
            translation_key="fireplace_compensation",
            entity_category=EntityCategory.DIAGNOSTIC,
            report_name=f"zone_{idx}.settings",
            index=idx,
            value_fn=lambda device, idx=idx: device.zones[idx].fireplace_compensation,
        )
        for idx in range(1, MAX_ZONES + 1)
    ),
    *(
        LKICS2SensorEntityDescription(
            key=f"operation_mode_{idx}",
            translation_key="operation_mode",
            entity_category=EntityCategory.DIAGNOSTIC,
            entity_registry_enabled_default=False,
            report_name=f"zone_{idx}.settings",
            index=idx,
            value_fn=lambda device, idx=idx: device.zones[idx].operation_mode,
        )
        for idx in range(1, MAX_ZONES + 1)
    ),
    *(
        LKICS2SensorEntityDescription(
            key=f"actuator_{actuator}_zone",
            translation_key="actuator_zone",
            translation_placeholders={"index": str(actuator)},
            entity_category=EntityCategory.DIAGNOSTIC,
            report_name=SYSTEM_REPORT_NAME,
            value_fn=lambda device, actuator=actuator: device.system.actuator_zone(
                actuator
            ),
        )
        for actuator in range(1, ACTUATOR_COUNT + 1)
    ),
    LKICS2SensorEntityDescription(
        key="receiver_alarms",
        translation_key="receiver_alarms",
        entity_category=EntityCategory.DIAGNOSTIC,
        report_name=SYSTEM_REPORT_NAME,
        value_fn=lambda device: device.system.alarms,
    ),
    LKICS2SensorEntityDescription(
        key="actuator_alarms",
        translation_key="actuator_alarms",
        entity_category=EntityCategory.DIAGNOSTIC,
        report_name=SYSTEM_REPORT_NAME,
        value_fn=lambda device: device.system.actuator_alarms,
    ),
    LKICS2SensorEntityDescription(
        key="mode_override",
        translation_key="mode_override",
        entity_category=EntityCategory.DIAGNOSTIC,
        report_name=SYSTEM_REPORT_NAME,
        value_fn=lambda device: device.system.mode_override,
    ),
    LKICS2SensorEntityDescription(
        key="bypass_active",
        translation_key="bypass_active",
        entity_category=EntityCategory.DIAGNOSTIC,
        report_name=SYSTEM_REPORT_NAME,
        value_fn=lambda device: device.system.bypass_active,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: LKICS2ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up sensors for the LK ICS.2 integration."""
    coordinator = entry.runtime_data
    async_add_entities(
        LKICS2Sensor(coordinator, description)
        for description in ENTITIES
        if description.index is None or description.index in coordinator.device.zones
    )


class LKICS2Sensor(LKICS2Entity, SensorEntity):
    """Representation of a sensor for the LK ICS.2 integration."""

    entity_description: LKICS2SensorEntityDescription

    def __init__(
        self,
        coordinator: LKICS2Coordinator,
        entity_description: LKICS2SensorEntityDescription,
    ) -> None:
        """Initialize the entity."""
        super().__init__(coordinator, entity_description, entity_description.index)
        self.entity_description = entity_description
        self.coordinator = coordinator

    @property
    @override
    def available(self) -> bool:
        """Return True if the sensor is available."""
        return (
            super().available
            and self.entity_description.report_name in self.coordinator.data.updated
        )

    @property
    @override
    def native_value(self) -> float | None:
        """Return the current value of the sensor."""
        return self.entity_description.value_fn(self.coordinator.device)
