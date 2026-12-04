[← Все проекты](../../index.md)

# badge437

![badge437](./assets/0c8edb3a_7850131796132824154.jpg)

- **Original URL**: https://hackaday.io/project/207488-badge437
- **Summary**: Custom BLE firmware & Web Bluetooth PWA for a 4.37" BWRY e-ink tag Hanshow Nebular Pro 437QN: 24 slides, 8 colors, NFC tap, OpenDisplay, OTA
- **Tags**: `hardware`, `ongoing project`, `e-paper`, `e-ink`, `electronic-shelf-label`, `Esl`, `tlsr8258`, `telink`, `web-bluetooth`, `Pwa`, `ble`, `nfc`, `ota`, `slideshow`, `badge`, `opendisplay`, `openepaperlink`, `firmware`, `hanshow`, `reverse-engineering`, `HS9118`

## Links

- [GitHub Repository (binaries, guides, tools)](https://github.com/steanlab/badge437)
- [Live Control Console (Chrome / Edge) with PWA](https://steanlab.github.io/badge437/)
- [RP2040 SWire Programmer Bridge](https://github.com/gerard780/hanshow-rp2040-programmer)
- [Sibling 9.7" Project (frame970)](https://github.com/steanlab/frame970)
- [Sibling 1.54" Project (badge154)](https://github.com/steanlab/badge154)

**Разделы**: [Инструкции по сборке](instructions.md) | [Компоненты (BOM)](bom.md) | [Файлы и медиа](files.md)

## Details

badge437 turns a discarded 4.37-inch four-color electronic shelf label Hanshow Nebular Pro 437Q-N (480×176 pixels, Telink TLSR8258) into a wireless picture frame and e-paper badge controlled straight from Chrome or Edge over Web Bluetooth—no vendor gateway or app store needed.
The custom firmware stores up to 24 compressed slides in flash, supports 4-color and 8-color dithering from an installable offline PWA control page, cycles slides on a timer or on an NFC phone tap, supports OpenDisplay direct writes, and handles Bluetooth OTA updates with automatic trial-and-rollback protection.
Stage 1 requires a one-time wired flash using an RP2040 programmer bridge (backing up the tag's factory flash first); after that, every picture, setting, and firmware update runs wirelessly over Bluetooth. Released binaries, web console, tools, and documentation are free for personal, non-commercial use (source code for the firmware remains closed).

## Gallery

![](./assets/bfb46b5e_7359441796133034713.jpg)
![](./assets/07dcb5a0_275721796133251812.jpg)
![](./assets/b2ed10c6_412501796132998806.jpg)
![](./assets/46f072e1_7850131796132824154.jpg)
![](./assets/08b71a13_5384161796133087957.jpg)
![](./assets/503c904d_6131881796133206910.jpg)


## Project Logs

- [Background & Story (from Reddit)](logs/001-background-story-from-reddit.md)