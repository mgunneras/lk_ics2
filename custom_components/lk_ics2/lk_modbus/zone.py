"""Zone models and register mapping for LK ICS.2."""

from __future__ import annotations

from typing import TYPE_CHECKING

from modbus_connection.model import coil, discrete_input, gauge, integer

from .const import ZONE_STRIDE
from .model import LKICS2Component

if TYPE_CHECKING:
    from modbus_connection import ModbusUnit


class ZoneReadings(LKICS2Component):
    """Input telemetry registers and discrete status inputs for one zone."""

    register_space = "input"

    software_version = gauge(1000, 0.01, stride=ZONE_STRIDE, signed=False)
    current_temperature = gauge(1001, 0.01, stride=ZONE_STRIDE, signed=True, unit="°C")
    floor_temperature = gauge(1002, 0.01, stride=ZONE_STRIDE, signed=True, unit="°C")
    battery_level = integer(1003, stride=ZONE_STRIDE, signed=False, unit="%")
    link_quality = integer(1004, stride=ZONE_STRIDE, signed=False)
    physical_channel = integer(1005, stride=ZONE_STRIDE, signed=False)
    regulator_setpoint = gauge(1006, 0.01, stride=ZONE_STRIDE, signed=True, unit="°C")
    regulator_floor_setpoint = gauge(
        1007, 0.01, stride=ZONE_STRIDE, signed=True, unit="°C"
    )
    # 0-100 % from receiver firmware 2.00; older firmware reports 0-255.
    regulator_output = integer(1008, stride=ZONE_STRIDE, signed=False, unit="%")
    # bit 0 room sensor, 1 no radio contact for 60 min, 2 floor sensor,
    # 4 hardware error, 5 battery low
    alarms = integer(1009, stride=ZONE_STRIDE, signed=False)

    defined = discrete_input(1000, stride=ZONE_STRIDE)
    wireless = discrete_input(1001, stride=ZONE_STRIDE)
    economy = discrete_input(1002, stride=ZONE_STRIDE)
    heating = discrete_input(1003, stride=ZONE_STRIDE)
    bypass_allowed = discrete_input(1004, stride=ZONE_STRIDE)


class ZoneSettings(LKICS2Component):
    """Holding configuration registers and coils for one zone."""

    register_space = "holding"

    # 0 off, 1-99 active for that many hours, 100 always on
    fireplace_compensation = integer(1000, stride=ZONE_STRIDE, signed=False)
    # 0 week calendar, 1 forced manual, 2 forced constant
    operation_mode = integer(1001, stride=ZONE_STRIDE, signed=False)
    target_temperature = gauge(
        1002, 0.01, stride=ZONE_STRIDE, signed=True, unit="°C", writable=True
    )
    bypass_temperature = integer(
        1011, stride=ZONE_STRIDE, signed=True, unit="°C", writable=True
    )
    week_program = coil(1000, stride=ZONE_STRIDE)
    adaptive_control = coil(1001, stride=ZONE_STRIDE)
    backlight = coil(1002, stride=ZONE_STRIDE, writable=True)
    keylock = coil(1003, stride=ZONE_STRIDE, writable=True)


class Zone:
    """A single room/channel zone on an LK ICS.2 controller."""

    def __init__(self, unit: ModbusUnit, index: int, name: str | None = None) -> None:
        """Initialize a zone with its 1-based index."""
        self.index = index
        self.name = name or f"Zone {index}"
        self.readings = ZoneReadings(unit, index=index)
        self.settings = ZoneSettings(unit, index=index)

    @property
    def current_temperature(self) -> float | None:
        """Current measured room temperature in °C."""
        return self.readings.current_temperature

    @property
    def target_temperature(self) -> float | None:
        """Target setpoint temperature in °C."""
        return self.settings.target_temperature

    @property
    def battery_level(self) -> int | None:
        """Thermostat battery level in %."""
        return self.readings.battery_level

    @property
    def heating(self) -> bool | None:
        """Whether the zone heating actuator is actively open/heating."""
        return self.readings.heating

    @property
    def floor_temperature(self) -> float | None:
        """Floor sensor temperature in °C; 0 when no floor sensor is fitted."""
        return self.readings.floor_temperature

    @property
    def link_quality(self) -> int | None:
        """Radio link quality of the room unit, 0-100."""
        return self.readings.link_quality

    @property
    def regulator_setpoint(self) -> float | None:
        """Setpoint the regulator is working towards right now in °C."""
        return self.readings.regulator_setpoint

    @property
    def regulator_output(self) -> int | None:
        """Output of the zone's PI regulator in %."""
        return self.readings.regulator_output

    @property
    def alarms(self) -> int | None:
        """Zone alarm bits."""
        return self.readings.alarms

    @property
    def fireplace_compensation(self) -> int | None:
        """Fireplace compensation: 0 off, 1-99 hours left, 100 always on."""
        return self.settings.fireplace_compensation

    @property
    def operation_mode(self) -> int | None:
        """Operation mode: 0 week calendar, 1 forced manual, 2 forced constant."""
        return self.settings.operation_mode

    @property
    def adaptive_control(self) -> bool | None:
        """Whether adaptive control is enabled for the zone."""
        return self.settings.adaptive_control

    @property
    def backlight(self) -> bool | None:
        """Whether the thermostat display backlight is turned on."""
        return self.settings.backlight

    @property
    def keylock(self) -> bool | None:
        """Whether the thermostat keylock is enabled."""
        return self.settings.keylock

    @property
    def bypass_temperature(self) -> int | None:
        """Bypass setting / temperature for the zone."""
        return self.settings.bypass_temperature

    async def async_set_target_temperature(self, temperature: float) -> None:
        """Set the target setpoint temperature."""
        await self.settings.write("target_temperature", temperature)

    async def async_set_backlight(self, enabled: bool) -> None:
        """Set the display backlight state."""
        await self.settings.write("backlight", enabled)

    async def async_set_keylock(self, enabled: bool) -> None:
        """Set the thermostat keylock state."""
        await self.settings.write("keylock", enabled)

    async def async_set_bypass_temperature(self, temperature: int) -> None:
        """Set the bypass temperature / setting."""
        await self.settings.write("bypass_temperature", temperature)
