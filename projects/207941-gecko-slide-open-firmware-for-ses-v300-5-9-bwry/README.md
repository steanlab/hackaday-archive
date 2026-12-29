[← Все проекты](../../index.md)

# Gecko Slide: Open Firmware for SES V300 5.9" BWRY

![Gecko Slide: Open Firmware for SES V300 5.9" BWRY](./assets/4e26e3b6_5533731798318219977.jpg)

- **Original URL**: https://hackaday.io/project/207941-gecko-slide-open-firmware-for-ses-v300-59-bwry
- **Summary**: Gecko Slide (formerly SESoid) turns the SES-imagotag V300 (GU510, EDG3-0590A) 5.9-inch 4-color e-paper shelf label into a standalone slideshow frame controlled via Web Bluetooth with no gateway or cloud. The board packs an EFR32FG22 (Flex Gecko Series 2) Cortex-M33 MCU at 38.4 MHz (256 KB flash, 32 KB RAM), HFXO and 32.768 kHz LFXO crystals, a PDi 720x256 BWRY display (0x0D04), a Winbond 512 KiB SPI NOR flash (EF 40 13), and a GPIO-powered NXP NTAG I2C plus NFC chip on five parallel CR2450 cells. Factory tags unlock via SWD DCI. With no buttons or LEDs, NFC field-detect wakes the tag from EM2 sleep, opens BLE windows, and unlocks sensitive actions like fail-safe A/B OTA updates. A custom bare-metal BLE link layer runs directly on RAIL while a single-file PWA handles dot-gain dithering, streaming uploads, and NDEF writing.
- **Tags**: `hardware`, `ongoing project`, `e-paper`, `pervasive displays`, `epaper`, `Esl`, `electronic shelf label`, `SES Imagotag`, `SES`, `v300`, `vusion`, `efr32fg22`, `ble`, `WEB BLUETOOTH`, `nfc`, `ntag`, `Pwa`, `bwry`, `reverse engineering`, `hardware hacking`, `bootloader`, `ota`

## Links

- [GitHub Repository (Firmware, Bootloader, Tools)](https://github.com/steanlab/gecko-slide)
- [Gecko Slide Web Bluetooth Control Page (PWA)](https://steanlab.github.io/gecko-slide/)
- [Hardware Reverse Engineering Notes](https://github.com/steanlab/gecko-slide/blob/main/docs/HARDWARE.md)
- [Factory Tag Unlock Guide](https://github.com/steanlab/gecko-slide/blob/main/docs/FACTORY_TAG.md)
- [Gecko Slide on Hackster.io](https://www.hackster.io/steanlab/gecko-slide-open-firmware-for-ses-v300-5-9-bwry-82dd8f)

**Разделы**: [Инструкции по сборке](instructions.md) | [Компоненты (BOM)](bom.md) | [Файлы и медиа](files.md)

## Details

# Project Details

For [Gecko Slide: Open Firmware for SES V300 5.9" BWRY](https://hackaday.io/project/207941)

Turn the SES-imagotag V300 5.9" 4-color e-paper ESL into a standalone BLE slideshow frame controlled from your browser.

[Siarhei Besarab](https://hackaday.io/steanlab)

BACKSTORY AND MOTIVATION

This project began when a reader sent me a discarded SES-imagotag V300 5.9-inch label (GU510, EDG3-0590A) to experiment with. After prying open the enclosure and spotting the Silicon Labs EFR32FG22 SoC, the obvious path seemed to be OpenEPaperLink (OEPL), which already supports EFR32xG22-based Solum labels. Following the standard workflow, I unlocked the chip via the Silicon Labs Debug Challenge Interface (DCI), extracted the USERDATA calibration page, photographed the PCB, mapped the SWD test points, and opened Issue #45 on OpenEPaperLink/Tag\_FW\_EFR32xG22 to share the hardware data.

Within roughly an hour, the issue was closed as NOT\_PLANNED by maintainer Aaron Christophel (@atc1441) with a single line: "Hey This Manufacturer is not supported." As public records and community threads note, Christophel works as an Embedded Systems engineer at VusionGroup (formerly SES-imagotag) and explicitly excludes SES-imagotag hardware from OEPL while supporting competing ESL brands like Solum and Hanshow. Rather than shelving the hardware, I decided to write completely independent open-source firmware from scratch under the name Gecko Slide with plans to expand support to smaller models such as the 1.6-inch BWRY-GU140 and CR-BWR-GU410.

WHY THIS TAG HAD NO NATIVE OPEN FIRMWARE

While older 3-color 5.9-inch VUSION BWR tags (GU110, EDG2-0590-A, EDG3-0590-A) have been adapted by hobbyists, almost all existing projects cut out or bypass the stock board and drive the bare glass from an external ESP32. For this specific 4-color V300 5.9-inch BWRY GU510 revision (board EDG3-0590A / RFRTX035B), the only other public project found online (thmgpl/imagotag-v300-esp32) also drives the display from an external ESP32, while related EFR32FG22 reverse engineering on Vusion BWRY hardware (such as TenOfNine's work on the 7.4-inch RFRTx026D and hacking-imagotags on the 2.1-inch HRD3-0210-A) has not yet produced standalone end-user firmware for the 5.9-inch GU510.

At the same time, owners of surplus BWRY shelf labels run into four practical walls: proprietary Vusion wireless protocols tied to cloud AP gateways, undocumented 4-color panel controllers where wrong OTP or DC/DC sequences can permanently damage the glass, muddy dark dithering caused by severe black-ink dot gain, and locked EFR32FG22 SWD ports that refuse standard debuggers.

WHAT GECKO SLIDE SOLVES

No gateway, cloud, or ESP32 bridge: a single-file Web Bluetooth PWA in Chrome or Bluefy converts images and manages the tag directly from a phone or PC.

Native EFR32FG22 bare-metal BLE: instead of a heavy vendor stack, a custom BLE Link Layer runs directly on Silicon Labs RAIL, predicting SN/NESN headers to meet the 150 us T\_IFS window and slicing slow flash, NFC, and 720-line panel SPI transfers into free radio gaps.

Safe PDi 0x0D04 BWRY driving with zero RAM framebuffer: the firmware reads the panel's 112-byte factory OTP, checks its internal 0x40 temperature sensor, streams 46,080-byte frames line by line out of 32 KB RAM, enforces the mandatory DC/DC shutdown sequence even on errors, and runs multi-step cleaning cycles to fight ghosting.

Dot-gain color calibration: calibration checkerboard measurements revealed about 31 percent reflectance at 50 percent white coverage, which the PWA compensates in CIE Lab space using measured panel RGB values.

Zero-button NFC UX and fail-safe OTA: with no physical buttons or LEDs, the GPIO-switched NTAG I2C plus field-detect line wakes the tag from EM2 sleep, opens timed BLE windows, and gates sensitive commands (including a 16 KiB A/B swap OTA bootloader with automatic watchdog rollback).

HONEST TRADE-OFFS AND LIMITATIONS

Gecko Slide is designed as an autonomous picture frame and slideshow rather than a Home Assistant dashboard node, because the tag shuts down its radio outside BLE windows and requires an NFC tap to wake. First-time installation still requires opening the glued/clipped case, soldering SWD wires, and erasing the factory firmware permanently via DCI (UserData and external flash survive). Because the bare-metal BLE link uses ATT MTU 23 and the 4-color electrophoretic waveform is inherently slow, frame uploads take longer than BLE 5 DLE devices and every screen refresh takes roughly 30 s with no partial update mode. Finally, the current panel driver specifically targets the PDi 0x0D04 controller (now Vusion Taiwan / Pervasive Displays BWRY Medium) found on EDG3-0590A / RFRTX035B boards.

HARDWARE ARCHITECTURE AND PINOUT

The SES-imagotag V300 (model GU510, PCB marking EDG3-0590A) is built around a Silicon Labs EFR32FG22C121F256GM40 Cortex-M33 microcontroller running at 38.4 MHz with 256 KB internal flash and 32 KB RAM (pyOCD target efr32fg22c121f256gm40). The board has no LEDs and no physical buttons. Five CR2450 coin cells sit in parallel directly on the MCU rail (AVDD).

![](./assets/8a8a48da_9637081798299592278.jpg)

All peripheral pins were mapped and verified on real hardware. The external SPI NOR flash connects to PA5 for CS, PA0 for CLK, PB0 for MOSI, and PA4 for MISO. The e-paper panel connects to PC0 for bidirectional 3-wire SDA, PC1 for SCLK, PC2 for CS, PC3 for DC, PC4 for RST, PC6 for power ON/OFF (active low turns the panel supply on), and PA7 for BUSY (low while busy, rising high when ready). The NFC chip connects to PC5 for GPIO-switched VCC (high turns the chip on), PD2 for SDA, PD3 for SCL, and PA8 for the open-drain FD field-detect line (pulled low when an RF field is present, requiring an MCU pull-up). SWD debug pads sit on PA1, PA2, and PA3.

CLOCKS, POWER, AND RF SECTION

The radio and core use an external 38.4 MHz HFXO crystal with factory calibration values stored in DEVINFO->MODXOCAL. A second 32.768 kHz LFXO crystal is populated on the board and verified on hardware, starting in about 1.05 s and oscillating at 32,769.09 Hz (+33 ppm relative to HFXO). The internal 1 kHz ULFRCO clocks the 8.2 s watchdog (WDOG0).

![](./assets/7fc719cf_965021798299653784.jpg)

Battery voltage is read through IADC0 on the AVDD/4 input against the internal 1.21 V reference at 12-bit resolution (averaged over 8 samples, roughly 2 percent accuracy without calibration), sampled only while the e-paper panel is idle to avoid peak current sag. Warning and critical thresholds default to 2.70 V and 2.50 V with 40 mV hysteresis, automatically pausing scheduled slide changes and cleaning cycles at critical voltage. Die temperature is readable in 0.25 K steps from EMU->TEMP.

On the PCB, the 2.4 GHz RF pin feeds a printed inverted-F trace antenna at the left short edge outside the ground plane through a 0402 matching network (with some unpopulated pads), an unidentified blue SMD part, and a dark-green package marked RFRT x035B (imagotag, Graz). RAIL reports actual TX power up to +6 dBm.

BARE-METAL BLE LINK LAYER AND ZERO-BUTTON SECURITY

Instead of a vendor Bluetooth stack, Gecko Slide implements a custom BLE peripheral Link Layer directly on Silicon Labs RAIL with a minimal L2CAP/ATT server (MTU 23). To meet the 150 us T\_IFS turnaround in hardware, the firmware predicts SN and NESN headers before the master packet ends and tunes rxToTx dynamically from measured turnaround gaps. All slow bit-banged SPI and I2C tasks (flash erase and program, 720-line panel streaming, NFC reads and writes) are sliced into free intervals between BLE connection events so uploads and refreshes never break the radio link.

Because there are no physical buttons, the NFC chip acts as the sole physical trigger. Outside timed access windows (180 s after boot, 90 s after an NFC tap, 30 s after disconnect), the radio stays completely silent and the MCU can enter EM2 deep sleep, waking on a falling edge of PA8. Each tag derives a unique static random BLE address and Gecko-XXXX name from DEVINFO->EUI64 mixed with an 8-byte per-tag random secret so the advertising address never leaks the hardware UID. Sensitive commands (reboot, erase all slides, OTA update, NFC unlock) require a fresh NFC tap within the preceding 60 s.

FAIL-SAFE A/B OTA BOOTLOADER AND INTERNAL FLASH MAP

To fit fail-safe wireless updates into 256 KB internal flash without external staging, a 16 KiB bootloader at 0x00000 manages power-fail-safe page-by-page swaps between two 112 KiB application slots via an 8 KiB scratch page.

Internal flash layout:

0x00000 to 0x03FFF (16 KiB): OTA bootloader  
0x04000 to 0x05FFF (8 KiB): OTA metadata page (monotonic 64-bit swap, trial-boot, confirm, and rollback flags)  
0x06000 to 0x21FFF (112 KiB): Slot A (active firmware)  
0x22000 to 0x3DFFF (112 KiB): Slot B (OTA staging and rollback backup)  
0x3E000 to 0x3FFFF (8 KiB): Swap scratch page

When a new image is staged and CRC-verified in Slot B, the bootloader swaps Slot A and Slot B page by page and arms an 8.2 s trial watchdog. If the new firmware fails to confirm healthy execution within 5 s, the next reset automatically restores the previous version from Slot B.

E-PAPER PANEL PROTOCOL (PDi 0x0D04) AND ZERO-RAM STREAMING

The 5.9-inch PDi BWRY Medium panel has 720x256 pixels at 2 bits per pixel (00 black, 01 white, 10 yellow, 11 red), making a raw frame 46,080 bytes organized as 720 lines of 64 bytes along the long axis (high bits first).

[🎬 Watch video on Vimeo (https://vimeo.com/1247976485)](https://vimeo.com/1247976485)

Because 46 KB exceeds the 32 KB MCU RAM, frames are never buffered whole in memory. Both the column-packed boot splash and external flash slides are streamed line by line with optional on-the-fly 180-degree rotation and live CRC-32 verification. Bit-banged 3-wire SPI Mode 0 works reliably from 2 us to 200 us per half-clock period, with PC0 switched to input and sampled after the rising edge of PC1 during reads.

![](./assets/d0ce57fe_9235581798299997430.jpg)

A complete screen update takes about 30 s, including about 19 s for the refresh itself. After pulling PC6 low and pulsing RST (PC4), command 0x70 reads the 16-bit controller ID 0x0D04. Next, 112 bytes of factory OTP configuration are fetched by sending command 0x90 followed by 0xA2 with parameter bytes 00 15 00 00 E0, waiting for BUSY high, sending 0x92, discarding one dummy byte, and reading 112 bytes where byte 0 must equal 0xA5. After another reset, the panel internal temperature sensor can be read via command 0x40 (returning 0x1800 at 24 C, whole degrees in the high byte) and handed to waveform selection via command 0xE6 (falling back to EMU->TEMP if implausible), followed by 0xE0 0x02, 0xA5, and replaying the OTP slices into registers 0x01, 0x00, 0x61, 0x00 (PSR), 0x06, 0x03, 0xE7, 0x65, 0x30, 0x50, 0x60, 0xE3, 0xFF 0xA5, 0xEF, 0xDC through 0xDE, 0xE8, 0xDA, 0xFF 0xE3, and 0xE9 0x01.

The image frame is streamed under command 0x10 with CS held low, followed by 0x04 to start the DC/DC boost and 0x12 0x00 to trigger the refresh. A mandatory DC/DC shutdown sequence must run after every refresh (even if an error occurs): send 0x02 0x00, wait for BUSY high, send 0x00 with 07 2B 01, wait 400 ms, send 0xFF 0xA5, 0xEE with A0 1E, wait 4 ms, 0xEE with 00 00, wait 3 ms, and 0xFF 0xE3, wait 6 s, then pull SPI and control lines low for 200 ms before setting PC6 high. Calibration photos on an 8x8 Bayer checkerboard showed strong black-ink dot gain on adjacent white pixels (about 31 percent measured reflectance at 50 percent white coverage) and measured panel colors near RGB 24/20/19 (black), 231/231/231 (white), 231/164/30 (yellow), and 180/111/123 (red), which the PWA compensates before dithering.

![](./assets/4936e459_1117031798311025874.png)

EXTERNAL SPI NOR FLASH (WINBOND EF 40 13)

The 512 KiB (4 Mbit) Winbond SPI NOR flash boots in Deep Power-Down mode and returns 00 00 00 on JEDEC ID read 0x9F until command 0xAB (Release from Deep Power-Down) is sent with a 60 us wake delay. Standard 4 KiB sector erase (0x20, about 45 ms typical), 256-byte page program (0x02), read (0x03), WREN (0x06), and status registers (0x05, 0x35, 0x15) run between BLE radio events.

![](./assets/51650c8c_4113531798300264483.jpg)

The flash is partitioned into ten 48 KiB (0xC000) slide slots from 0x00000 to 0x77FFF with an SLD1 metadata page at slot offset 0xB400, a free 6-sector test area at 0x78000 to 0x7DFFF, and two alternating wear-leveled settings log sectors at 0x7E000 and 0x7F000 (16 entries of 256 bytes each with SES1 magic and CRC-32).

NFC CHIP (NXP NTAG I2C PLUS)

Over RF, phones detect the NFC chip as an ISO 14443-3A Type 2 tag (ATQA 0x0044, SAK 0x00, GET\_VERSION response 00 04 04 05 02 02 13 03, factory NDEF text "Dev: sttag.co").

![](./assets/1af70a69_3710921798299778875.jpg)

Because PC5 powers the chip, it draws zero standby current when turned off by the MCU. On the I2C bus (7-bit address 0x55, bit-banged open-drain at about 60 kHz), user NDEF memory begins at block 0x01 (up to 7 blocks or 112 bytes), dynamic lock bytes are in block 0x38 bytes 8 to 10, configuration is in 0x3A, and session registers sit in block 0xFE (register 6 is NS\_REG, exposing RF\_FIELD\_PRESENT on bit 0, EEPROM\_WR\_BUSY on bit 1, EEPROM\_WR\_ERR on bit 2, RF\_LOCKED on bit 5, and I2C\_LOCKED on bit 6).

During an EEPROM block write (about 4 ms), the chip stretches SCL, so the bit-banged master must wait for SCL to rise before proceeding and poll for ACK afterward. If EEPROM\_WR\_BUSY stalls or an RF field holds memory locked, power-cycling PC5 off for 200 ms resets the chip. Reading byte 0 of block 0x00 always returns 0x04, while writing block 0x00 alters the I2C slave address. Static lock bytes occupy block 0x00 bytes 10 and 11, followed by the Capability Container in bytes 12 to 15.

FACTORY DEBUG UNLOCK VIA DCI

Factory tags ship with standard SWD debug lock applied, so SWD probes report no Cortex-M33 cores. Access is still open through Silicon Labs Debug Challenge Interface on AP1 (0x01000000, IDR 0x54770002), using AP registers 0x04 (select) and 0x0C (data). Querying status with command 0xFE010000 on a factory unit returned status 0x20, family EFR32xG22, SE firmware 0x1020e, debug lock applied, device erase allowed, and authenticated unlock enabled.

Issuing DCI command 0x430F0000 followed by an nRESET pulse and a brief power cycle erases internal main flash (permanently removing the factory firmware) and clears the debug lock. UserData and the external SPI NOR flash are left untouched. Unlocking and flashing require SWCLK, SWDIO, GND, nRESET, and tag power, with SWD clock lowered to around 100 kHz if ACK errors occur.

## Gallery

![](./assets/4936e459_1117031798311025874.png)
![](./assets/503ef381_2137641798317918517.jpg)
![](./assets/15bc66c3_314361798300305563.jpg)
![](./assets/1af70a69_3710921798299778875.jpg)
![](./assets/51650c8c_4113531798300264483.jpg)
![](./assets/4e26e3b6_5533731798318219977.jpg)
![](./assets/ebf551c4_6367681798311287268.png)
![](./assets/d0ce57fe_9235581798299997430.jpg)
![](./assets/8a8a48da_9637081798299592278.jpg)
![](./assets/7fc719cf_965021798299653784.jpg)
![](./assets/e7f943fb_9988711798298045263.png)


## Project Logs

- [BLE on a "Proprietary-Only" EFR32FG22 and Debugging 150 us Timings Without an Ellisys](logs/001-ble-on-a-proprietary-only-efr32fg22-and-debugging-150-us-tim.md)
- [Solderless 5-Point Pogo-Pin SWD Fixture (STL)](logs/002-solderless-5-point-pogo-pin-swd-fixture-stl.md)