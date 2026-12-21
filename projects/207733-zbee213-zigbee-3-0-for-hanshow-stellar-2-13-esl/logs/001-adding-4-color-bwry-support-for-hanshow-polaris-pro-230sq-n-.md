[← К проекту](../README.md)

# Adding 4-Color BWRY Support for Hanshow Polaris Pro 230SQ-N (HSEL3_02_30M_35)

Just brought up the fifth hardware target in ZBee213: ZBee213-Polaris230-BWRY (OTA IMAGE\_TYPE 0x8217) for the Hanshow Polaris Pro 230SQ-N (2.30" 250x122 4-color Black/White/Red/Yellow ESL, PCB HSEL3\_02\_30M\_35).

![](../assets/5a3573bd_6958801797779621786.jpg)

Even though both Stellar Pro-213R-N and Polaris Pro 230SQ-N use Fitipower controllers (JD79656 vs JD79667) with overlapping command numbers, Polaris Pro 230SQ-N has a different hardware architecture. On HSEL3\_02\_30M\_35, the HS9118 SiP integrates the TLSR8359 (0x026255), 0xEB6013 flash, and an internal Shanghai Fudan NFC die (0xA6 I2C), while panel geometry lives at 0x7E000 (122x250, size=230, dpi=125, pinout\_mode=1, panel\_code=0x26, active-low BUSY) instead of 0x7A000.

Because pinout\_mode=1 routes EPD\_CS to PD2, EPD\_CLK to PD7, EPD\_DC to PB7, and LED\_RED to PB4, Telink's hardware SPI\_GPIO\_GROUP\_B6B7D2D7 conflicts with PB7 (SPI\_DI), making GPIO bit-bang SPI mandatory. Unlike Stellar JD79656 and MFN tags, Polaris has no EPD\_PWR\_EN GPIO (PB5 and PC5 are unused by the display). The JD79667 panel takes an 8,000-byte 2-bpp BWRY frame on CMD 0x10 (32 bytes/row x 250 rows, 00 Black, 01 White 0x55, 10 Yellow, 11 Red), requires CMD 0x60 (0x02, 0x02) (TCON) before 0x61, and needs CS held LOW continuously across 0x70/0x92 reads.

The trickiest cold-boot issue came from battery sensing on PB0 (B0P). Upstream ZigbeeTLc's adc\_drv.c uses #ifndef USE\_RC\_VBAT (checking whether the macro is defined rather than its value) to decide whether to drive GPIO\_VBAT HIGH during sampling. Having USE\_RC\_VBAT defined even as 0 left PB0 floating at 0 V, causing battery\_detect(1) to read 0 mV and enter deep sleep in under 200 ms before LEDs or EPD ever ran. Leaving USE\_RC\_VBAT undefined and disabling unused BUTTON1 input on PD5 fixed cold boot and brought up the screen cleanly.

For flashing Polaris 230SQ-N, the Stellar 3D pogo-jig does not fit this PCB. Remove both parallel CR2450 cells, wire RST and SWS (located right above RXD on the 4-pad group), and connect VCC/GND at the battery or labeled booster test points.

![](../assets/5a20ddde_6146391797779874603.jpg)

flash\_zbee213.py now identifies Polaris automatically via 0x7E000 and 0x3D000 so it never confuses it with JD79656, and if GP2 -> NRST fails to connect during Activate, briefly tapping RST to GND manually brings it right into SWire. Both tools/img\_to\_zbee213.py --panel polaris and zbee213.mjs ("accent": "yellow") support native 4-color BWRY output.