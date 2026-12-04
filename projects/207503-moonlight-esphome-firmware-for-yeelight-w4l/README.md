[← Все проекты](../../index.md)

# Moonlight: ESPHome Firmware for Yeelight W4L

![Moonlight: ESPHome Firmware for Yeelight W4L](./assets/17a3dc8c_5052111796141587571.jpg)

- **Original URL**: https://hackaday.io/project/207503-moonlight-esphome-firmware-for-yeelight-w4l
- **Summary**: Cloud-free ESPHome firmware for the Yeelight Smart LED Bulb W4L Multicolor (YLQPD-0011, ESP-WROOM-32D, 4 MB flash). Teardown & quirks: Dumping stock flash/eFuses revealed a single-core ESP32 (DISABLE_APP_CPU) with an invalid factory MAC CRC8 in eFuse, requiring unicore mode and MAC CRC bypass in ESP-IDF 5.x. Bottom-side UART pads give wire access without desoldering. Warning: non-isolated mains PSU, flash at 3.3 V only. Features: A custom w4l_light component replicates Yeelight's extracted 14-point CCT curve (2700-6500 K), 3x3 CIE XYZ matrix, PWM floors, and a raw 468 nm blue bypass. Works standalone (web UI) or with Home Assistant: circadian adaptive light (solar + passive BLE Mi Flora lux), wind-down, 3 schedules, sunrise alarm, quick mains power-cycle gestures, encrypted UDP leader/follower sync, and an RTC event log. Drives 5 PWM channels (12-bit, 5 kHz) on GPIO19/21/23/26/27, leaves ~140 KB free heap, and builds factory/OTA images via GitHub Actions.
- **Tags**: `hardware`, `ongoing project`, `ESP32`, `ESPHOME`, `Yeelight`, `smart bulb`, `home assistant`, `reverse engineering`, `firmware`, `circadian lighting`, `led`, `ble`, `wifi`

**Разделы**: [Инструкции по сборке](instructions.md) | [Компоненты (BOM)](bom.md) | [Файлы и медиа](files.md)

## Details

[Close](javascript:void(0); "Close")

# Project Details

