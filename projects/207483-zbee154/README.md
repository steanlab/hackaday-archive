[← Все проекты](../../index.md)

# Zbee154

![Zbee154](./assets/459be369_7181191796397025526.jpg)

- **Original URL**: https://hackaday.io/project/207483-zbee154
- **Summary**: ZBee154 turns Hanshow 1.54"/1.60" retail price tags (Nebular 154 BWRY, Stellar Pro-154R-N BWR, and Polaris Pro-160SQ-NP BWRY) into cloud-free Zigbee 3.0 devices for Home Assistant. Built on pvvx/ZigbeeTLc for Telink TLSR8359 and 200×200 BWRY/BWR e-paper panels, it provides: - Cluster 0xFC00 with 5 layouts (classic, sensor, alert, QR, chart), 24 icons, UTF-8 DejaVu Sans fonts (Latin, Cyrillic, Polish, Lithuanian), rotation (0/90/180/270°), dark mode, and red/yellow accents. - On-device QR codes (up to 106 bytes) and 44-point sparkline charts with no bitmap transfers. - NFC tap trigger (FM11NT083V) with double blue LED flash and outgoing Zigbee On/Off Toggle. - Battery reporting, 2550 mV brownout guard, NV flash persistence, OTA, and Zigbee2MQTT / ZHA / HA Blueprints.
- **Tags**: `hardware`, `ongoing project`, `ZIGBEE`, `zigbee3`, `home-assistant`, `zha`, `Zigbee2mqtt`, `e-paper`, `e-ink`, `electronic-shelf-label`, `Esl`, `hanshow`, `HS9118`, `tlsr8359`, `tlsr8258`, `telink`, `firmware`, `nfc`, `reverse-engineering`, `pvvx`, `ZigbeeTLc`

## Links

