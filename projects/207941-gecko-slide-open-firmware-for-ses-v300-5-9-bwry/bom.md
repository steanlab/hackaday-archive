[← К проекту](README.md)

# BOM — Gecko Slide: Open Firmware for SES V300 5.9" BWRY

| component |
|---|
| 1 \| × \| SES-imagotag V300 5.9" BWRY ESL (Model GU510 / PCB EDG3-0590A) \| 4-color (black, white, yellow, red) electronic shelf label housing the EFR32FG22 MCU, 720x256 PDi panel, SPI NOR flash, NTAG chip, and 5x CR2450 cells |
| 1 \| × \| Silicon Labs EFR32FG22C121F256GM40 \| On-board 38.4 MHz Cortex-M33 MCU with 2.4 GHz radio, 256 KB internal flash, 32 KB RAM, and 38.4 MHz HFXO + 32.768 kHz LFXO crystals |
| 1 \| × \| PDi 5.9" BWRY Medium E-Paper Panel (Controller 0x0D04) \| On-board 720x256 2-bpp 4-color electrophoretic display on 3-wire SPI |
| 1 \| × \| Winbond 512 KiB SPI NOR Flash (JEDEC EF 40 13) \| On-board external flash storing 10 uncompressed 46,080-byte frames and wear-leveled settings |
| 1 \| × \| NXP NTAG I2C plus (NT3H2111 / NT3H2211) \| On-board dual-interface NFC/I2C chip powered via PC5 with PA8 field-detect output |
| 1 \| × \| CR2450 3V Lithium Coin Cell \| Five cells wired in parallel directly to MCU AVDD |
| 1 \| × \| CMSIS-DAP SWD Debug Probe \| Used once with pyOCD to unlock the factory tag via DCI and flash the initial combined firmware image |