For [Moonlight: ESPHome Firmware for Yeelight W4L](https://hackaday.io/project/207503)

Cloud-free ESPHome firmware for Yeelight W4L (ESP32): factory color matrix, circadian adaptive light, BLE lux, and encrypted UDP sync.

[![siarhei-besarab](https://cdn.hackaday.io/images/resize/24x24/9917201794737289560.jpg)Siarhei Besarab](https://hackaday.io/steanlab)
•3 days ago

## Overview

Moonlight W4L is a completely local, cloud-free ESPHome firmware for the Yeelight Smart LED Bulb W4L Multicolor (YLQPD-0011, MIoT model yeelink.light.colore, PID 8542). Instead of relying on Xiaomi cloud servers or guessing generic PWM mixing, it extracts Yeelight's the factory calibration from a stock flash dump and adds standalone circadian automation, Home Assistant support, a built-in web UI, and encrypted multi-bulb synchronization.

## Inside the Bulb: Hardware and eFuse Quirks

Inside the diffuser sits a two-PCB design: a circular aluminum LED board (A60EUA2-W-8W V2.0) carrying an IC marked BP5772 and 30 LEDs (an outer ring of 18 warm and cool white emitters surrounding 12 inner RGB LEDs), connected via an 8-pin header (CN1/CN2) to a vertical driver board with an ESP-WROOM-32D module and an IC marked BP5711. Conveniently, the bottom of the driver board exposes test pads for TX, RX, GND, 3V3, IO0, and EN, so flashing requires no desoldering.

Dumping the stock 4 MB flash and eFuses turned up two quirks that prevent standard ESP32 builds from booting. First, the APP CPU is disabled in eFuse (DISABLE\_APP\_CPU = True), so the chip is strictly single-core and requires CONFIG\_FREERTOS\_UNICORE: "y". Second, both tested bulbs shipped with an invalid CRC8 checksum on their factory Wi-Fi MAC in eFuse BLOCK0 (for example, 0x4d stored vs 0x64 calculated on one unit, 0x95 vs 0xaa on the other). Modern ESP-IDF 5.x aborts inside phy\_init on a MAC CRC error and boot-loops unless CONFIG\_ESP\_MAC\_IGNORE\_MAC\_CRC\_ERROR: "y" is enabled. Note also that the bulb briefly flashes white for about one second whenever mains power is applied. This comes from the driver pins before the ESP32 boots and cannot be eliminated in software.

> Safety warning: the lower half of the driver board carries the mains wires (N/L) and bridge rectifier (BD1). Treat the whole driver board as live mains. I did not verify any isolation.. Never plug the bulb into AC mains while serial wires are attached. Power it strictly from 3.3 V on the bench.

## Factory Color Calibration Instead of Guesswork

Generic smart-bulb firmwares typically ruin white balance and wash out saturated colors by mixing channels linearly. Using the app\_data.\* configuration recovered from the stock minvs partition, the custom w4l\_light ESPHome component replicates Yeelight's optical pipeline across five direct 12-bit, 5000 Hz LEDC PWM channels:

• GPIO19: Warm white  
• GPIO21: Cold white  
• GPIO23: Red  
• GPIO26: Green  
• GPIO27: Blue

For tunable white (2700 K to 6500 K), warm and cold ratios are linearly interpolated from the factory 14-point CCT lookup table with a 2.2 gamma curve. RGB colors pass through sRGB EOTF linearization and the extracted 3x3 CIE XYZ matrix with out-of-gamut clamping and selectable vivid or luminance-matched scaling. Stock minimum PWM floors (1% RGB, 0.05% white) and brightness slider remapping (7% white, 5% RGB) keep low-brightness dimming smooth without flicker. One special case is the "Insect lure" scene: normal sRGB calibration mixes about 8% red when driving pure blue (0, 0, 1), so w4l\_light provides a raw-blue bypass that drives the ~468 nm blue channel alone at full power.

## Standalone Control, Adaptive Lighting, and Multi-Bulb Sync

The firmware runs completely offline without Home Assistant (API and Wi-Fi reboot timeouts are disabled) and serves a password-protected ESPHome Web Server v3 interface grouped into Status, Light, Modes, Flow, Timers, Alarm, Schedule, and Lamp. If no configured Wi-Fi network is found after about 90 seconds, the lamp brings up a fallback AP with a captive portal where Wi-Fi can be configured or an OTA binary uploaded from a browser.

Circadian Adaptive mode tracks solar elevation across 19 built-in city presets (timezone, DST rules, and coordinates selectable at runtime) to sweep color temperature from 2700 K to 6000 K and dim automatically. Pairing the leader bulb with a Xiaomi Mi Flora (HHCCJCY01) over passive BLE adds closed-loop ambient lux dimming, falling back to sun elevation if the sensor goes silent. Optional Daytime Boost keeps midday light at 6000 K or higher, while Wind-down caps both Kelvin and brightness before bedtime.

Two bulbs can run as an autonomous leader/follower pair over UDP broadcast encrypted with the OTA password. The leader broadcasts state changes, transition times, Flow recipes, heartbeats, and "Identify partner" commands, while the follower mirrors every transition in real time or drops out via a local "Follow partner" switch. Beyond adaptive lighting, the firmware includes three multi-day schedules, a progressive red-to-6000K Sunrise alarm, Go to sleep and Light timer routines, a 4-step Flow editor, two flash-saved custom scenes, a "Plain lamp" mode (3000 K dumb-bulb fallback that survives power cuts), and bidirectional manual sliders.

## Power-On Gestures, Diagnostics, and Memory

A 3-second preference flush interval lets the firmware count quick wall-switch toggles as the stock bulb does for its five-cycle reset:

1. Normal start: applies Last state, Default state (4000 K, 100%), or Off.  
2. Two quick cycles: turbo cleaning light (4500 K, 100%).  
3. Three quick cycles: very dim night light (2700 K, 2%).  
4. Four quick cycles: experimental not tested on a lamp yet Wi-Fi setup mode (flashes magenta 4 times and opens the fallback AP).  
5. Five or more cycles: resets lamp settings while keeping Wi-Fi credentials.

Faults such as lost Wi-Fi, crash/watchdog/brownout resets, unsynced SNTP time, or a silent partner/Mi Flora sensor are reported through non-propagated colored flash codes (muted during Quiet hours) and recorded in a 10-line ring buffer stored in RTC\_NOINIT\_ATTR so logs survive crashes and OTA restarts with zero flash wear. Replacing Xiaomi's heavy miio\_app, HAP 4.0, and TLS cloud stack leaves roughly 140 KB of free heap, leaves roughly 140 KB of free heap. The stock firmware logs "no mem for ap info entry" during Wi-Fi scans.

## Source

Full firmware source, hardware notes, teardown photos, and GitHub Actions CI build workflows are available at <https://github.com/steanlab/moonlight-w4l>

[Yes, delete it](javascript:void(0);)
Cancel

[About Us](https://hackaday.com/about/)
[Contact Hackaday.io](mailto:projects-contact@hackaday.com)
[Give Feedback](https://hackaday.io/project/37)
[Terms of Use](https://hackaday.io/tos)
[Privacy Policy](https://supplyframe.com/company/privacy)
[Hackaday API](https://dev.hackaday.io/)
[Do not sell or share my personal information](#)

[© 2026 Hackaday](https://hackaday.io/)

![](//analytics.supplyframe.com/trackingservlet/impression?action=pageImpression&zone=HIO_post&extra=logged%3Dfalse%7ChaveAccountCookie%3D0%7C&ab=undefined)

## Gallery

![](./assets/d046eb82_6498081796138699526.jpg)
![](./assets/22e2db22_9717411796139102331.jpg)
![](./assets/7b44e2cb_5052111796141587571.jpg)
