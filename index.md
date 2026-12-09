# Hackaday.io Archive (`steanlab`)

Автоматический архив публичных проектов профиля [hackaday.io/steanlab](https://hackaday.io/steanlab).
Синхронизируется автоматически раз в сутки через GitHub Actions.

---

## Проекты

### [Zbee154](projects/207483-zbee154/README.md)
![Zbee154](projects/207483-zbee154/assets/459be369_7181191796397025526.jpg)

> ZBee154 turns surplus retail Hanshow Nebular 154 electronic shelf labels (Pro 154Q-N, Plus 154Q-N, and 154R-N) into open, cloud-free Zigbee 3.0 sleepy end devices for Home Assistant. Built on pvvx/ZigbeeTLc for the Telink TLSR8359 SoC and its 1.54" 200×200 four-color (BWRY) e-paper panel, the firmware supports five built-in layouts (classic, sensor, alert, qr, chart), dark mode, 24 pixel-art icons, multilingual UTF-8 proportional fonts, an on-device QR code generator, and sparkline charts—streamed row by row with no framebuffer in retention RAM. Standard Zigbee clusters handle battery reporting, Identify, Poll Control, OTA updates, and an outgoing On/Off Toggle command when you tap the tag with an NFC phone. Verified on live hardware with Zigbee2MQTT 2.x and Home Assistant, with ready-to-use Blueprints and a ZHA custom quirk included.

- **ID**: `207483` | **Файлов**: 4 | **Медиа/ассетов**: 12 | **Логов**: 1 | [Оригинал на Hackaday.io](https://hackaday.io/project/207483)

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
