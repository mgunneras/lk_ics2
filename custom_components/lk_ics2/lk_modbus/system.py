"""System-wide status registers for LK ICS.2."""

from __future__ import annotations

from modbus_connection.model import discrete_input, gauge, integer

from .model import LKICS2Component

ACTUATOR_COUNT = 8


class SystemStatus(LKICS2Component):
    """Status of the receiver itself: relays, alarms and actuator mapping.

    Covers the master receiver (section 1 in LK's register list).
    """

    register_space = "input"
    # Nothing is mapped between the system registers and the section block.
    register_ranges = ((0, 0), (100, 111))

    # 0 no override, 1 holiday mode, 2 setback mode
    mode_override = integer(0, signed=False)
    # bit 0 actuator error, 1 zone error, 2 receiver timeout, 3 actuator
    # current too high, 4 duplicate network id, 5 data logging error
    alarms = integer(100, signed=False)
    # two bits per actuator: 1 missing, 2 short circuit, 3 overload
    actuator_alarms = integer(101, signed=False)
    software_version = gauge(102, 0.01, signed=False)
    # zone number that drives each actuator output; 0 means unused
    actuator_1_zone = integer(103, signed=False)
    actuator_2_zone = integer(104, signed=False)
    actuator_3_zone = integer(105, signed=False)
    actuator_4_zone = integer(106, signed=False)
    actuator_5_zone = integer(107, signed=False)
    actuator_6_zone = integer(108, signed=False)
    actuator_7_zone = integer(109, signed=False)
    actuator_8_zone = integer(110, signed=False)
    # bit 0 actuator 1 ... bit 7 actuator 8
    bypass_active = integer(111, signed=False)

    pump = discrete_input(0)
    boiler = discrete_input(1)
    bypass_hold = discrete_input(2)
    bypass_available = discrete_input(3)

    def actuator_zone(self, actuator: int) -> int | None:
        """Zone number that drives the given actuator output (1-8)."""
        return getattr(self, f"actuator_{actuator}_zone")
