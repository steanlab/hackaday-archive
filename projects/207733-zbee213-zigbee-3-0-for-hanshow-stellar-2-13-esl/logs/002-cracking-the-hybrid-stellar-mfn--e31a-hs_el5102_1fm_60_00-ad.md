[← К проекту](../README.md)

# Cracking the Hybrid Stellar-MFN@-E31A (HS_EL5102_1FM_60_00): Adding 212x104 Freezer Tag Support

Many makers picking up cheap 2.13-inch Hanshow shelf labels end up with older Stellar-MFN@-E31A freezer tags (212x104 black-and-white panels with two snowflakes on the bezel) instead of the newer 250x122 BWR Pro-213R-N or M3N@ models. Until now, ZBee213 blocked these 212x104 boards. Thanks to a reader who sent over a live Stellar-MFN@-E31A unit (PCB silkscreen HS\_EL5102\_1FM\_60\_00), I dumped its full 512 KiB flash over SWire with the RP2040 bridge and disassembled the 0x3D000 loadable display plugin to see why community presets kept failing on it too.

![](../assets/1208dbdf_6114881797428381710.jpg)

The dump revealed a sneaky hybrid layout. The glass runs Solomon Systech SSD1680/SSD1675B commands for 104x212 (exact 13-byte scanlines, active-HIGH BUSY on PA1, 0x01 D3 00, 0x44 00 0C, 0x45 D3 00, and Display Update Control 0x21 00 80), while panel power is switched active-LOW through PB7 (0 = ON) just like JD79656 boards rather than PC5. Because the "F" freezer glass is strictly 2-color B/W without red ink, red/accent pixels also needed mapping into the 0x24 BW plane along with X-axis mirroring (EPD\_SSD\_X\_MIRROR = 1) to align upright at 0 degrees. Meanwhile, the LEDs (PD2, PD3, PA7), NFC I2C (PC0, PC1, PC4, PC6), VBAT ADC (PB3), and upper factory calibration sectors (>= 0x78000, including 0x7F000 XTAL byte 0x54 and 0x7A000 type=0x02 104x212 geometry) match the rest of the family.

I added a fourth firmware target (ZBee213-MFN-SSD1680, OTA IMAGE\_TYPE 0x8216) with 212x104 scaling across all 7 layouts, QR codes, adaptive dashboards, and LZ4/XOR custom images, plus automatic 104x212 detection in flash\_zbee213.py. ZBee213-MFN is now built and hardware-verified on the live Stellar-MFN@-E31A freezer tag.

![](../assets/90c62758_4780051797428165383.jpg)