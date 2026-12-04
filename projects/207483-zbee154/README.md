[← Все проекты](../../index.md)

# Zbee154

![Zbee154](./assets/7344538f_7181191796397025526.jpg)

- **Original URL**: https://hackaday.io/project/207483-zbee154
- **Summary**: Open Zigbee 3.0 firmware for Hanshow Nebular 154 e-paper tags: 5 layouts, on-device QR/charts, NFC toggle, OTA, Z2M & Home Assistant
- **Tags**: `hardware`, `ongoing project`, `ZIGBEE`, `zigbee3`, `home-assistant`, `zha`, `Zigbee2mqtt`, `e-paper`, `e-ink`, `electronic-shelf-label`, `Esl`, `hanshow`, `HS9118`, `tlsr8359`, `tlsr8258`, `telink`, `firmware`, `nfc`, `reverse-engineering`, `pvvx`, `ZigbeeTLc`

## Links

- [Github Public Repo](https://github.com/steanlab/ZBee154)
- [Sibling BLE Slideshow Project (badge154)](https://github.com/steanlab/badge154)
- [Upstream SDK Base (ZigbeeTLc)](https://github.com/pvvx/ZigbeeTLc)
- [Home Assistant Community - Share your Projects](https://community.home-assistant.io/t/zbee154-turn-hanshow-nebular-154-pro-plus-qn-e-ink-price-tags-into-zigbee-3-0-displays-z2m-zha-blueprints/1037947?u=steanlab)
- [Koenkk/zigbee2mqtt—Discussions—Show and tell](https://github.com/Koenkk/zigbee2mqtt/discussions/33927)

**Разделы**: [Инструкции по сборке](instructions.md) | [Компоненты (BOM)](bom.md) | [Файлы и медиа](files.md)

## Details

ZBee154 turns surplus retail Hanshow Nebular 154 electronic shelf labels (Pro 154Q-N, Plus 154Q-N, and 154R-N) into open, cloud-free Zigbee 3.0 sleepy end devices for Home Assistant.
Built on pvvx/ZigbeeTLc for the Telink TLSR8359 SoC and its 1.54" 200×200 four-color (BWRY) e-paper panel, the firmware supports five built-in layouts (classic, sensor, alert, qr, chart), dark mode, 24 pixel-art icons, multilingual UTF-8 proportional fonts, an on-device QR code generator, and sparkline charts—streamed row by row with no framebuffer in retention RAM.
Standard Zigbee clusters handle battery reporting, Identify, Poll Control, OTA updates, and an outgoing On/Off Toggle command when you tap the tag with an NFC phone. Verified on live hardware with Zigbee2MQTT 2.x and Home Assistant, with ready-to-use Blueprints and a ZHA custom quirk included.

## Gallery

![](./assets/6be74d19_2426391796048001101.jpg)
![](./assets/459be369_7181191796397025526.jpg)
![](./assets/2007f405_431631796047992867.jpg)
![](./assets/6033525d_7105181796047982603.jpg)
![](./assets/c1bb4d34_598331796398574063.jpg)
![](./assets/ac09da77_3116071796048025672.jpg)
