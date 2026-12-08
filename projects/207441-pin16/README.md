[← Все проекты](../../index.md)

# pin16

![pin16](./assets/d3fc37cf_7757581795640253505.jpg)

- **Original URL**: https://hackaday.io/project/207441-pin16
- **Summary**: Solum Newton e-paper tags (EL016F*,EL022F*) use a SL EFR32BG22 (Cortex-M33) with debug-protected factory firmware, and an SWD unlock wipes it for good. The only way to somewhat revive a dead tag is OpenEPaperLink, with an AP (ESP32-S3+C6) on IEEE 802.15.4 (Thread). I tried that: slow updates, one picture in memory, dropped connections. So I wrote my own firmware. A tag becomes standalone: a picture frame waking on an NFC tap, or a slideshow of about 30 slides, with an optional OpenDisplay mode and an optional BTHome v2 beacon. Everything runs from a web page in Chrome over Web Bluetooth, no app and no account, installable as a PWA. Images sit in flash, raw or LZ4-compressed, with a thumbnail read back, and a built-in converter maps any photo to the panel's four colors, with crop, zoom, rotation, color correction, and a choice of dithering. The first flash needs an SWD programmer, later updates travel over Bluetooth, gated behind a required NFC tap so no one nearby can reflash
- **Tags**: `ongoing project`, `hardware`, `e-paper`, `e-ink`, `efr32bg22`, `silicon-labs`, `SOLUM`, `electronic-shelf-label`, `firmware`, `Solum EL016F5W4C`, `Solum EL022F5C4C`, `Solum EL016F6W4A`, `cortex-m33`, `bluetooth`, `nfc`, `OPEN DISPLAY`, `BTHOME`

## Links

