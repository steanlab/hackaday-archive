[← Все проекты](../../index.md)

# pin16

![pin16](./assets/ae740161_7757581795640253505.jpg)

- **Original URL**: https://hackaday.io/project/207441-pin16
- **Summary**: Custom Bluetooth firmware for Solum EL016Fxxxx/EL022Fxxxx e-paper tags: PWA, NFC control, optional OpenDisplay mode, BTHome beacon

**Разделы**: [Файлы и медиа](files.md)

## Details

Solum Newton e-paper tags (EL016F\*,EL022F\*) use a SL EFR32BG22 (Cortex-M33) with debug-protected factory firmware, and an SWD unlock wipes it for good. The only way to somewhat revive a dead tag is OpenEPaperLink, with an AP (ESP32-S3+C6) on IEEE 802.15.4 (Thread). I tried that: slow updates, one picture in memory, dropped connections.
So I wrote my own firmware. A tag becomes standalone: a picture frame waking on an NFC tap, or a slideshow of about 30 slides, with an optional OpenDisplay mode and an optional BTHome v2 beacon.
Everything runs from a web page in Chrome over Web Bluetooth, no app and no account, installable as a PWA. Images sit in flash, raw or LZ4-compressed, with a thumbnail read back, and a built-in converter maps any photo to the panel's four colors, with crop, zoom, rotation, color correction, and a choice of dithering.
The first flash needs an SWD programmer, later updates travel over Bluetooth, gated behind a required NFC tap so no one nearby can reflash 