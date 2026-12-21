[![LK ICS.2](https://img.shields.io/github/v/release/astrandb/lk_ics2)](https://github.com/astrandb/lk_ics2/releases/latest) [![hacs_badge](https://img.shields.io/badge/HACS-Default-blue.svg)](https://github.com/hacs/integration) ![Validate with hassfest](https://github.com/astrandb/lk_ics2/workflows/Validate%20with%20hassfest/badge.svg) ![Maintenance](https://img.shields.io/maintenance/yes/2026.svg) [![LK ICS.2_downloads](https://img.shields.io/github/downloads/astrandb/lk_ics2/total)](https://github.com/astrandb/lk_ics2) [![LK ICS.2_downloads](https://img.shields.io/github/downloads/astrandb/lk_ics2/latest/total)](https://github.com/astrandb/lk_ics2)

# LK Underfloor heating ICS.2 - Integration for Home Assistant

This integration exposes LK ICS.2 underfloor heating controller as a number of climate entities in HA. It uses the modern Modbus integration methods and should work with most USB-to-RS422/485 adapters.

## About this fork

This is a fork of [astrandb/lk_ics2](https://github.com/astrandb/lk_ics2) that reads more of the registers in LK's Modbus register list (2019-01-10).

Added per zone:

- Regulator output in percent, and the setpoint the regulator is working towards
- Heating as a binary sensor, so the on and off times show in history
- Link quality, alarms, fireplace compensation and adaptive control
- Floor temperature and operation mode (disabled by default)

Added for the receiver:

- Pump and boiler relay state
- Which zone drives each of the eight actuator outputs
- Receiver alarms, actuator alarms, mode override and bypass state

To install it, add `https://github.com/mgunneras/lk_ics2` as a custom repository in the Marketplace (or HACS) with type Integration.

## Installation

### Preferred download method

- Go to Marketplace in Home Assistant, search for "LK Underfloor heating ICS.2", and install the integration and follow the instructions.

### Manual download method

- Copy all files from custom_components/lk_ics2 in this repo to your config custom_components/lk_ics2
- Restart Home Assistant

### Setup

Goto Integrations->Add and select "LK Underfloor heating ICS.2"

Follow instructions to setup the integration.

## Disclaimer

The package and its author are not affiliated with LK Systems. Use at your own risk.

## License

The package is released under the MIT license.
