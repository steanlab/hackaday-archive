[← Все проекты](../../index.md)

# badge437

![badge437](./assets/0c8edb3a_7850131796132824154.jpg)

- **Original URL**: https://hackaday.io/project/207488-badge437
- **Summary**: Custom BLE firmware & Web Bluetooth PWA for a 4.37" BWRY e-ink tag Hanshow Nebular Pro 437QN: 24 slides, 8 colors, NFC tap, OpenDisplay, OTA

**Разделы**: [Компоненты (BOM)](bom.md) | [Файлы и медиа](files.md)

## Details

badge437 turns a discarded 4.37-inch four-color electronic shelf label Hanshow Nebular Pro 437Q-N (480×176 pixels, Telink TLSR8258) into a wireless picture frame and e-paper badge controlled straight from Chrome or Edge over Web Bluetooth—no vendor gateway or app store needed.
The custom firmware stores up to 24 compressed slides in flash, supports 4-color and 8-color dithering from an installable offline PWA control page, cycles slides on a timer or on an NFC phone tap, supports OpenDisplay direct writes, and handles Bluetooth OTA updates with automatic trial-and-rollback protection.
Stage 1 requires a one-time wired flash using an RP2040 programmer bridge (backing up the tag's factory flash first); after that, every picture, setting, and firmware update runs wirelessly over Bluetooth. Released binaries, web console, tools, and documentation are free for personal, non-commercial use (source code for the firmware remains closed).