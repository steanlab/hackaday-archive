[← К проекту](../README.md)

# Teardown: 2024 Stellar Pro 420R-N (HSEL5_04_20M_33) SPI Scan & SWS Trace Defect

While bringing up ZBee420 on 4.2-inch hardware revisions, one 2024 Hanshow Stellar Pro 420R-N D5LW (black PCB HSEL5\_04\_20M\_33, glass PL0420R3S683004-V01) refused to respond on its 6-pad edge programming header. Below are the hardware inspection notes, SWS trace failure diagnosis, full 0x00..0xFF SPI probe via Raspberry Pi Pico (attached as pico\_epd\_scan.py), and verified pinout findings used by healthy ZBee420 tags.

HARDWARE IDENTIFICATION & SWS TRACE CAVITY  
Unlike the green Stellar-XL-3N@ PCB (HSEL5104\_2M\_69\_01, which populates a discrete TLSR8359 F512ET32, 24 MHz crystal, 10-pin NT082C NFC IC, and external EPD boost components), the black HSEL5\_04\_20M\_33 PCB carries only a single encapsulated Hanshow HS9118 module (marked HS9118 B8110 / AA UMQ008 / 240806003) and no other ICs. The reverse side of the PCB is completely unpopulated, and the 6-pad edge header exposes GND, RST, TX, VCC, RX, and SWS.

![](../assets/42df837b_8817691797964208190.jpg)

To determine why SWS refused to connect on this unit, we checked every signal, desoldered the HS9118 QFN/LGA module completely, and rang out continuity directly between the 6-pad edge header and the IC pads on the board. Even with direct pad testing, the chip would not come up. Scraping the solder mask off the 6-pad edge tab and inspecting the copper under magnification uncovered the physical root cause: a manufacturing cavity in the copper trace leading to the SWS pad had broken continuity.

![](../assets/299d7f96_1339331797964389576.jpg)![](../assets/fe294ace_4973461797964429001.jpg)![](../assets/a8def437_2025621797964410078.jpg)

TEST POINTS AND PCB QUIRKS  
Test pads sit right below the 24-pin 0.5 mm FPC ZIF connector (Pin 1 tied to GND, single CS). Reading from right to left, the upper row is GND, RESE, BS1, RST, DC, CK, VDD, PVGH, PVGL, and the lower row is GDR, VGH, BUSY, CS, SDA, VDD\_EPD, VSH, VSL, VCOM. Five vertical ceramic capacitors sit below VGH and GDR alongside one inductor, two capacitors, and one 2R2 resistor near the HS9118 module, while three SMD footprints above the inductor (two 3-pin SOT-23 and one 6-pin footprint) are unpopulated.

ELECTRICAL AND SPI BEHAVIOR  
With six MCU lines isolated below the pads, Pico tests ran at 3.3 V with VDD\_EPD tied directly to 3.3 V and BS1 tied to GND for 4-wire SPI Mode 0 at 1 to 2 MHz (BS1 high selects 3-wire SPI). BUSY is active high (0 at idle, 1 while RST is low, 0 after RST rises, ~2 ms high pulse on 0x12 software reset). Command 0x15 with 0x04 passed VCI detection (Status 0x2F bit 4 stayed 0), while core VDD read 0.01 V on Pico GP26 in post-reset idle before enabling the internal LDO via 0x22 = 0xC0.

SPI REGISTER DUMPS & 0x00..0xFF SCAN  
Writing [A5 5A 3C C3] to RAM command 0x24 at (0, 0) and reading 5 bytes via 0x27 returned [14 A5 5A 3C C3]. User ID read 0x2E returned [32 43 31 32 34 30 32 32 37 30] (ASCII 2C12402270, matching panel code SPP2C1 and batch date 240227). OTP read 0x2D returned all zeros before and after 0x22 = 0xC0. Status 0x2F returned 0x01 after reset (Solomon Systech ID) and 0x21 after 0x22 = 0xC0 plus 0x14 = 0x00 (HV Ready failure, bit 5 set). Temperature read 0x1B returned [48 80] after 0x18 = 0x80 and 0x22 = 0xB1, and [7F F0] without 0x18 = 0x80. Scanning 0x00..0xFF with Pico PULL\_UP vs PULL\_DOWN on SDA isolated the active register set (0x0A, 0x1B, 0x1F, 0x27, 0x2D, 0x2E, 0x2F, 0x33, 0x35, 0x5D, 0x5E, 0x60, 0x69, 0x6A, 0x6D).

VERIFIED 420R-N HARDWARE SUMMARY  
Standard SSD1683 OTP update (0x22 = 0xF7) held BUSY high for 7,747 ms without a redraw, explicit booster settings ran for 14,134 ms with only a slight gray shift, and forcing 25 C via 0x1A ran ~15,000 ms, confirming an HV fault specific to this isolated sample alongside the SWS trace defect. Inspection of working 1 MiB (eb6014) 420R-N dumps confirmed the healthy pinout used in ZBee420: PB4 (CS, shared with LED\_RED), PB5 (SCK), PB6 (bidirectional SDA), PD7 (DC), PA1 (active-high BUSY), PD4 (RESET), and PB7 (EPD\_ENABLE power gate, active low), with 400x300 geometry stored in the config struct at 0x0C268 (0x012C, 0x0190).