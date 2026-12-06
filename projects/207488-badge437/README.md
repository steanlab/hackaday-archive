[← Все проекты](../../index.md)

# badge437

![badge437](./assets/0c8edb3a_7850131796132824154.jpg)

- **Original URL**: https://hackaday.io/project/207488-badge437
- **Summary**: badge437 turns a discarded 4.37-inch four-color electronic shelf label Hanshow Nebular Pro 437Q-N (480×176 pixels, Telink TLSR8258) into a wireless picture frame and e-paper badge controlled straight from Chrome or Edge over Web Bluetooth—no vendor gateway or app store needed. The custom firmware stores up to 24 compressed slides in flash, supports 4-color and 8-color dithering from an installable offline PWA control page, cycles slides on a timer or on an NFC phone tap, supports OpenDisplay direct writes, and handles Bluetooth OTA updates with automatic trial-and-rollback protection. Stage 1 requires a one-time wired flash using an RP2040 programmer bridge (backing up the tag's factory flash first); after that, every picture, setting, and firmware update runs wirelessly over Bluetooth. Released binaries, web console, tools, and documentation are free for personal, non-commercial use (source code for the firmware remains closed).
- **Tags**: `hardware`, `ongoing project`, `e-paper`, `e-ink`, `electronic-shelf-label`, `Esl`, `tlsr8258`, `telink`, `web-bluetooth`, `Pwa`, `ble`, `nfc`, `ota`, `slideshow`, `badge`, `opendisplay`, `openepaperlink`, `firmware`, `hanshow`, `reverse-engineering`, `HS9118`

## Links

- [GitHub Repository (binaries, guides, tools)](https://github.com/steanlab/badge437)
- [Live Control Console (Chrome / Edge) with PWA](https://steanlab.github.io/badge437/)
- [RP2040 SWire Programmer Bridge](https://github.com/gerard780/hanshow-rp2040-programmer)
- [Sibling 9.7" Project (frame970)](https://github.com/steanlab/frame970)
- [Sibling 1.54" Project (badge154)](https://github.com/steanlab/badge154)

**Разделы**: [Инструкции по сборке](instructions.md) | [Компоненты (BOM)](bom.md) | [Файлы и медиа](files.md)

## Details

# Project Details

For [badge437](https://hackaday.io/project/207488)

Custom BLE firmware & Web Bluetooth PWA for a 4.37" BWRY e-ink tag Hanshow Nebular Pro 437QN: 24 slides, 8 colors, NFC tap, OpenDisplay, OTA

[Siarhei Besarab](https://hackaday.io/steanlab)
•6 days ago

I turned a 4.37-inch retail electronic shelf label Hanshow Nebular Pro 437Q-N (480×176 pixels, Telink TLSR8258) into a standalone Bluetooth picture frame and wearable/desk badge—complete with an offline-capable Web Bluetooth PWA, 24 compressed flash slots, an 8-color dithering mode, NFC tap-to-advance, OpenDisplay compatibility, and self-recovering BLE OTA updates.

> Unofficial project: not affiliated with Hanshow, Telink, OpenDisplay, or OpenEPaperLink.

## How installation works (two stages)

Stock tags ship with factory firmware that cannot be updated over Bluetooth. Getting badge437 onto a tag happens in two stages:

• Stage 1 (once per tag): Wire a Raspberry Pi Pico (RP2040) SWire programmer bridge with one 1 kOhm resistor to the board's debug pads, back up the tag's full 512 KiB stock flash (mandatory—keep it safe!), and flash the binary.  
• Stage 2 (everything afterward): Disconnect the wires and forget the programmer. All image uploads, slideshow schedules, mode switches, and future firmware updates happen over Bluetooth straight from the browser at <https://steanlab.github.io/badge437/> (Chrome or Edge on Android or desktop).

## Inside the hardware

Display: 4.37-inch e-paper panel, 480×176 pixels (176×480 portrait scan), native black, white, dark red, and yellow (BWRY), full refresh in ~28 seconds

MCU & Radio: Telink TLSR8258 module (marked HS9118), 24 MHz, 512 KiB internal flash, Bluetooth Low Energy

NFC: Built-in Type 2 NFC chip with an edge-loop antenna around the PCB

Indicator: Dim onboard RGB LED for brief status flashes

Battery: 3.0 V 750 mAh pouch cell (CF332544)—treat as a non-rechargeable primary lithium cell and never charge it

Debug access: Six exposed programming pads on the MCU side (NRST, TX, RX, SWS, VCC, GND) plus labeled panel test pads on the connector side

## Features (Release 0.9k)

Up to 24 flash slides: Pictures are converted in the browser (fit, crop, rotate, brightness/contrast, Floyd-Steinberg, Atkinson, ordered Bayer, or no dithering) and automatically packed with the smallest format (raw, LZ4, or line-XOR + LZ4). Flat graphics shrink to a few hundred bytes; dithered photos average ~90% of the raw 21 KB frame.

4 or 8 colors: Beyond the 4 native BWRY colors, the web console's 8-color mode adds orange, ochre, gray, and dark gray for noticeably smoother photographs.

Smart slideshow: Runs from 1 minute to 18 hours in sequential or random order, with optional periodic panel clean-ups (white, or black then white). If the next slide matches the CRC of what is already on screen, the tag skips the redundant refresh.

Two operating modes:  
  – Standalone (default): Deep sleep between slides to save battery. Bluetooth opens only for a 120-second window after power-up, a 60-second window after an NFC tap, and automatically disconnects after 5 minutes of inactivity.  
  – OpenDisplay: Stays advertising and connectable continuously for direct image writes from Home Assistant or the OpenDisplay Toolbox.

NFC tap & readable status: Tapping the tag with a phone wakes it from deep sleep, advances to the next slide, and opens the BLE window. The tag also updates an NDEF text record readable by any phone with the firmware version, last panel temperature, slide count, and free flash.

Boot splash: Displays BADGE437 PROJECT and the firmware version on power-up or reset (can be toggled off).

Bluetooth OTA with automatic rollback: New firmware uploads into the inactive flash image slot, verifies its header and CRC, and boots into a 5-second trial. If an update fails to confirm itself three starts in a row, the tag automatically restores the previous firmware.

Flash safety: Firmware strictly protects the tag's factory panel data, factory record, and radio calibration sectors, and restores the chip's flash block protection after every write.

Installable PWA: The control page supports English and Russian, caches thumbnails locally by slot CRC, includes a 6-step first-start wizard, and works offline after the first load.

## Honest limits

• Current consumption and battery voltage sensing (v=0) are not yet calibrated/measured on hardware.  
• No BLE or OTA authentication: in standalone mode, anyone nearby can connect during the brief wake window after a tap or power-up.

Related projects in the same series: [frame970 (9.7-inch tag)](https://github.com/steanlab/frame970) and [badge154 (1.54-inch tag)](https://github.com/steanlab/badge154).

## Gallery

![](./assets/08b71a13_5384161796133087957.jpg)
![](./assets/46f072e1_7850131796132824154.jpg)
![](./assets/503c904d_6131881796133206910.jpg)
![](./assets/bfb46b5e_7359441796133034713.jpg)
![](./assets/07dcb5a0_275721796133251812.jpg)
![](./assets/b2ed10c6_412501796132998806.jpg)


## Project Logs

- [Background & Story (from Reddit)](logs/001-background-story-from-reddit.md)