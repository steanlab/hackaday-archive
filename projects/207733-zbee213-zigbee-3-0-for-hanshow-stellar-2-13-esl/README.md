[← Все проекты](../../index.md)

# ZBee213: Zigbee 3.0 for Hanshow Stellar 2.13 ESL

![ZBee213: Zigbee 3.0 for Hanshow Stellar 2.13 ESL](./assets/e7c3cdfb_3205021798840181373.jpg)

- **Original URL**: https://hackaday.io/project/207733-zbee213-zigbee-30-for-hanshow-stellar-213-esl
- **Summary**: ZBee213 brings native Zigbee 3.0 End Device firmware to Hanshow Stellar Pro-213R-N-E4LW, Stellar-M3N-E31HA, and compatible 2.13-inch (250x122 BWR) TLSR8359 electronic shelf labels (HS_EL5102_1M_62_04 PCB), pairing directly with Zigbee2MQTT and Home Assistant without a dedicated Wi-Fi access point. Building on the ZBee154 (https://github.com/steanlab/ZBee154) and ZBEE437 (https://github.com/steanlab/ZBEE437) projects, it solves the silent screen update failures caused by the Fitipower JD79656 controller and PB7 active-low power control, while also shipping builds for SSD1680 and UC8151/UC8252 revisions. Features include 7 display layouts (classic, sensor, alert, QR, chart, adaptive 4-tile dashboard, and LZ4 custom bitmaps), runtime 0/90/180/270 rotation, 32 icons, multi-language UTF-8 fonts, NFC tap Zigbee toggle, OTA updates, brownout protection, and an RP2040 programmer with backup and variant detection. Source code, releases, and documentation: https://github.com/steanlab/ZBee213
- **Tags**: `hardware`, `ongoing project`, `ZIGBEE`, `Zigbee2mqtt`, `homeassistant`, `hanshow`, `e-ink`, `tlsr8359`, `tlsr8258`, `RP2040`, `nfc`, `ota`, `iot`, `Stellar Pro 213rn`, `Stellar Pro m3n@`, `e4lw`, `e31ha`, `electronic shelf label`

## Links

- [Public Repo](https://github.com/steanlab/ZBee213)
- [Zbee154 on Hackster.io](https://www.hackster.io/news/the-price-is-right-for-these-zigbee-displays-355e16c6c3db.)
- [Sibling Project (Zbee437)](https://github.com/steanlab/ZBee437)
- [Hackster.io Guide & Pogo Jig STLs](https://www.hackster.io/steanlab/zbee213-zigbee-3-0-firmware-for-2-13-e-ink-esls-54de19)
- [Community.home-assistant.io](https://community.home-assistant.io/t/zbee-open-source-zigbee-3-0-firmware-for-15-hanshow-e-ink-price-tags-1-54-to-4-37-native-z2m-merged-zha-blueprints/1040825)
- [Reddit Discussion (r/homeassistant)](https://www.reddit.com/r/homeassistant/comments/1yld09r/everyone_bought_cheap_213_hanshow_price_tags_and/)
- [ZBee213: Preisschilder werden Displays für Home As](https://koennig.de/zbee213-preisschilder-werden-displays-fuer-home-assistant/)
- [Sibling Project (Zbee350 3.5" BWRY)](https://github.com/steanlab/ZBee350)
- [Sibling Project (ZBee420 4.2" BWR)](https://github.com/steanlab/ZBee420)
- [Zigbee2MQTT Native PR #14205 (Merged)](https://github.com/Koenkk/zigbee-herdsman-converters/pull/14205)
- [Reddit Update (3.5" & 4.2" + Z2M)](https://www.reddit.com/r/homeassistant/comments/1yqxkcw/a_comment_here_convinced_me_to_finish_the_42/)
- [ZBee213 Turns Surplus Hanshow Price Tags Into Home](https://lockergnome.com/zbee213-hanshow-price-tags-home-assistant-zigbee-displays/)

**Разделы**: [Инструкции по сборке](instructions.md) | [Компоненты (BOM)](bom.md) | [Файлы и медиа](files.md)

## Details

# Project Details

For [ZBee213: Zigbee 3.0 for Hanshow Stellar 2.13 ESL](https://hackaday.io/project/207733)

Native Zigbee 3.0 firmware for Hanshow Stellar 2.13 e-paper tags (JD79656, SSD1680, UC) with dashboards, LZ4 images, and NFC tap.

[Siarhei Besarab](https://hackaday.io/steanlab)

Surplus 2.13-inch electronic shelf labels from Hanshow (such as Stellar Pro-213R-N and Stellar-M3N@) are among the most widely available e-paper tags on the maker market, often bought in packs of 10 to 50 from store liquidations and eBay. A large share of discussions and [open issues](https://github.com/atc1441/ATC_TLSR_Paper/issues/40) in atc1441's ATC\_TLSR\_Paper and [OpenEPaperLink](https://github.com/OpenEPaperLink/OpenEPaperLink) revolves around these exact Hanshow models, fueled by browser BLE flashing on older unlocked batches. However, most of that ecosystem locks users into either Bluetooth proxies or building and maintaining a dedicated ESP32 OpenEPaperLink access point just to drive a couple of room displays in Home Assistant. At the same time, makers who already own wired RP2040 programmers or pre-soldered tags still lack a drop-in native Zigbee 3.0 firmware that joins an existing Zigbee2MQTT or ZHA coordinator directly without extra bridges. ZBee213 fills this gap as part of the unified ZBee firmware family alongside ZBee154 (1.54-inch tags, covered on Hackster News at <https://www.hackster.io/news/the-price-is-right-for-these-zigbee-displays-355e16c6c3db> and Hackaday at https://hackaday.io/project/207483-zbee154) and ZBEE437 (4.37-inch tags at https://github.com/steanlab/ZBEE437).

EXISTING PROBLEMS WITH HANSHOW STELLAR 2.13 TAGS

Repurposing 2.13-inch (250x122) Hanshow Stellar Pro-213R-N-E4LW, Stellar-M3N-E31HA, and Stellar-MN@ electronic shelf labels has historically run into four major obstacles.

First, stock tags use a proprietary low-power RF protocol that cannot join standard smart home networks. While projects like OpenEPaperLink work well, they require building and maintaining a dedicated ESP32 access point rather than joining an existing Zigbee 3.0 mesh.

Second, although Stellar Pro-213R-N, Stellar-M3N@, and Stellar-MN@ share the same TLSR8359 base PCB layout, production batches ship with incompatible e-paper glass controllers and different power switching pins regardless of the case sticker. Most public pinouts assume an SSD1680 or UC8151 controller powered via PC5 with PB7 unused. In reality, both Stellar Pro-213R-N and many Stellar-M3N@ units use a Fitipower JD79656 controller powered active-low through PB7, with active-low BUSY on PA1 and PC5 wired as a pulled-up input. Flashing an SSD1680 build onto a JD79656 tag drives PB7 HIGH, keeping the panel completely unpowered: the radio pairs and LEDs blink normally, while the screen never updates. Older Stellar-MFN@ units also exist with 212x104 panels that are physically incompatible with 250x122 drivers.

Third, wired flashing is full of silent failure traps. Browser TX-only WebSerial tools lack readback verification and report success even when every SPI write is ignored. Newer internal flash chips (such as 0xEB6013 and 0x681013) remain in Deep Power-Down until command 0xAB is issued, arrive with 16-bit SR1+SR2 (0x407C, BP + CMP) write protection that ignores 8-bit unlock commands, and boot from an uncalibrated ~16-22 MHz RC clock that breaks fixed 24 MHz SWire timing if CPU halt is not re-verified after auto-speed detection. Worse, running a full chip erase (0x60) destroys factory panel configuration (0x7A000), serial data (0x7D000), and RF crystal calibration (0x7F000), while leaving stock bytes in 0x34000..0x41FFF breaks Zigbee NV initialization on cold boot.

Fourth, the 250x122 display controller maps each 122-pixel active row inside a 16-byte (128-bit) memory stride with 6 unused padding bits per scanline, so naive byte-reversed framebuffers shift the rendered image by 6 pixels. On top of that, aging coin cells sag sharply under e-paper charge-pump pulses, causing brownout bootloops unless protected in software, and PA7 shares the blue LED with hardware SWire (SWS), which blocks wired recovery if left driven as a GPIO.

THE ZBEE213 SOLUTION

ZBee213 is a native Zigbee 3.0 Sleepy End Device firmware built as the 2.13-inch sibling to ZBee154 (https://github.com/steanlab/ZBee154) and ZBEE437 (https://github.com/steanlab/ZBEE437). It pairs directly with Zigbee2MQTT and Home Assistant ZHA, combining the TLSR8359 hardware layer and RP2040 verification workflow from ZBee154 with the adaptive rectangular UI engine, custom LZ4 image streaming, and upper-flash protection architecture from ZBEE437.

Three dedicated firmware targets are provided:  
- ZBee213-Pro-JD79656 (OTA Image Type 0x8213) for JD79656 Stellar Pro-213R-N and Stellar-M3N@ batches (PB7 active-low enable, PA1 active-low busy)  
- ZBee213-SSD1680 (OTA Image Type 0x8214) for SSD1680 Stellar-M3N/MN@ tags (PC5+PB7 enable, PA1 active-high busy)  
- ZBee213-UC (OTA Image Type 0x8215) for UC8151/UC8252 revisions (PC5 enable, PA1 active-low busy)

KEY HARDWARE AND FIRMWARE FEATURES

Zero-Framebuffer Streaming and Clean 122-in-128 Bit Packing: Pixel rows are rendered on the fly in retention RAM and packed across bits 0..121 of each 16-byte row without shifting.

Seven Built-In Layouts on ZCL Cluster 0xFC00: Classic (4 lines with Key|Value alignment), Sensor (large hero numeric value with separated unit and inline secondary icon), Alert (full-width red or black header banner), QR (on-device Versions 1 to 5 EC-L QR encoder up to 106 bytes), Chart (up to 44 bar points), Adaptive Dashboard (1 to 4 dynamic tiles with inline icons and Key|Value pairs), and Custom Image (compressed 250x122 BWR bitmaps streamed over Zigbee into a dedicated 12 KiB flash slot at 0x2E000..0x30FFF using LZ4 with per-scanline XOR and CRC-32 verification).

Runtime Rotation and Rich Typography: Supports 0, 90, 180, and 270 degree orientation over Zigbee, 32 native 32x32 pixel-art icons, and tightly bit-packed DejaVu Sans fonts (11 px, 15 px bold, 26 px bold, and 38 px bold numerals) covering English, Polish, Lithuanian, German, French, and Russian/Ukrainian/Belarusian Cyrillic plus UI symbols.

NFC Tap Action and Low-Power Guardrails: An FM11NT083V-class NFC interface on I2C (PC0/PC1/PC4/PC6) uses volatile IRQ arming (avoiding EEPROM wear) to trigger a 30-second Zigbee fast-poll window, double-flash the green LED, and send an outgoing On/Off Toggle command (0x0006) to Zigbee2MQTT or ZHA. Before any display refresh, battery ADC (PB3) checks voltage and skips refreshes below 2550 mV to prevent brownouts. PA7 stays in AS\_SWIRE mode during boot, idle, and deep sleep so wired SWire access always remains open.

Verified Flashing with Automatic Variant Detection: The included Python RP2040 programmer (flash\_zbee213.py) enforces a mandatory dual 512 KiB readback backup, inspects the dump to detect JD79656, SSD1680, or UC signatures, rejects incompatible 212x104 hardware, wakes SPI flash via MSPI (0xAB), unlocks 16-bit SR1+SR2, clears stale NV regions below 0x78000, preserves 0x78000..0x7FFFF factory calibration, writes sector 0 last, and verifies full 512 KiB readback.

Links to related projects in the ZBee family:  
<https://github.com/steanlab/ZBee213> (2.13-inch 250x122 BWR Stellar tags)  
<https://github.com/steanlab/ZBee154> (1.54-inch and 1.60-inch TLSR8359 tags)  
<https://github.com/steanlab/ZBEE437> (4.37-inch 4-color BWRY TLSR8258 tags)

## Gallery

![](./assets/c4df3ed3_2610351797449800635.jpg)
![](./assets/e7c3cdfb_3205021798840181373.jpg)
![](./assets/87862088_4297611797352076142.jpg)
![](./assets/90c62758_4780051797428165383.jpg)
![](./assets/fe3be8e4_4792831797253116183.jpg)
![](./assets/4f118519_5030321797252230606.jpg)
![](./assets/a4ee99c2_5718461797351660008.jpg)
![](./assets/1208dbdf_6114881797428381710.jpg)
![](./assets/5a20ddde_6146391797779874603.jpg)
![](./assets/ba067037_6168861797272234254.jpg)
![](./assets/fe9fd82e_6456091797272121134.png)
![](./assets/5a3573bd_6958801797779621786.jpg)
![](./assets/5311b1b4_8767021797449815041.jpg)
![](./assets/6bb23ca3_8768471797252854097.jpg)
![](./assets/9311ab99_8778911797948482358.png)


## Project Logs

- [Native Zigbee2MQTT Support Merged (#14205) + Polaris Pro 230SQ-N (4-Color BWRY)](logs/001-native-zigbee2mqtt-support-merged-14205-polaris-pro-230sq-n-.md)
- [Adding 4-Color BWRY Support for Hanshow Polaris Pro 230SQ-N (HSEL3_02_30M_35)](logs/002-adding-4-color-bwry-support-for-hanshow-polaris-pro-230sq-n-.md)
- [Cracking the Hybrid Stellar-MFN@-E31A (HS_EL5102_1FM_60_00): Adding 212x104 Freezer Tag Support](logs/003-cracking-the-hybrid-stellar-mfn--e31a-hs_el5102_1fm_60_00-ad.md)
- [Solderless Flashing: 3D-Printed Pogo-Pin Jig for Hanshow 2.13" ESLs](logs/004-solderless-flashing-3d-printed-pogo-pin-jig-for-hanshow-2-13.md)