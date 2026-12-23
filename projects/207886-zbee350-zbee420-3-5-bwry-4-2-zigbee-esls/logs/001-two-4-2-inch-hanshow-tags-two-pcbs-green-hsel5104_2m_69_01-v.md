[← К проекту](../README.md)

# Two 4.2-Inch Hanshow Tags, Two PCBs: Green HSEL5104_2M_69_01 vs. Black HSEL5_04_20M_33

Although Stellar-XL-3N@ (E31PA) and Stellar Pro 420R-N (D5LW) look almost identical from the front and share dual CR2450-2P3.0V battery bays (4 cells total) with pad access requiring zero case disassembly, opening both platforms side by side exposed completely different electronics.

![](../assets/4fb9507b_9903921797964715655.jpg)

Green Stellar-XL-3N@ PCB (marking HSEL5104\_2M\_69\_01 on the battery-contact side) showing TLSR8359 F512ET32, 24 MHz crystal, 10-pin NT082C NFC IC, and populated EPD boost stage

The green Stellar-XL-3N@ PCB (marked HSEL5104\_2M\_69\_01 on the battery-contact side) populates a discrete TLSR8359 F512ET32 (512 KiB internal flash), external 24 MHz crystal, RXD and TXD pads, a 10-pin NT082C NFC chip, a magnetic reed switch on PC5, and a full external EPD boost stage (K4 diodes, S10 and R1A transistors, 2R2 resistor, and inductor). It pairs with a UC8176 active-low BUSY panel and flashes over a standard 3.3 V USB-UART adapter.

![](../assets/530a123f_7295751797964751310.jpg)

Black Stellar Pro 420R-N PCB (HSEL5\_04\_20M\_33 on MCU side) carrying a single Hanshow HS9118 IC, 6-pad edge header, ZIF test pads, and unpopulated boost footprints

In contrast, the black Stellar Pro 420R-N PCB (marked HSEL5\_04\_20M\_33 on the processor side) carries only a single encapsulated Hanshow HS9118 module (1 MiB eb6014 flash) with no other ICs on the board, unpopulated boost footprints, active-high BUSY on an SSD1683 panel, shared LED\_RED and EPD\_CS on PB4, and no reed switch, requiring our RP2040-Zero SWire tool (tools/flash\_zbee.py) to handle DTR+RTS reset gating, 0xAB flash wakeup, and 16-bit 0x407C status unlocking. Because ZBee420 firmware reaches ~198 KiB and leaves no flash slot below Zigbee NV (0x34000), custom 400x300 LZ4 graphics decode inside upper non-retention SRAM (0x848000..0x84D803) with a 40-row band cache (4,000 B), turning 300 reverse-row SSD1683 scans into 8 fast forward passes under 15 ms of CPU time.