# Hackaday.io Archive (`steanlab`)

Автоматический архив публичных проектов профиля [hackaday.io/steanlab](https://hackaday.io/steanlab).
Синхронизируется автоматически раз в сутки через GitHub Actions.

---

## Проекты

### [Zbee154](projects/207483-zbee154/README.md)
![Zbee154](projects/207483-zbee154/assets/f731bb5b_6785721798839997822.jpg)

> ZBee154 turns Hanshow 1.54"/1.60" retail price tags (Nebular 154 BWRY, Nebular 154R-N BWR, Stellar Pro-154R-N BWR, and Polaris Pro-160SQ-NP BWRY) into cloud-free Zigbee 3.0 devices for Home Assistant. Built on pvvx/ZigbeeTLc for Telink TLSR8359 and 200×200 BWRY/BWR e-paper panels, it provides: - Cluster 0xFC00 with 5 layouts (classic, sensor, alert, QR, chart), 24 icons, UTF-8 DejaVu Sans fonts (Latin, Cyrillic, Polish, Lithuanian), rotation (0/90/180/270°), dark mode, and red/yellow accents. - On-device QR codes (up to 106 bytes) and 44-point sparkline charts with no bitmap transfers. - NFC tap trigger (FM11NT083V) with double blue LED flash and outgoing Zigbee On/Off Toggle. - Battery reporting, 2550 mV brownout guard, NV flash persistence, OTA, and Zigbee2MQTT / ZHA / HA Blueprints.

- **ID**: `207483` | **Файлов**: 5 | **Медиа/ассетов**: 15 | **Логов**: 4 | [Оригинал на Hackaday.io](https://hackaday.io/project/207483)

### [badge437](projects/207488-badge437/README.md)
![badge437](projects/207488-badge437/assets/46f072e1_7850131796132824154.jpg)

> badge437 turns a discarded 4.37-inch four-color electronic shelf label Hanshow Nebular Pro 437Q-N (480×176 pixels, Telink TLSR8258) into a wireless picture frame and e-paper badge controlled straight from Chrome or Edge over Web Bluetooth—no vendor gateway or app store needed. The custom firmware stores up to 24 compressed slides in flash, supports 4-color and 8-color dithering from an installable offline PWA control page, cycles slides on a timer or on an NFC phone tap, supports OpenDisplay direct writes, and handles Bluetooth OTA updates with automatic trial-and-rollback protection. Stage 1 requires a one-time wired flash using an RP2040 programmer bridge (backing up the tag's factory flash first); after that, every picture, setting, and firmware update runs wirelessly over Bluetooth. Released binaries, web console, tools, and documentation are free for personal, non-commercial use (source code for the firmware remains closed).

- **ID**: `207488` | **Файлов**: 4 | **Медиа/ассетов**: 10 | **Логов**: 1 | [Оригинал на Hackaday.io](https://hackaday.io/project/207488)

### [pin16](projects/207441-pin16/README.md)
![pin16](projects/207441-pin16/assets/d3fc37cf_7757581795640253505.jpg)

> Solum Newton e-paper tags (EL016F*,EL022F*) use a SL EFR32BG22 (Cortex-M33) with debug-protected factory firmware, and an SWD unlock wipes it for good. The only way to somewhat revive a dead tag is OpenEPaperLink, with an AP (ESP32-S3+C6) on IEEE 802.15.4 (Thread). I tried that: slow updates, one picture in memory, dropped connections. So I wrote my own firmware. A tag becomes standalone: a picture frame waking on an NFC tap, or a slideshow of about 30 slides, with an optional OpenDisplay mode and an optional BTHome v2 beacon. Everything runs from a web page in Chrome over Web Bluetooth, no app and no account, installable as a PWA. Images sit in flash, raw or LZ4-compressed, with a thumbnail read back, and a built-in converter maps any photo to the panel's four colors, with crop, zoom, rotation, color correction, and a choice of dithering. The first flash needs an SWD programmer, later updates travel over Bluetooth, gated behind a required NFC tap so no one nearby can reflash

- **ID**: `207441` | **Файлов**: 0 | **Медиа/ассетов**: 7 | **Логов**: 0 | [Оригинал на Hackaday.io](https://hackaday.io/project/207441)

### [Moonlight: ESPHome Firmware for Yeelight W4L](projects/207503-moonlight-esphome-firmware-for-yeelight-w4l/README.md)
![Moonlight: ESPHome Firmware for Yeelight W4L](projects/207503-moonlight-esphome-firmware-for-yeelight-w4l/assets/7b44e2cb_5052111796141587571.jpg)

> Cloud-free ESPHome firmware for the Yeelight Smart LED Bulb W4L Multicolor (YLQPD-0011, ESP-WROOM-32D, 4 MB flash). Teardown & quirks: Dumping stock flash/eFuses revealed a single-core ESP32 (DISABLE_APP_CPU) with an invalid factory MAC CRC8 in eFuse, requiring unicore mode and MAC CRC bypass in ESP-IDF 5.x. Bottom-side UART pads give wire access without desoldering. Warning: non-isolated mains PSU, flash at 3.3 V only. Features: A custom w4l_light component replicates Yeelight's extracted 14-point CCT curve (2700-6500 K), 3x3 CIE XYZ matrix, PWM floors, and a raw 468 nm blue bypass. Works standalone (web UI) or with Home Assistant: circadian adaptive light (solar + passive BLE Mi Flora lux), wind-down, 3 schedules, sunrise alarm, quick mains power-cycle gestures, encrypted UDP leader/follower sync, and an RTC event log. Drives 5 PWM channels (12-bit, 5 kHz) on GPIO19/21/23/26/27, leaves ~140 KB free heap, and builds factory/OTA images via GitHub Actions.

- **ID**: `207503` | **Файлов**: 10 | **Медиа/ассетов**: 13 | **Логов**: 0 | [Оригинал на Hackaday.io](https://hackaday.io/project/207503)

### [LibreS3Lite: Open FW for Picooc S3 Lite Scale](projects/207586-libres3lite-open-fw-for-picooc-s3-lite-scale/README.md)
![LibreS3Lite: Open FW for Picooc S3 Lite Scale](projects/207586-libres3lite-open-fw-for-picooc-s3-lite-scale/assets/5a1ab9e6_1754781796643955604.jpg)

> LibreS3Lite rescues Picooc S3 Lite Wi-Fi scales (ESP8266EX revision) from proprietary cloud lock-in and turns them into a fast, 100% local open-source smart scale. Unlike BLE scales needing a nearby phone or proxy, the built-in ESP8266EX talks directly to your network over Wi-Fi in ~1.2 seconds on 4 x AAA batteries using static IP and channel caching. Inside, a Holtek-class LQFP48 weighing MCU samples the load cells and 50 kHz BIA electrodes, then sends raw weight (0.1 kg) and raw impedance (1 Ohm) to the ESP8266EX over 9600 8N1 UART0 (0xAA frames, ~sum checksum, status=6 upload ACK). Includes all recovered BIA formulas (Body Fat, Muscle, Skeletal Muscle, Water, Bone, Protein, Visceral Fat, BMR, Metabolic Age, Ideal Weight) verified against the official app. Supports Home Assistant MQTT Auto-Discovery, multi-user profile matching, JSON Webhooks, openScale sync / Health Connect / Google Fit, Apple Health, CRC-protected LittleFS offline buffering, Captive Portal setup, and LAN/web OTA

- **ID**: `207586` | **Файлов**: 10 | **Медиа/ассетов**: 19 | **Логов**: 0 | [Оригинал на Hackaday.io](https://hackaday.io/project/207586)

### [Open1603: Polimaster PM1603 IrDA Web App](projects/207682-open1603-polimaster-pm1603-irda-web-app/README.md)
![Open1603: Polimaster PM1603 IrDA Web App](projects/207682-open1603-polimaster-pm1603-irda-web-app/assets/386ba3ef_7769951796918627347.jpg)

> The Polimaster PM1603 is a silicone-potted, IP67-rated wristwatch dosimeter built to handle anything from background radiation up to 5 or 10 Sv/h while running for months on a coin cell. Its hardware refuses to age, yet its only interface is 2000s-era IrDA locked to legacy Windows software and a MySQL server. Open1603 replaces that legacy setup with a clean IrDA TinyTP protocol reference and a single-file WebUSB app that runs directly in Android Chrome over USB-OTG (or desktop Chrome/Edge) with SigmaTel STIr4200 adapters like the WBT-3052. Features include live dose and battery diagnostics, multi-unit conversion (uSv, mSv, mrem, mR), clock sync, alarm thresholds, watch menu toggles, and 1000-record history graphing with CSV export. Notes on compatible IrDA chips and microcontroller integration are also included.

- **ID**: `207682` | **Файлов**: 11 | **Медиа/ассетов**: 16 | **Логов**: 0 | [Оригинал на Hackaday.io](https://hackaday.io/project/207682)

### [ZBee213: Zigbee 3.0 for Hanshow Stellar 2.13 ESL](projects/207733-zbee213-zigbee-3-0-for-hanshow-stellar-2-13-esl/README.md)
![ZBee213: Zigbee 3.0 for Hanshow Stellar 2.13 ESL](projects/207733-zbee213-zigbee-3-0-for-hanshow-stellar-2-13-esl/assets/e7c3cdfb_3205021798840181373.jpg)

> ZBee213 brings native Zigbee 3.0 End Device firmware to Hanshow Stellar Pro-213R-N-E4LW, Stellar-M3N-E31HA, and compatible 2.13-inch (250x122 BWR) TLSR8359 electronic shelf labels (HS_EL5102_1M_62_04 PCB), pairing directly with Zigbee2MQTT and Home Assistant without a dedicated Wi-Fi access point. Building on the ZBee154 (https://github.com/steanlab/ZBee154) and ZBEE437 (https://github.com/steanlab/ZBEE437) projects, it solves the silent screen update failures caused by the Fitipower JD79656 controller and PB7 active-low power control, while also shipping builds for SSD1680 and UC8151/UC8252 revisions. Features include 7 display layouts (classic, sensor, alert, QR, chart, adaptive 4-tile dashboard, and LZ4 custom bitmaps), runtime 0/90/180/270 rotation, 32 icons, multi-language UTF-8 fonts, NFC tap Zigbee toggle, OTA updates, brownout protection, and an RP2040 programmer with backup and variant detection. Source code, releases, and documentation: https://github.com/steanlab/ZBee213

- **ID**: `207733` | **Файлов**: 11 | **Медиа/ассетов**: 26 | **Логов**: 4 | [Оригинал на Hackaday.io](https://hackaday.io/project/207733)

### [ZBee350 & ZBee420: 3.5" BWRY & 4.2" Zigbee ESLs](projects/207886-zbee350-zbee420-3-5-bwry-4-2-zigbee-esls/README.md)
![ZBee350 & ZBee420: 3.5" BWRY & 4.2" Zigbee ESLs](projects/207886-zbee350-zbee420-3-5-bwry-4-2-zigbee-esls/assets/706e888e_8494101797950647394.png)

> Open-source Zigbee 3.0 Sleepy End Device firmware (pvvx/ZigbeeTLc) turning surplus 3.50" BWRY and 4.20" BWR Hanshow ESLs into zero-standby Home Assistant dashboards with native Zigbee2MQTT and ZHA support, needing no BLE proxies or cloud hubs. ZBee350 runs on Polaris Pro 350EQ-HN (480x232 BWRY, JD7966x, HS9118, 1 MiB flash, single 2x CR2450 pack, FM11NT083V NFC, RGB LED). Pads face the front glass, requiring front teardown and RP2040-Zero SWire flashing while protecting 0x0F8000 LUT and 0x0FF000 XTAL trim. ZBee420 supports two 4.20" 400x300 BWR models with dual CR2450-2P3.0V bays (4 cells total) and battery-bay pad access (no teardown). Green XL-3N@ (HSEL5104_2M_69_01) uses TLSR8359 (512 KiB), NT082C NFC, PC5 reed, and USB-UART. Black 420R-N (HSEL5_04_20M_33) uses a single HS9118 (1 MiB), SSD1683, and RP2040 SWire (flash_zbee.py). Both deliver 7 layouts (0xFC00), 32 icons, rotation, LZ4 custom graphics, and OTA.

- **ID**: `207886` | **Файлов**: 11 | **Медиа/ассетов**: 38 | **Логов**: 6 | [Оригинал на Hackaday.io](https://hackaday.io/project/207886)

### [Gecko Slide: Open Firmware for SES V300 5.9" BWRY](projects/207941-gecko-slide-open-firmware-for-ses-v300-5-9-bwry/README.md)
![Gecko Slide: Open Firmware for SES V300 5.9" BWRY](projects/207941-gecko-slide-open-firmware-for-ses-v300-5-9-bwry/assets/4e26e3b6_5533731798318219977.jpg)

> Gecko Slide (formerly SESoid) turns the SES-imagotag V300 (GU510, EDG3-0590A) 5.9-inch 4-color e-paper shelf label into a standalone slideshow frame controlled via Web Bluetooth with no gateway or cloud. The board packs an EFR32FG22 (Flex Gecko Series 2) Cortex-M33 MCU at 38.4 MHz (256 KB flash, 32 KB RAM), HFXO and 32.768 kHz LFXO crystals, a PDi 720x256 BWRY display (0x0D04), a Winbond 512 KiB SPI NOR flash (EF 40 13), and a GPIO-powered NXP NTAG I2C plus NFC chip on five parallel CR2450 cells. Factory tags unlock via SWD DCI. With no buttons or LEDs, NFC field-detect wakes the tag from EM2 sleep, opens BLE windows, and unlocks sensitive actions like fail-safe A/B OTA updates. A custom bare-metal BLE link layer runs directly on RAIL while a single-file PWA handles dot-gain dithering, streaming uploads, and NDEF writing.

- **ID**: `207941` | **Файлов**: 6 | **Медиа/ассетов**: 17 | **Логов**: 2 | [Оригинал на Hackaday.io](https://hackaday.io/project/207941)
