[← К проекту](../README.md)

# Polaris Pro-160SQ-NP & RP2040 Flashing Fix

ZBee154 now supports a third Hanshow hardware model: the Hanshow Polaris Pro-160SQ-NP (1.60" square, 200x200, 4-color BWRY), alongside live hardware verification of both Polaris Pro-160SQ-NP (ZBee154-PolarisPro160SQ, IMAGE\_TYPE 0x8156) and Stellar Pro-154R-N-E4HW (ZBee154-StellarPro154R, IMAGE\_TYPE 0x8155).

![](../assets/9e572b1b_4783741797006090410.jpg)

How Polaris Pro-160SQ-NP compares to earlier models:  
- vs. Nebular 154 BWRY (0x8154): Polaris Pro-160SQ-NP uses the same Telink TLSR8359 SoC, 200x200 4-color BWRY JD-family controller (2 bpp, active-low BUSY on PA1), and identical GPIO mapping (PD4 RESET, PB7 DC, PD2 CS, PD7 CLK, PB6 MOSI, PB5 active-low ENABLE, PB4/PD3/PA7 RGB LED, PC0/PC1/PC6/PC4 NFC, PB3 VBAT). The hardware difference is the 1.60" square glass (183 DPI) and its own IMAGE\_TYPE (0x8156) for clean OTA updates.  
- vs. Stellar Pro-154R-N-E4HW (0x8155): Stellar Pro uses a 3-color BWR SSD1680 controller (active-high BUSY, yellow accents map to red) and different SPI/power/red-LED pins (DC=PD7, CS=PB4, CLK=PB5, ENABLE=PC5, LED\_RED=PB7).

All three boards share the same Zigbee2MQTT external converter, ZHA quirk, and Home Assistant Blueprints with no changes required.

Important note on WebSerial flashing failures (and the fix):

While bringing up factory Stellar Pro-154R-N-E4HW and Polaris Pro-160SQ-NP units, browser-based WebSerial flashers (ATC\_BLE\_OEPL\_Image\_Upload.html and ATC\_TLSR\_Paper\_UART\_Flasher.html) repeatedly reported "Done" without writing anything to flash — leaving the tags completely unresponsive even after running the blind unlock\_wipe.py script.

Root cause:  
1. WebSerial flashers are unidirectional (TX -> SWS only, no RX readback), so they report success even when every SPI flash command is ignored.  
2. Newer Hanshow tags use SPI flash chips (such as 0xEB6013) that stay in Deep Power-Down if CPU Stop (0x0602=0x05) halts the MCU before 0xAB is issued, and ship with 16-bit SR1+SR2 write protection (0x407C, CMP + BP) enabled.

Working solution: Flash using the bidirectional RP2040 SWire programmer (<https://github.com/gerard780/hanshow-rp2040-programmer> v1.6 + tools/flash\_zbee.py in https://github.com/steanlab/ZBee154), which wakes flash with 0xAB, clears SR1+SR2 (0x407C) with status verification, and verifies the written image via SHA-256. Updated guides are in docs/FLASHING.md, docs/RECOVERY.md, docs/HARDWARE.md, and firmware/README.md.