- [pin16 main repo](https://github.com/steanlab/pin16)
- [pin16 demo (video)](https://vimeo.com/manage/videos/1247684695)
- [Reddit Discussion (r/eink)](https://www.reddit.com/r/eink/comments/1xylm41/i_got_a_solum_el016_shelf_tag_was_not_happy_with/)
- [Hackaday.io post about pin16](https://hackaday.com/2026/11/20/e-paper-price-tags-become-picture-frames/)
- [Live Control Console (Chrome / Edge) with PWA](https://steanlab.github.io/pin16/)

**Разделы**: [Инструкции по сборке](instructions.md) | [Файлы и медиа](files.md)

## Details

# Project Details

For [pin16](https://hackaday.io/project/207441)

Custom Bluetooth firmware for Solum EL016Fxxxx/EL022Fxxxx e-paper tags: PWA, NFC control, optional OpenDisplay mode, BTHome beacon

[Siarhei Besarab](https://hackaday.io/steanlab)

I turned a Solum 1.6-inch e-paper price tag into a Bluetooth photo badge with firmware of my own: slides upload from a web page, a coin cell keeps it alive, and the original radio protocol is gone.

**Why e-paper, and why price tags**

I like cheap, low-energy things, they fit my ecological view of technology. E-ink is wonderful in that sense. Because it is bistable, it needs power only to change the picture, so a display becomes a small glass photograph that you can swap whenever you want. The best platform for that idea is the electronic shelf label. These tags are built to run for as long as possible on a small battery and to waste nothing. So whenever I see new ones at an auction, I buy a few and study them.

Though to be fair, sometimes you can even find these awesome little gadgets just lying around on the street, in the trash...

![](./assets/c5b9c4c6_2714871796044603616.jpg)


---

This one is a miniature 200x200 pixel tag with a four-colour panel (black, white, yellow, red).

**The tag**

The tag is a Solum EL016 (variants EL016F5W4C and EL016F6W4A) with a 1.6-inch, 200x200 pixel BWRY panel. A second tag from the same family, the EL022F5C4C with a 2.2-inch panel of 160x296 pixels, uses the same processor and the same pins, and the firmware supports it too. Inside:

* Processor: Silicon Labs EFR32BG22C224F512IM40, an Arm Cortex-M33, 512 KB flash and 32 KB RAM.
* External flash: Fudan Micro, 512 KB (4 Mbit, JEDEC ID A1 28 13), on its own SPI bus. This is where the slides live
* Clock: a single 38.4 MHz crystal
* NFC: a 3ALogics TNB132M chip, an NFC Type 3 tag with an I2C side and a field-detect pin, so the processor knows when a phone touches the tag
* Power: one CR2450 coin cell
* Other: an RGB LED, and two buttons on some variants. The tag exposes an SWD interface, so it can be programmed with a probe

**A locked chip and a detour through OpenEPaperLink**

The BG22 is debug-locked from the factory. Unlocking it is possible over SWD, but it erases the original flash. Only the user-data page survives, and that is enough: it still holds the panel type and resolution, so my firmware reads it at start-up and picks the right panel profile. So the stock firmware is gone, and the first thing I tried was OpenEPaperLink (OEPL). To talk to the tag I even built an access point from an ESP32-S3 and an ESP32-C6, because the tag uses Thread (802.15.4) by default.

I did not like it. The response time was never the same and depended on the weather. And OEPL could do only what it was designed for: send one picture, plus small things such as the date or the access-point data. I wanted a tag that holds many pictures and changes them by itself, without a base station. So I decided to write my own firmware, and I had the developer tools for it.

**Tools**

* Silicon Labs Gecko SDK 4.4.1 with the SLC command-line configurator and the Arm GNU toolchain (arm-none-eabi-gcc).
* Simplicity Commander to build the firmware images (S37 files and the GBL files used for over-the-air updates).
* GitHub Actions with a Docker build image. I work only through the GitHub web interface, so every build runs in CI and I read the logs there.
* An SWD probe, pyOCD and gdb-multiarch on a ThinkPad x220 for flashing. After the first install the firmware updates itself over Bluetooth.
* An ESP32-S3 and an ESP32-C6 as the OEPL access point in the first experiment.
* gcc with AddressSanitizer and UndefinedBehaviorSanitizer for host tests of the firmware modules: slot storage, compression, settings, the panel driver, update logic.

**The first firmware: a standalone slideshow**

My first version was deliberately simple. It was a fork of the OEPL tag firmware, branch slideshow, with the radio and everything not needed removed. The tag worked alone, with no base station:

* The slides were converted on the PC and went into the firmware image, so every new set of pictures meant flashing the tag over SWD.
* The slide changed on a timer (120 minutes in my final settings). A title slide stayed for 15 seconds after power-up.
* The LED blinked a different colour at each change. A tap of the phone on the NFC chip showed the next slide, which matters because some tags have no buttons.
* A low battery was signalled only at the critical level: a series of red flashes every 10 minutes, and the last slide stayed on the screen.
* The first pictures were black and white. Serpentine Floyd-Steinberg dithering gave the best result on my test engravings and photos; ordered dithering was second and a hard threshold was too contrasty.
* The OEPL drawing engine produced white screens between slides, so I bypassed it and wrote the panel drawing directly. The measured panel palette also made colours too red, so I went back to the nominal palette.

It worked, but changing a picture meant a probe, a laptop and a rebuild. That led to the next step. What the firmware does now...

The current firmware (pin16) is entirely my own code, none of the OEPL code is left. You open a web page in Chrome on a phone or a computer, connect to the tag over Bluetooth LE, and manage it from there.

* **Many slides, no cable.** Pictures are uploaded over Bluetooth into 32 slots in the external flash, stored raw or LZ4-compressed. The page shows a thumbnail of each slot, read back from the tag.
* **A picture converter in the browser.** Any image becomes four panel colours, with fit, crop or stretch, rotation, drag and zoom, brightness, contrast, saturation, sharpening, and Floyd-Steinberg, Atkinson or ordered dithering with a palette matched to the panel.
* **Slideshow on the tag.** The interval runs from 1 minute to 18 hours, in order or random, with a choice of which slots take part. A periodic full clean of the panel against ghost images can be set.
* **NFC.** A tap of the phone opens the Bluetooth connection window and can also show the next slide. The tag stays connectable only for a short window after power-up or a tap, which saves the battery. The page can read and rewrite the link stored in the tag's NFC chip.
* **Firmware updates over Bluetooth.** An update file is checked by the tag and installed through the Gecko bootloader. A touch of the phone on the tag is required first, so a stranger in radio range cannot reflash it.
* **LED signals and a locator.** Status colours, and scenario patterns to find the tag in the dark (locator, heartbeat, SOS, rainbow, breathing) with time limits per pattern.
* **Optional BTHome beacon.** Battery, temperature and other values for Home Assistant, off by default.
* **Housekeeping.** Boot splash with the firmware version, battery percentage and a low-battery warning, the lowest voltage seen under load, watchdog, a unique chip ID, firmware test pictures and a panel clean cycle.
* **Two panels.** The 200x200 EL016 and the 160x296 EL022 are detected from the factory data.
* **OpenDisplay subset.** A part of the OpenDisplay protocol is implemented for direct picture writes.

## Hardware notes

The pin map below is the same on the three tags I opened, found with the diagnostic build.

| Function | Pins |
| --- | --- |
| Panel SPI (USART1) | SCK PA4, MOSI PA3 |
| Panel control | CS PB0, DC PA6, RST PA7, BUSY PA8 (low = busy), EN PA0 |
| External flash SPI (USART0) | SCK PC2, MOSI PC1, MISO PC0, CS PC3 |
| NFC chip (I2C0) | SDA PD3, SCL PD1, power PD0, field detect PD2 |
| Buttons (active low) | PB1, PA5 |
| RGB LED (active low) | red PC5, green PC6, blue PC7 |
| Debug UART | TX PB2, RX PB3 |

The panel data pin PA3 is also the SWO pin. The user-data page that survives the unlock holds the controller type, the resolution and the tag type; for the EL016 the controller byte is 0x1D and the resolution is 200x200.

**Status and links**

The firmware runs on my EL016 tags and on the EL022, the control page, over-the-air updates and NFC link rewriting are tested on real tags. A factory tag needs a one-time SWD unlock first, and that erases the original firmware for good, so there is no way back to stock.

If you have a similar tag with a different panel, flash the diagnostic build and send me its hardware card, it is exactly how the second panel was added.

## Gallery

![](./assets/c5b9c4c6_2714871796044603616.jpg)
![](./assets/bfcdcf87_4423291795640365587.jpg)
![](./assets/37cd3416_5601781795640317682.jpg)
![](./assets/72228d6f_6171761795640533734.jpg)
![](./assets/d3fc37cf_7757581795640253505.jpg)
![](./assets/5ed6e6f0_7945531795640260548.jpg)
![](./assets/95d81a97_8921241795640474160.jpg)