- [Github Public Repo](https://github.com/steanlab/ZBee154)
- [Sibling BLE Slideshow Project (badge154)](https://github.com/steanlab/badge154)
- [Upstream SDK Base (ZigbeeTLc)](https://github.com/pvvx/ZigbeeTLc)
- [Home Assistant Community - Share your Projects](https://community.home-assistant.io/t/zbee154-turn-hanshow-nebular-154-pro-plus-qn-e-ink-price-tags-into-zigbee-3-0-displays-z2m-zha-blueprints/1037947?u=steanlab)
- [Koenkk/zigbee2mqtt—Discussions—Show and tell](https://github.com/Koenkk/zigbee2mqtt/discussions/33927)
- [ZBee154: Alte Preisschilder als Zigbee-Anzeige – m](https://koennig.de/zbee154-alte-preisschilder-als-zigbee-anzeige-mit-grenzen/)
- [Hackster.io — The Price Is Right for These Zigbee](https://www.hackster.io/news/the-price-is-right-for-these-zigbee-displays-355e16c6c3db)
- [MechaNoticias — ZBee154 convierte etiquetas de pre](https://noticias.mechatronicstore.cl/robotica/zbee154-convierte-etiquetas-de-precio-e-paper-en-pantallas-zigbee)

**Разделы**: [Инструкции по сборке](instructions.md) | [Компоненты (BOM)](bom.md) | [Файлы и медиа](files.md)

## Details

# Project Details

For [Zbee154](https://hackaday.io/project/207483)

Zigbee 3.0 firmware for Hanshow Nebular, Stellar & Polaris 160SQ e-paper tags: 5 layouts, QR/charts, NFC, OTA, Z2M & HA

[Siarhei Besarab](https://hackaday.io/steanlab)

I turned discarded 1.54-inch and 1.60-inch Hanshow retail price tags (Nebular 154, Stellar Pro-154R-N, and Polaris Pro-160SQ-NP) into open-source Zigbee 3.0 displays for Home Assistant — no cloud, no proprietary base station, no custom image servers.

## Why Zigbee on a price tag

I like cheap, ultra-low-power hardware; it fits a sustainable view of electronics. Because e-paper is bistable, it only draws power when the screen updates, making surplus retail electronic shelf labels (ESLs) ideal for glanceable room dashboards and status indicators.

Previously, I built BLE slideshow firmware for this same tag ([badge154](https://github.com/steanlab/badge154)), which works well for manual uploads from a browser. For home automation—like showing live room temperatures, door alerts, or guest Wi-Fi QR codes—Bluetooth is awkward compared to a mesh network. Zigbee 3.0 fits Home Assistant far better: deep-sleep battery life, mesh routing, standard clusters, queued commands on check-in, and wireless OTA upgrades.

## Inside the hardware

All three supported lineups are built around the Telink TLSR8359 (TLSR8258 family) SoC with 64 KB SRAM (32 KB deep-sleep retention), an FM11NT083V NFC tag chip over hardware I2C (PC0/PC1, CS=PC6, IRQ=PC4), an active-low RGB LED, and SoC VBAT monitoring on PB3:

- Nebular 154 (Pro 154Q-N, Plus 154Q-N, 154R-N, IMAGE\_TYPE 0x8154) and Polaris Pro-160SQ-NP (1.60" square, IMAGE\_TYPE 0x8156): 200x200 four-color (BWRY) "JD"-family e-paper controller (BUSY=PA1 active-low, RESET=PD4, DC=PB7, CS=PD2, CLK=PD7, MOSI=PB6, ENABLE=PB5, LED\_RED=PB4).  
- Stellar Pro-154R-N-E4HW (IMAGE\_TYPE 0x8155): 1.54" 200x200 three-color (BWR) SSD1680 controller (BUSY=PA1 active-high, RESET=PD4, DC=PD7, CS=PB4, CLK=PB5, MOSI=PB6, ENABLE=PC5, LED\_RED=PB7)

## Display engine and layouts

Instead of eating 10 KB of retention RAM with a full framebuffer, ZBee154 renders the 200×200 four-color display on the fly, row by row (50 bytes per row). Through custom cluster 0xFC00 (using no manufacturer ID so any Zigbee library can write to it cleanly), the tag supports:

- 5 built-in layouts: classic (4 wrapped UTF-8 lines), sensor (32x32 icon + title + 34 px large value + subtitles), alert (colored banner + icon + message), qr (on-device Version 1-5 EC-L QR encoder up to 106 bytes), and chart (bar/sparkline plot up to 44 points).

- Color, rotation & theming: supports normal, yellow, or red accents (yellow falls back to red on 3-color Stellar Pro BWR), display rotation (0/90/180/270 deg), and dark mode (invert: true).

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

## Flashing & SPI Flash Lock

Browser WebSerial flashers (ATC\_BLE\_OEPL\_Image\_Upload.html, ATC\_TLSR\_Paper\_UART\_Flasher.html) are TX-only with no readback verification. On newer tags (Stellar Pro-154R-N, Polaris Pro-160SQ-NP, 0xEB6013 SPI flash), the flash chip can remain in Deep Power-Down on reset and ships with 16-bit SR1+SR2 (0x407C, CMP + BP) write protection, causing WebSerial tools to report "Done" without writing anything. Use the bidirectional RP2040 programmer (<https://github.com/gerard780/hanshow-rp2040-programmer> v1.6 + tools/flash\_zbee.py from the repo), which issues 0xAB, clears SR1+SR2, and verifies SHA-256.

## Gallery

![](./assets/b469f6bb_1284021796748063002.jpg)
![](./assets/6be74d19_2426391796048001101.jpg)
![](./assets/ac09da77_3116071796048025672.jpg)
![](./assets/2007f405_431631796047992867.jpg)
![](./assets/9e572b1b_4783741797006090410.jpg)
![](./assets/c1bb4d34_598331796398574063.jpg)
![](./assets/0ec59ab9_6766901796747893257.jpg)
![](./assets/6033525d_7105181796047982603.jpg)
![](./assets/459be369_7181191796397025526.jpg)


## Project Logs

- [Polaris Pro-160SQ-NP & RP2040 Flashing Fix](logs/001-polaris-pro-160sq-np-rp2040-flashing-fix.md)
- [Update: Added Hanshow Stellar Pro-154R-N-E4HW (BWR) support](logs/002-update-added-hanshow-stellar-pro-154r-n-e4hw-bwr-support.md)