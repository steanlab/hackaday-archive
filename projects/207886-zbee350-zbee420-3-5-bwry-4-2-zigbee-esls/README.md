[← Все проекты](../../index.md)

# ZBee350 & ZBee420: 3.5" BWRY & 4.2" Zigbee ESLs

![ZBee350 & ZBee420: 3.5" BWRY & 4.2" Zigbee ESLs](./assets/706e888e_8494101797950647394.png)

- **Original URL**: https://hackaday.io/project/207886-zbee350-zbee420-35-bwry-42-zigbee-esls
- **Summary**: Open-source Zigbee 3.0 Sleepy End Device firmware (pvvx/ZigbeeTLc) turning surplus 3.50" BWRY and 4.20" BWR Hanshow ESLs into zero-standby Home Assistant dashboards with native Zigbee2MQTT and ZHA support, needing no BLE proxies or cloud hubs. ZBee350 runs on Polaris Pro 350EQ-HN (480x232 BWRY, JD7966x, HS9118, 1 MiB flash, single 2x CR2450 pack, FM11NT083V NFC, RGB LED). Pads face the front glass, requiring front teardown and RP2040-Zero SWire flashing while protecting 0x0F8000 LUT and 0x0FF000 XTAL trim. ZBee420 supports two 4.20" 400x300 BWR models with dual CR2450-2P3.0V bays (4 cells total) and battery-bay pad access (no teardown). Green XL-3N@ (HSEL5104_2M_69_01) uses TLSR8359 (512 KiB), NT082C NFC, PC5 reed, and USB-UART. Black 420R-N (HSEL5_04_20M_33) uses a single HS9118 (1 MiB), SSD1683, and RP2040 SWire (flash_zbee.py). Both deliver 7 layouts (0xFC00), 32 icons, rotation, LZ4 custom graphics, and OTA.
- **Tags**: `hardware`, `ongoing project`, `ZIGBEE`, `zigbee3`, `home assistant`, `Zigbee2mqtt`, `zha`, `epaper`, `e-ink`, `hanshow`, `Esl`, `telink`, `tlsr8258`, `tlsr8359`, `bwry`, `nfc`, `open source`, `Open Source Hardware`, `low power`, `smart home`, `iot`, `reverse engineering`, `ota`, `HS9118`, `SSD1683`, `uc8176`, `jadard`, `swire`, `teardown`

## Links

