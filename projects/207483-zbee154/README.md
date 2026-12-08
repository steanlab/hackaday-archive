[← Все проекты](../../index.md)

# Zbee154

![Zbee154](./assets/459be369_7181191796397025526.jpg)

- **Original URL**: https://hackaday.io/project/207483-zbee154
- **Summary**: ZBee154 turns surplus retail Hanshow Nebular 154 electronic shelf labels (Pro 154Q-N, Plus 154Q-N, and 154R-N) into open, cloud-free Zigbee 3.0 sleepy end devices for Home Assistant. Built on pvvx/ZigbeeTLc for the Telink TLSR8359 SoC and its 1.54" 200×200 four-color (BWRY) e-paper panel, the firmware supports five built-in layouts (classic, sensor, alert, qr, chart), dark mode, 24 pixel-art icons, multilingual UTF-8 proportional fonts, an on-device QR code generator, and sparkline charts—streamed row by row with no framebuffer in retention RAM. Standard Zigbee clusters handle battery reporting, Identify, Poll Control, OTA updates, and an outgoing On/Off Toggle command when you tap the tag with an NFC phone. Verified on live hardware with Zigbee2MQTT 2.x and Home Assistant, with ready-to-use Blueprints and a ZHA custom quirk included.
- **Tags**: `hardware`, `ongoing project`, `ZIGBEE`, `zigbee3`, `home-assistant`, `zha`, `Zigbee2mqtt`, `e-paper`, `e-ink`, `electronic-shelf-label`, `Esl`, `hanshow`, `HS9118`, `tlsr8359`, `tlsr8258`, `telink`, `firmware`, `nfc`, `reverse-engineering`, `pvvx`, `ZigbeeTLc`

## Links

