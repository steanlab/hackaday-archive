[← Все проекты](../../index.md)

# Zbee154

![Zbee154](./assets/7344538f_7181191796397025526.jpg)

- **Original URL**: https://hackaday.io/project/207483-zbee154
- **Summary**: Open Zigbee 3.0 firmware for Hanshow Nebular 154 e-paper tags: 5 layouts, on-device QR/charts, NFC toggle, OTA, Z2M & Home Assistant

**Разделы**: [Компоненты (BOM)](bom.md) | [Файлы и медиа](files.md)

## Details

ZBee154 turns surplus retail Hanshow Nebular 154 electronic shelf labels (Pro 154Q-N, Plus 154Q-N, and 154R-N) into open, cloud-free Zigbee 3.0 sleepy end devices for Home Assistant.
Built on pvvx/ZigbeeTLc for the Telink TLSR8359 SoC and its 1.54" 200×200 four-color (BWRY) e-paper panel, the firmware supports five built-in layouts (classic, sensor, alert, qr, chart), dark mode, 24 pixel-art icons, multilingual UTF-8 proportional fonts, an on-device QR code generator, and sparkline charts—streamed row by row with no framebuffer in retention RAM.
Standard Zigbee clusters handle battery reporting, Identify, Poll Control, OTA updates, and an outgoing On/Off Toggle command when you tap the tag with an NFC phone. Verified on live hardware with Zigbee2MQTT 2.x and Home Assistant, with ready-to-use Blueprints and a ZHA custom quirk included.