- [ZBee350 (3.5" BWRY)](https://github.com/steanlab/ZBee350)
- [ZBee420 (4.2" BWR)](https://github.com/steanlab/ZBee420)
- [ZBee213 (2.13" & Polaris 230SQ)](https://github.com/steanlab/ZBee213)
- [ZBee154 (1.54"/1.60")](https://github.com/steanlab/ZBee154)
- [ZBee437 (4.37" BWRY)](https://github.com/steanlab/ZBee437)
- [Z2M PR #14205 (Merged)](https://github.com/Koenkk/zigbee-herdsman-converters/pull/14205)
- [Z2M PR #14238 (Merged)](https://github.com/Koenkk/zigbee-herdsman-converters/pull/14238)
- [Home Assistant Community](https://community.home-assistant.io/t/zbee-open-source-zigbee-3-0-firmware-for-15-hanshow-e-ink-price-tags-1-54-to-4-37-native-z2m-merged-zha-blueprints/1040825)
- [Reddit r/homeassistant](https://www.reddit.com/r/homeassistant/comments/1yqxkcw/a_comment_here_convinced_me_to_finish_the_42/)

**Разделы**: [Инструкции по сборке](instructions.md) | [Компоненты (BOM)](bom.md) | [Файлы и медиа](files.md)

## Details

# Project Details

For [ZBee350 & ZBee420: 3.5" BWRY & 4.2" Zigbee ESLs](https://hackaday.io/project/207886)

Open Zigbee 3.0 firmware turning 3.5" BWRY & 4.2" Hanshow price tags into wireless Home Assistant dashboards with NFC & reed switch.

[Siarhei Besarab](https://hackaday.io/steanlab)

HARDWARE INVESTIGATION OVERVIEW

ZBee350 (3.50" BWRY) and ZBee420 (4.20" BWR) replace proprietary ESL firmware with standalone Zigbee 3.0 Sleepy End Device code built on pvvx/ZigbeeTLc (custom cluster 0xFC00 v2) running on Telink TLSR8258 / TLSR8359 silicon (TC32 core, 64 KiB SRAM with 32 KiB deep-sleep retention at 0x840000..0x847FFF). Across the three supported tags, identical-looking retail enclosures hide completely different PCBs, chipsets, power topologies, and flash memory layouts.

THREE-WAY HARDWARE COMPARISON

While both 4.2-inch tags share a 400x300 3-color BWR panel (~120 DPI, 0.212 mm square pixel pitch) and dual CR2450-2P3.0V battery bays (4 cells total) with direct battery-bay pad access, PCB inspection shows two distinct hardware designs.

Polaris Pro 350EQ-HN (ZBee350, OTA IMAGE\_TYPE 0x8350): Carrier PCB HSEL4Q\_03\_50M\_46 with FPC HS-E3.5LE-V4.0, 480x232 4-color BWRY panel (Jadard JD7966x, external LUT only), HS9118 SiP with 1 MiB internal flash (eb6014, 856014, c86014, 681014), FM11NT083V NFC on PC0/PC1/PC4/PC6 (400 kHz hardware I2C), single CR2450-2P3.0V pack (1200 mAh) requiring front teardown, EPD\_ENABLE on PB5 (low = ON, 1M pullup off), RESET on PD4, CS on PD2, DC on PB7, CLK on PD7, MOSI on PB6, active-LOW BUSY on PA1, temp read via 0x41 0x00 then 0x40 (Q8.8), RGB LED on PB4/PD3/PA7 (SWS), VBAT ADC on PB3 (B3P), UART TX on PB1, protected upper flash at 0x0F8000..0x0FFFFF, flashed via RP2040-Zero SWire.

![](./assets/f14fb220_741961797962613419.jpg)

Polaris Pro 350EQ-HN inner plastic e-ink cradle and rear PCB side (FX-D1 2506) showing only the battery spring pads (TP35 - and TP36 +), proving there are no rear programming contacts without front teardown

![](./assets/5f7d52f8_7302581797965959737.jpg)

Polaris Pro 350EQ-HN front PCB side (HSEL4Q\_03\_50M\_46) facing the e-ink glass, showing Hanshow HS9118 (244326009), soldered 26-pin display FPC (J6), RGB LED (D4), EPD test points, and the 4 red-marked SWire pads on TP31 (GND, VCC, SWS, RST)

Stellar-XL-3N@ E31PA (Zbee420-XL3N, OTA IMAGE\_TYPE 0x8420): Green PCB marked HSEL5104\_2M\_69\_01 on the battery-contact side, discrete TLSR8359 F512ET32 (512 KiB internal flash), 24 MHz crystal, 10-pin NT082C NFC IC, magnetic reed switch on PC5 (10K pullup), populated EPD boost stage (K4 diodes, S10 and R1A transistors, 2R2 resistor, inductor), dual CR2450-2P3.0V battery bays (4 cells total, battery-bay 4-pad access with no teardown), 400x300 BWR panel (UC8176 / IL0398, OTP LUT), EPD\_ENABLE on PB7 (low = ON, 10K pullup off), RESET on PD4, CS on PB4, DC on PD7, CLK on PB5, MOSI on PB6, active-LOW BUSY on PA1, temp read via 0x40 after rising PB5, dedicated red LED on PD2, green on PD3, blue/SWS on PA7, VBAT ADC on PB0 (B0P), factory calibration preserved at 0x77000 (0x5E000..0x7FFFF), flashed via 3.3 V USB-UART.

![](./assets/ada1465d_8412411797961892155.jpg)

Green Stellar-XL-3N@ PCB (marking HSEL5104\_2M\_69\_01 on the battery-contact side) showing TLSR8359 F512ET32, 24 MHz crystal, 10-pin NT082C NFC IC, and populated EPD boost stage

Stellar Pro 420R-N D5LW (ZBee420RN, OTA IMAGE\_TYPE 0x8421): Black PCB marked HSEL5\_04\_20M\_33 on the MCU side, carries only a single encapsulated Hanshow HS9118 IC (1 MiB internal flash eb6014, no other ICs on the PCB) and unpopulated boost footprints, dual CR2450-2P3.0V battery bays (4 cells total, 6-pad edge header under battery cover with no teardown), 400x300 BWR panel (SSD1683, 0x2F = 0x01, OTP LUT), EPD\_ENABLE on PB7 (low = ON, 10K pullup off), RESET on PD4, CS shared with red LED on PB4, DC on PD7, CLK on PB5, MOSI on PB6, active-HIGH BUSY on PA1, temp read via 0x1B before rising PB5, green LED on PD3, blue/SWS on PA7, no reed switch, VBAT ADC on PB0 (B0P) with PA6/PB3 kept Hi-Z, calibration preserved at 0xFE000 (stock data at 0x0C000, MAC at 0xFF000), flashed via RP2040-Zero SWire.

FINDING 1: TRACING A DEAD SWS PORT TO A COPPER CAVITY UNDER SOLDER MASK (HSEL5\_04\_20M\_33)

One black 420R-N tag built around the encapsulated Hanshow HS9118 module refused all connection attempts on the 6-pad edge programming header (GND, RST, TX, VCC, RX, SWS). After ruling out voltage, reset timing, and programmer cabling, we desoldered the HS9118 QFN/LGA module completely from the PCB and probed pad-to-pad continuity directly from the programming header to the module landing pads.

![](./assets/c7c15050_2903321797963513615.jpg)

Underside of the desoldered Hanshow HS9118 encapsulated SiP module removed during SWS continuity diagnostics

Even with the module removed and bypassed, the processor failed to respond. Scraping the solder mask off the 6-pad edge tab and inspecting the exposed copper under magnification revealed the physical root cause: a manufacturing cavity in the copper trace leading to the SWS pad had broken continuity right on the board edge.

![](./assets/e83a322c_803961797963836416.jpg)

Solder mask scraped off the 6-pad edge programming tab on HSEL5\_04\_20M\_33, revealing a copper trace cavity breaking continuity to SWS

FINDING 2: UNPROVISIONED 350EQ-HN PANELS HAVE NO USABLE INTERNAL 4-COLOR OTP LUT

Inspecting physically identical 350EQ-HN units (HSEL4Q\_03\_50M\_46, HS-E3.5LE-V4.0, boot version2.0:V20241202) uncovered a split between factory-provisioned and unprovisioned stock. Unit 1 (SHA-256 83293dd5...) contained a valid 12 KiB external waveform block at 0x0F8000..0x0FAFFF (CRC-16 0xDA9E) and rendered cleanly immediately after flashing, whereas Unit 2 (SHA-256 128d72ec...) arrived with 0x0F8000..0x0FAFFF erased to 0xFF.

Testing confirmed that unprovisioned HS-E3.5LE-V4.0 glass has no usable 4-color internal OTP waveform. Generic OTP drive voltages stalled CMD 0x04 (PON) in a 20-second BUSY timeout. Even copying Unit 1's exact PWR (0x01), BTST (0x06), GSST (0x65), and VCOM (0x82) values while selecting the OTP bank (CMD 0x00 = {0x07, 0xA8}) turned the entire panel solid dark burgundy with zero image content, and standard Jadard OTP ordering produced no visible update. Transplanting 0x0F8000..0x0FAFFF from Unit 1 to Unit 2 using a windowed firewall tool (restore\_wf\_350.py restricting writes strictly to 0x0F8000..0x0FAFFF) restored crisp 4-color BWRY output across all 8 temperature bands. Production ZBee350 verifies the CRC-16 header (polynomial 0x1021, seed 0x1D0F across 12,286 bytes), reads the 8x20-byte band table at 0x0F805E (two 552-byte records per zone containing 535 B for CMD 0x20 plus 15 B TLVs for BTST 0x06 and GSST 0x65), disables OTP fallback, and reports waveform\_bad if the table is blank.

FINDING 3: 350EQ-HN TWO-PASS 2 BPP STREAMING VS. 4 BPP FLASH CANVAS

Although the 350EQ-HN factory flash image allocates a 55,680-byte buffer (4 bpp for 232x480), live SPI probing showed the JD7966x display bus expects two separate 2 bpp passes (58 bytes/line x 480 lines = 27,840 bytes per pass) separated by a 4,000 ms power-off gap (PB5 = 1). Every 58-byte row is mirrored horizontally in-place (rev4(), swapping byte order and 2-bit pixels inside each byte). Pass 0 (LUT\_P0 = 0xE5, CDI = 0x37, VCOM = 0xA8) drives White, Yellow, and Red, while Pass 1 (LUT\_P1 = 0x54, CDI = 0x97, VCOM = 0x94) drives Black.

FINDING 4: WHY 1 MiB (eb6014) FOLLOWS OPPOSITE MEMORY RULES ON 350EQ-HN VS. 420R-N

Both Polaris Pro 350EQ-HN and Stellar Pro 420R-N D5LW carry 1 MiB (JEDEC eb6014) internal flash, yet their upper sectors serve incompatible roles. On 350EQ-HN, 0x0F8000..0x0FFFFF holds the 12 KiB LUT (0x0F8000), per-tag barcode strings (0x0FD000), a shared 231-byte factory struct (0x0FE000: 232x480, 3.50", pin\_mode 1, model 0x2B, dual calibration blocks), and per-unit 24 MHz RF crystal cap trim at 0x0FF000 (0x50 on Unit 1, 0x44 on Unit 2, loaded into analog register 0x8A with fallback 0x4D). Enabling Telink SDK 1M macros (normally placing CFG at 0xFE000, MAC at 0xFF000, and NV at 0xE6000..0xFD000) overwrites Hanshow calibration and collides with SR1 protection (0x2C / 0x382C). ZBee350 disables FLASH\_CAP\_SIZE\_1M, keeps firmware (0x000000..0x02DFFF, 184 KiB), custom image slot (0x02E000..0x032FFF, 20 KiB), NV\_1 (0x034000..0x03FFFF, 48 KiB), OTA (0x040000..0x06DFFF, 184 KiB), and NV\_2/MAC/F\_Cfg (0x06E000..0x077FFF, 40 KiB) strictly below 0x078000, and enforces an address ceiling inside flash.c.

By contrast, 420R-N D5LW keeps its stock vendor block at 0x0C000..0x0C28F and multicast vendor bytes (5b0bffffffffffff) at 0xFF000, so ZBee420RN places NV at 0x34000..0x3FFFF and 0x7A000..0x7FFFF, preserves calibration at 0xFE000, and clears 0xFF000 during initial installation (--erase-mac).

FINDING 5: HIDDEN PB7 POWER SWITCH, SSD1683 SOFTWARE Y-FLIP & TELINK PIN QUIRKS

On 420R-N (HSEL5\_04\_20M\_33), PB7 acts as the EPD\_ENABLE switch (OUTPUT LOW = ON, INPUT + 10K pullup = OFF). Without driving PB7 low on an unmodified PCB, VDD\_EPD stays unpowered. On the glass PL0420R3S683004-V01, changing SSD1683 register 0x11 from 0x01 (Y decrement) to 0x03 (Y increment), 0x45 to 0x00,0x00,0x2B,0x01, and 0x4F to 0x00,0x00 completed a full 15-second refresh with zero orientation change, proving this panel ignores hardware Y-direction bits and maps row 0 to physical bottom. Keeping stock 0x11 = 0x01 and reversing rows in software (BH - 1 - row) resolved all four orientations. On E31PA (UC8176), changing CMD 0x00 byte 0x07 to 0x0F fixed vertical inversion directly.

Several Telink silicon details surfaced during bring-up. Active-low LED\_BLUE shares PA7 with SWS, so PA7 switches to AS\_GPIO only during blue blinks and stays AS\_SWIRE with a 1 MOhm pullup otherwise (UART TX must also not sit directly on SWS without isolation). On 420R-N D5LW, LED\_RED shares PB4 with EPD\_CS, so epd\_power\_off\_pins() drives PB4 high after cutting PB7 to stop faint red glow, and OUT (+3) is written before clearing active-low OEN (+2) on ports 0x800580 + port \* 8 to avoid single-cycle low glitches on PB4 and PD6. Because Telink PB\_IE resides in analog register 0xBD rather than memory-mapped 0x800589, diag\_350.py uses the analog bridge (0x8000B8..0x8000BA) to read PB input states and immediately distinguish cracked-glass line shorts (like Unit 0 on 350EQ-HN, where a corner COG fracture clamped PB6, PB7, and PA1 to 0 V) from BUSY-polarity mismatches. On 420R-N, PA6 stays high-impedance INPUT so the divider on PB3 does not drain standby cells while VBAT reads on PB0. On E31PA (and 4.2-inch revisions with NFC populated), ZBee420 drives NFC over timeout-safe bit-banged I2C (~83 kHz) on PC0/PC1 with PC6 held low via a 100 KOhm pulldown in sleep, while ZBee350 uses 400 kHz hardware I2C and re-arms volatile FM11NT083V IRQ registers (0xFFFA..0xFFFD, clearing 0xFFF1) before deep sleep.

FINDING 6: WHY STANDARD SWIRE FLASHERS FAIL ON 1 MiB TAGS & HOW OUR TOOLS FIX THEM

Standard tools fail on D5LW and 350EQ-HN for four reasons. First, the TLSR8359 BootROM scans 0x00000, 0x20000, and 0x40000 sequentially for the KNLT header, so wiping only 0x00000 silently falls back to an OTA slot at 0x40000 (recovery wipes 4 KB at all three offsets). Second, hanshow-rp2040-programmer v1.6 asserts NRST on GP2 only when both DTR and RTS are active. Third, TLSR825xComFlasher.py fails writes on 1 MiB eb6014 with Timeout Flash status 0xff because it skips 0xAB wake from Deep Power-Down, omits 0x0d = 0x0a MSPI auto-read framing and dummy bytes on 0x0c, and clears only 8-bit SR1 while leaving 16-bit SR2/CMP bits (0x407C) locked. Fourth, upstream flash\_backend.py blocks reads past 524,288 bytes (0x80000), and flash\_application.py caps writes at 128 KiB.

Our custom tooling fixes every step: flash\_zbee.py asserts DTR across activation, queries 0x9F to detect 512 KiB vs. 1 MiB, wakes flash with 0xAB, runs proper PIO MSPI framing (0x00b3 = 0x80, 0x000d = 0x00, dummy byte, 0x000d = 0x0a), clears 16-bit mask 0x407C, writes sectors 1..N-1 before sector 0 up to 256 KiB, and verifies full SHA-256 readback. On 350EQ-HN, nebular\_debug\_350.py adds an in-memory SPI firewall blocking writes >= 0x78000, per-sector SWire retries across the full 1 MiB dump, dual-snapshot checks, conservative 64 B writes (~6m11s across 73 sectors covering ~46 firmware sectors plus NV/OTA cleanup), and automatic sector rollback.

FITTING 27 TO 30 KB GRAPHICS INTO 32 KB RETENTION RAM

ZBee350 and ZBee420 solve full-screen custom\_image rendering differently because of their compiled sizes below Zigbee NV (0x34000). ZBee350 fits inside 184 KiB (0x02DFFF), leaving a 20 KiB flash slot (0x02E000..0x032FFF, 20,224 B LZ4/XOR payload) streamed through a 2 KiB ring buffer and a single 58-byte line buffer, while zbee350.mjs truncates ZCL strings strictly by UTF-8 byte length (Buffer.byteLength) so multi-byte Cyrillic or European characters never overflow char lineX[128] buffers into adjacent attributes.

ZBee420 grows to ~198 KiB (0x303AC, ~50 sectors), leaving too little flash space before 0x34000. Instead, it places the entire LZ4 decompressor in upper non-retention SRAM (0x848000..0x850000) between the 32 KiB retention boundary (23,584 B used, 9,184 B headroom) and the downward-growing stack (0x850000), blocking deep sleep only while uploading or refreshing and resetting state on cold boot. Inside upper SRAM, 0x848000..0x84BFFF (16,384 B) holds the compressed custom\_image payload, 0x84C000..0x84C7FF (2,048 B) holds the LZ4 sliding window, 0x84C800..0x84D79F (4,000 B) holds the decompressed band cache (40 rows x 100 B landscape, 53 rows x 75 B portrait), and 0x84D7A0..0x84D803 (100 B) holds the lz\_prev row buffer for XOR delta decoding, leaving 10,236 B (0x84D804..0x850000) for stack headroom.

Caching 40-row bands turns D5LW's reverse row scan (299..0) from 300 full stream rewinds into just 8 forward LZ4 passes (< 15 ms CPU time). Raising the watchdog to 4,000 ms (cleared every 16 SPI rows, every 64 busy polls, and inside LZ4 loops), batching 58-byte APS chunks with 15 s / 30 s fast-poll windows, guarding refreshes below 2,550 mV against aged CR2450 voltage collapse, and caching FNV-1a frame hashes in NV ensures reliable delivery on coin cells.

ZIGBEE2MQTT, ZHA & REPOSITORIES

ZBee154, ZBee213 (including 230SQ-N), and ZBee437 are merged upstream in zigbee-herdsman-converters PR #14205 (26.145.0). Follow-up PR #14238 is now also merged (released in zigbee-herdsman-converters 26.146.0), so the entire ZBee family (ZBee154, ZBee213, ZBee350, ZBee420, ZBee437) is live in Z2M edge/dev and ships out of the box in the next standard HA Z2M add-on release. Drop-in .mjs converters remain in each repo for older Z2M installations. ZHA quirks (custom\_zha\_quirks), Home Assistant Blueprints, and Python BWRY/BWR image payload tools are included in the MIT-licensed repositories at github.com/steanlab/ZBee350 and github.com/steanlab/ZBee420 (alongside ZBee154, ZBee213, and ZBee437).

## Gallery

![](./assets/74ea03d3_1127641797965651280.jpg)
![](./assets/299d7f96_1339331797964389576.jpg)
![](./assets/a8def437_2025621797964410078.jpg)
![](./assets/51c408da_2840521797950720195.jpg)
![](./assets/c7c15050_2903321797963513615.jpg)
![](./assets/a99cac9e_3184511797960199578.jpg)
![](./assets/bd0eea83_3302261797961326426.jpg)
![](./assets/908efb7d_3362251797961253997.jpg)
![](./assets/4c94e542_3516351797950770757.jpg)
![](./assets/301c008d_473431797950777187.jpg)
![](./assets/fe294ace_4973461797964429001.jpg)
![](./assets/ba9a962c_525771798569762924.jpg)
![](./assets/d9c16037_5716421797965522626.jpg)
![](./assets/5cf8a965_6604871797960239942.jpg)
![](./assets/8a71f4d5_7246121798540917062.jpg)
![](./assets/530a123f_7295751797964751310.jpg)
![](./assets/5f7d52f8_7302581797965959737.jpg)
![](./assets/f14fb220_741961797962613419.jpg)
![](./assets/e83a322c_803961797963836416.jpg)
![](./assets/ada1465d_8412411797961892155.jpg)
![](./assets/7d30b331_8472451798569505986.jpg)
![](./assets/125e0405_8482581798570157099.jpg)
![](./assets/706e888e_8494101797950647394.png)
![](./assets/5a69a6df_8658941797950663655.jpg)
![](./assets/42df837b_8817691797964208190.jpg)
![](./assets/3f7ccdbc_913611797965558946.jpg)
![](./assets/4fb9507b_9903921797964715655.jpg)


## Project Logs

- [3D-Printed Drilling and Pogo Jig for Sealed Hanshow Polaris Pro-420Q-N Tags (ZBee420QN)](logs/001-3d-printed-drilling-and-pogo-jig-for-sealed-hanshow-polaris-.md)
- [Adding Hanshow Polaris Pro 420 QN (HSEL3_04_20M_32): 4.2" 4-Color BWRY (JD79668), OTP LUT & Upper-Flash Trim Protection](logs/002-adding-hanshow-polaris-pro-420-qn-hsel3_04_20m_32-4-2-4-colo.md)
- [PR #14238 & #14241 Merged: All 15 ZBee Models Now Upstream in Zigbee2MQTT (26.146.0)](logs/003-pr-14238-14241-merged-all-15-zbee-models-now-upstream-in-zig.md)
- [Two 4.2-Inch Hanshow Tags, Two PCBs: Green HSEL5104_2M_69_01 vs. Black HSEL5_04_20M_33](logs/004-two-4-2-inch-hanshow-tags-two-pcbs-green-hsel5104_2m_69_01-v.md)
- [Teardown: 2024 Stellar Pro 420R-N (HSEL5_04_20M_33) SPI Scan & SWS Trace Defect](logs/005-teardown-2024-stellar-pro-420r-n-hsel5_04_20m_33-spi-scan-sw.md)
- [Polaris Pro 350EQ-HN: Front Teardown, 12 KiB External LUT & Native Z2M PR #14238](logs/006-polaris-pro-350eq-hn-front-teardown-12-kib-external-lut-nati.md)