- [Github Public Repo](https://github.com/steanlab/ZBee154)
- [Sibling BLE Slideshow Project (badge154)](https://github.com/steanlab/badge154)
- [Upstream SDK Base (ZigbeeTLc)](https://github.com/pvvx/ZigbeeTLc)
- [Home Assistant Community - Share your Projects](https://community.home-assistant.io/t/zbee154-turn-hanshow-nebular-154-pro-plus-qn-e-ink-price-tags-into-zigbee-3-0-displays-z2m-zha-blueprints/1037947?u=steanlab)
- [Koenkk/zigbee2mqtt—Discussions—Show and tell](https://github.com/Koenkk/zigbee2mqtt/discussions/33927)

**Разделы**: [Инструкции по сборке](instructions.md) | [Компоненты (BOM)](bom.md) | [Файлы и медиа](files.md)

## Details

# Project Details

For [Zbee154](https://hackaday.io/project/207483)

Open Zigbee 3.0 firmware for Hanshow Nebular 154 e-paper tags: 5 layouts, on-device QR/charts, NFC toggle, OTA, Z2M & Home Assistant

[Siarhei Besarab](https://hackaday.io/steanlab)

I turned discarded 1.54-inch Hanshow Nebular retail price tags into open, cloud-free Zigbee 3.0 smart-home displays for Home Assistant—complete with five built-in layouts, on-device QR codes and sparkline charts, multilingual UTF-8 fonts, RGB LED alerts, OTA updates, and phone-tap NFC triggers.

## Why Zigbee on a price tag

I like cheap, ultra-low-power hardware; it fits a sustainable view of electronics. Because e-paper is bistable, it only draws power when the screen updates, making surplus retail electronic shelf labels (ESLs) ideal for glanceable room dashboards and status indicators.

Previously, I built BLE slideshow firmware for this same tag ([badge154](https://github.com/steanlab/badge154)), which works well for manual uploads from a browser. For home automation—like showing live room temperatures, door alerts, or guest Wi-Fi QR codes—Bluetooth is awkward compared to a mesh network. Zigbee 3.0 fits Home Assistant far better: deep-sleep battery life, mesh routing, standard clusters, queued commands on check-in, and wireless OTA upgrades.

## Inside the hardware

The Hanshow Nebular 154 (Pro 154Q-N, Plus 154Q-N, and 154R-N) packs a neat set of peripherals onto a coin-cell board:

• SoC: Telink TLSR8359 (TLSR8258 family, 64 KB SRAM with 32 KB deep-sleep retention)  
• Display: 1.54" 200×200 four-color e-paper panel (Black, White, Red, Yellow — BWRY), full refresh in ~25 seconds  
• NFC: FM11NT083V over I2C, used as a button-free tap/wake trigger  
• Indicator: Active-low RGB LED  
• Battery sensing: SoC VBAT ADC (PB3)  
• Debug / Flashing: Exposed SWS, NRST, VCC, and GND pads on the PCB

## Display engine and layouts

Instead of eating 10 KB of retention RAM with a full framebuffer, ZBee154 renders the 200×200 four-color display on the fly, row by row (50 bytes per row). Through custom cluster 0xFC00 (using no manufacturer ID so any Zigbee library can write to it cleanly), the tag supports:

Five built-in layouts:  
  – classic: 4 lines of text with automatic word-wrap  
  – sensor: top icon + header, large 34 px bold readout, and two subtitle lines  
  – alert: full-width colored top banner (normal, yellow, or red) + icon + message body  
  – qr: on-device QR code generator (Versions 1–5 EC-L, up to 106 bytes—great for guest Wi-Fi or Home

Assistant links without transferring bitmaps over Zigbee)  
  – chart: header, big current value, and up to a 44-point bar/sparkline plot

Dark theme & accents: invert flag swaps light/dark backgrounds, paired with normal, yellow, or red color accents.

24 built-in icons: 16×16 pixel-art icons (scaled 2× to 32×32) covering sensors, doors/windows, locks, weather, trash, washer, alerts, Wi-Fi, and more (mapped to mdi: names in Zigbee2MQTT).

Multilingual UTF-8 fonts: Proportional DejaVu Sans bitmap fonts (13 px regular, 14 px bold, 34 px bold digits) supporting English, Russian, Ukrainian, Belarusian, Polish, Lithuanian, basic German/French, and UI/currency symbols (° № ± × € £ ₴ ₽ ↑ ↓ ← → ✓ ✕ • « »).

## Zigbee 3.0, NFC taps, and Home Assistant

ZBee154 runs as a Zigbee 3.0 Sleepy End Device on top of pvvx/ZigbeeTLc (https://github.com/pvvx/ZigbeeTLc), implementing Power Configuration (voltage & battery %), Identify (green LED blink), Scenes, Poll Control, Diagnostics, and ZCL OTA upgrades.

NFC tap = wake + smart-home button: Tapping the tag with an NFC-enabled phone gives a crisp, battery-friendly double blue flash (~370 ms) and wakes the radio. If joined, the tag opens a 30-second fast-poll window, sends a Poll Control check-in to flush queued updates, and fires a standard Zigbee On/Off Toggle (0x0006 client cluster) so you can trigger Home Assistant automations or bind the tag directly to a Zigbee light or switch. If disconnected, a tap triggers an immediate rejoin.

RGB LED alerts: Cluster 0xFC00 includes a notify\_led command for low-duty pulse-blinking (60 ms ON / 440 ms OFF, 5 seconds default in red, green, blue, or yellow) to draw attention to critical alerts without draining the coin cell.

Zigbee2MQTT 2.x & Home Assistant: Verified on live hardware with the included zbee154.mjs external converter (with automatic payload chunking and active check-in queuing) plus three Home Assistant Blueprints for sensor dashboards (with refresh throttling), alert banners, and NFC tap actions.

ZHA support: A quirks v2 custom quirk (quirk\_zbee154.py) is also included in the repository (live ZHA testing is still pending).

## Power safety, flashing, and recovery

• Coin-cell protection: Multi-attribute writes are debounced for 1 second into a single refresh, identical payloads are deduplicated via an FNV-1a hash, and display state persists in NV flash across battery swaps. Before firing the e-paper charge pump, firmware checks VBAT and skips refreshes below 2.55 V (low\_battery\_skip) to prevent brownout bootloops.  
• Watchdog & diagnostics: A 3-second hardware watchdog and a 45-second panel BUSY timeout keep the tag from hanging, while refresh\_seq, panel\_timeouts, panel\_status, and the panel controller's own temperature reading (panel\_temp) report back to the coordinator.  
• Flashing & unbricking: Initial flashing uses the tag's SWS/NRST pads over a 3.3 V USB-UART adapter (or pvvx/TLSRPGM), and all future firmware updates can run over Zigbee OTA (.zigbee). Because sleepy Zigbee firmware powers down SWS quickly and some chips have SPI flash SR2 protection bits set, the repository also documents a deterministic Raspberry Pi Pico (RP2040) MicroPython recovery script that halts the CPU out of reset, clears flash locks, and wipes the three Telink boot slots (0x00000, 0x20000, 0x40000) while preserving upper-flash factory panel calibration.

## Tools and current status

Tested live against Home Assistant and Zigbee2MQTT 2.x using an ESP32-C6 coordinator running busware firmware (pressed into service after the NAND flash on my Perenio PEJIR01 router died mid-project). Text/layout updates, QR codes, sparkline charts, NFC toggle actions, LED notifications, diagnostics, and Zigbee OTA updates are all verified on physical tags; live testing of the ZHA quirk is next.

## Gallery

![](./assets/b469f6bb_1284021796748063002.jpg)
![](./assets/6be74d19_2426391796048001101.jpg)
![](./assets/ac09da77_3116071796048025672.jpg)
![](./assets/2007f405_431631796047992867.jpg)
![](./assets/c1bb4d34_598331796398574063.jpg)
![](./assets/0ec59ab9_6766901796747893257.jpg)
![](./assets/6033525d_7105181796047982603.jpg)
![](./assets/459be369_7181191796397025526.jpg)


## Project Logs

- [Update: Added Hanshow Stellar Pro-154R-N-E4HW (BWR) support](logs/001-update-added-hanshow-stellar-pro-154r-n-e4hw-bwr-support.md)