[← Все проекты](../../index.md)

# Moonlight: ESPHome Firmware for Yeelight W4L

![Moonlight: ESPHome Firmware for Yeelight W4L](./assets/17a3dc8c_5052111796141587571.jpg)

- **Original URL**: https://hackaday.io/project/207503-moonlight-esphome-firmware-for-yeelight-w4l
- **Summary**: Cloud-free ESPHome firmware for Yeelight W4L (ESP32): factory color matrix, circadian adaptive light, BLE lux, and encrypted UDP sync.

**Разделы**: [Компоненты (BOM)](bom.md) | [Файлы и медиа](files.md)

## Details

Cloud-free ESPHome firmware for the Yeelight Smart LED Bulb W4L Multicolor (YLQPD-0011, ESP-WROOM-32D, 4 MB flash).
Teardown & quirks: Dumping stock flash/eFuses revealed a single-core ESP32 (DISABLE\_APP\_CPU) with an invalid factory MAC CRC8 in eFuse, requiring unicore mode and MAC CRC bypass in ESP-IDF 5.x. Bottom-side UART pads give wire access without desoldering. Warning: non-isolated mains PSU, flash at 3.3 V only.
Features: A custom w4l\_light component replicates Yeelight's extracted 14-point CCT curve (2700-6500 K), 3x3 CIE XYZ matrix, PWM floors, and a raw 468 nm blue bypass. Works standalone (web UI) or with Home Assistant: circadian adaptive light (solar + passive BLE Mi Flora lux), wind-down, 3 schedules, sunrise alarm, quick mains power-cycle gestures, encrypted UDP leader/follower sync, and an RTC event log. Drives 5 PWM channels (12-bit, 5 kHz) on GPIO19/21/23/26/27, leaves ~140 KB free heap, and builds factory/OTA images via GitHub Actions.