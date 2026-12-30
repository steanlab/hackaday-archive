[← К проекту](../README.md)

# Adding Hanshow Polaris Pro 420 QN (HSEL3_04_20M_32): 4.2" 4-Color BWRY (JD79668), OTP LUT & Upper-Flash Trim Protection

Just added a third 4.2-inch hardware target to ZBee420: the Hanshow Polaris Pro 420 QN (BOARD\_POLARIS\_420QN, OTA IMAGE\_TYPE 0x8422), built on carrier PCB HSEL3\_04\_20M\_32 with panel AN0420A300-400BJ668CA-L04 / SPQ1EJ-V01 and a CF332267 1050 mAh lithium battery pack.

![](../assets/8a71f4d5_7246121798540917062.jpg)

Even though it shares the 4.2" 400x300 (~120 DPI) form factor and Telink TLSR8359 / 1 MiB internal flash class with Stellar Pro 420R-N (D5LW), full static analysis of its 1024 KiB stock dump revealed four major hardware differences:

1. 4-Color BWRY (JD79668 OTP LUT) vs. BWR and vs. 350EQ-HN  
Unlike Stellar-XL-3N@ (UC8176) and Stellar Pro 420R-N (SSD1683), which drive 3-color BWR panels via two separate 1-bpp planes (0x10/0x13 or 0x24/0x26), Polaris Pro 420 QN uses a Fitipower JD79668-family controller (raw subtype 0x23 -> epd\_type = 11, SLOT\_B[11]) outputting 4-color BWRY at 2 bpp (00 = Black, 01 = White, 10 = Yellow, 11 = Red, MSB-first) in a single 30,000 B stream to command 0x10.

Because 400x300 at 2 bpp equals 100 B/row in landscape (75 B/row in portrait) and 30,000 B total, it drops directly onto ZBee420's existing upper-SRAM band-cached LZ4+XOR renderer (0x848000..0x84D803) while enabling native Yellow accents.

Crucially, unlike Polaris Pro 350EQ-HN (which turned solid dark burgundy under OTP and required preserving a 12 KiB external LUT at 0x0F8000..0x0FAFFF), 420 QN uses PSR 0x00 = {0x07, 0x29} (REG = 0) and runs strictly on its factory internal OTP multi-phase BWRY LUT, unlocked via 0x4D / 0xAE / 0xBD / 0xB6 / 0xF0 / 0xE7 / 0xE9 and 420-specific BTST 0x06 = {0x0F, 0x00, 0x3F, 0x0A, 0x25, 0x2D, 0x18}.

We also verified that the active 30,007 B block at 0x0CE800..0x0D5D36 in the stock dump (7-byte header + 30,000 B of {00, 01} pixel pairs) is the factory-stored 400x300 OSD screen image, not an external waveform table.

2. Reassigned Pinmux ([0x843C10] = 1) & Clean CS/LED Separation  
Compared to XL-3N@ and 420R-N (EN=PB7, CS=PB4, DC=PD7, CLK=PB5), 420 QN remaps nearly every EPD signal: EN=PB5 (active-low), CS=PD2, DC=PB7, CLK=PD7, MOSI/SDIO=PB6, RST=PD4, BUSY=PA1 (active-low, 0x55), plus PB2 (driven low while active, Hi-Z in sleep) and PA5.

Because EPD\_CS moved to PD2, LED\_RED on PB4 is no longer shared with the display chip select, eliminating 420R-N's PB4 CS/LED bus collision.

Temperature sensing (0x41 0x00, 0x40, 2-byte read) samples PB6 before rising PD7 (CLK=0 -> read -> CLK=1), and hardware reset uses the fast 2 ms H -> 20 ms L -> 2 ms H -> 20 ms L -> 2 ms H pulse (SLOT\_A[3]).

The board also retains ST25DV NFC (PC0/PC1/PC4/PC6), PC5 reed/button input, a PA6-gated PB0/PB3 battery divider (kept Hi-Z on PA6 with B0P sampling), and an external SPI NOR bus (PA2/PA3/PA4, PD6 CS) that ZBee420 explicitly puts into 0xB9 Deep Power-Down at boot.

3. Upper-Flash 0x0FE000..0x0FFFFF Trap & Safe 0x076000 MAC Mapping  
Although 420 QN has a 1024 KiB internal flash, Hanshow stores its 92-byte panel config at 0x0FE000 (95 1d 0f 0c ...) and per-unit factory trim at 0x0FF000 (50 00 ff ff ...), rather than a Telink IEEE MAC.

Leaving 1 MiB SDK defaults untouched would both misinterpret 0x0FE000 as Telink RF/ADC calibration and reuse 50:00:ff:ff:ff:ff:ff:ff as a colliding static MAC across every unit (or wipe the 50 00 trim when running --erase-mac).

To keep 0x0FE000..0x0FFFFF strictly untouched (matching ZBee350), apply.py pins g\_u32MacFlashAddr = FLASH\_ADDR\_OF\_MAC\_ADDR\_512K (0x076000) and g\_u32CfgFlashAddr = FLASH\_ADDR\_OF\_F\_CFG\_INFO\_512K (0x077000) in both src/patch\_z\_sdk/drv\_nv.c and flash\_main() right after drv\_platform\_init(). Since 0x040000..0x0CDFFF is already erased (0xFF) in stock dumps, the Zigbee stack generates a unique random unicast MAC in 0x076000 on first boot, while tools/flash\_zbee.py detects the 95 1d 0f 0c signature at 0x0FE000 and skips 0x0FF000 during --erase-mac.