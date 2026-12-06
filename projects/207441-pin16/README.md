[← Все проекты](../../index.md)

# pin16

![pin16](./assets/ae740161_7757581795640253505.jpg)

- **Original URL**: https://hackaday.io/project/207441-pin16
- **Summary**: Custom Bluetooth firmware for Solum EL016Fxxxx/EL022Fxxxx e-paper tags: PWA, NFC control, optional OpenDisplay mode, BTHome beacon
- **Tags**: `ongoing project`, `hardware`, `e-paper`, `e-ink`, `efr32bg22`, `silicon-labs`, `SOLUM`, `electronic-shelf-label`, `firmware`, `Solum EL016F5W4C`, `Solum EL022F5C4C`, `Solum EL016F6W4A`, `cortex-m33`, `bluetooth`, `nfc`, `OPEN DISPLAY`, `BTHOME`

## Links

- [pin16 main repo](https://github.com/steanlab/pin16)
- [pin16 demo (video)](https://vimeo.com/manage/videos/1247684695)
- [Reddit Discussion (r/eink)](https://www.reddit.com/r/eink/comments/1xylm41/i_got_a_solum_el016_shelf_tag_was_not_happy_with/)
- [Hackaday.io post about pin16](https://hackaday.com/2026/11/20/e-paper-price-tags-become-picture-frames/)
- [Live Control Console (Chrome / Edge) with PWA](https://steanlab.github.io/pin16/)

**Разделы**: [Инструкции по сборке](instructions.md) | [Файлы и медиа](files.md)

## Details

Solum Newton e-paper tags (EL016F\*,EL022F\*) use a SL EFR32BG22 (Cortex-M33) with debug-protected factory firmware, and an SWD unlock wipes it for good. The only way to somewhat revive a dead tag is OpenEPaperLink, with an AP (ESP32-S3+C6) on IEEE 802.15.4 (Thread). I tried that: slow updates, one picture in memory, dropped connections.
So I wrote my own firmware. A tag becomes standalone: a picture frame waking on an NFC tap, or a slideshow of about 30 slides, with an optional OpenDisplay mode and an optional BTHome v2 beacon.
Everything runs from a web page in Chrome over Web Bluetooth, no app and no account, installable as a PWA. Images sit in flash, raw or LZ4-compressed, with a thumbnail read back, and a built-in converter maps any photo to the panel's four colors, with crop, zoom, rotation, color correction, and a choice of dithering.
The first flash needs an SWD programmer, later updates travel over Bluetooth, gated behind a required NFC tap so no one nearby can reflash

## Gallery

![](./assets/95d81a97_8921241795640474160.jpg)
![](./assets/c5b9c4c6_2714871796044603616.jpg)
![](./assets/72228d6f_6171761795640533734.jpg)
![](./assets/d3fc37cf_7757581795640253505.jpg)
![](./assets/37cd3416_5601781795640317682.jpg)
![](./assets/5ed6e6f0_7945531795640260548.jpg)
![](./assets/bfcdcf87_4423291795640365587.jpg)
