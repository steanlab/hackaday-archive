[← К проекту](README.md)

# ZBee350 & ZBee420: 3.5" BWRY & 4.2" Zigbee ESLs — Build Instructions

# [ZBee350 & ZBee420: 3.5" BWRY & 4.2" Zigbee ESLs](https://hackaday.io/project/207886-zbee350-zbee420-35-bwry-42-zigbee-esls)

Open Zigbee 3.0 firmware turning 3.5" BWRY & 4.2" Hanshow price tags into wireless Home Assistant dashboards with NFC & reed switch.

[Siarhei Besarab](https://hackaday.io/steanlab)

* 1

  Identify Your Tag & Physical Access (No-Teardown 4.2" vs. Front-Teardown 3.5")

  Identify which board you have before wiring anything. Neither 4.20-inch model requires opening the enclosure. Sliding out the two CR2450-2P3.0V battery bays (4 cells total) exposes the programming pads directly inside the compartment, with pad assignments documented in the ZBee420 repository. On the green Stellar-XL-3N@ PCB (marked HSEL5104\_2M\_69\_01 on the battery-contact side), you flash via a 4-pad header using a 3.3 V USB-UART adapter.

  ![](./assets/a99cac9e_3184511797960199578.jpg)

  On the black Stellar Pro 420R-N PCB (marked HSEL5\_04\_20M\_33 on the processor side), removing the battery cover exposes a 6-pad edge header (GND, RST, TX, VCC, RX, SWS) used with an RP2040-Zero SWire bridge.

  ![](./assets/5cf8a965_6604871797960239942.jpg)

  On the 3.50-inch Polaris Pro 350EQ-HN, the monolithic ABS housing holds a single CR2450-2P3.0V (1200 mAh) pack and provides zero rear access, so drilling the back cover will not reach any pads because the PCB faces the front display glass. To reach the pads, slide a thin utility-knife blade under one edge of the polycarbonate front lens and cut carefully along the perimeter through the polyurethane adhesive. Beneath the lens sits the e-ink glass inside a plastic inner cradle held to the outer ABS body by 2 latches per long side with glue poured over the latches. Carefully run the utility blade between the inner cradle and outer ABS shell to cut the glue film around the perimeter without touching the glass, then gently lift the cradle out.

  ![](./assets/908efb7d_3362251797961253997.jpg)

  and

  ![](./assets/bd0eea83_3302261797961326426.jpg)

  Handle the bare HS-E3.5LE-V4.0 panel with extreme care, because a hairline crack near the glass corner shorts PB6 (MOSI), PB7 (DC), and PA1 (BUSY) to 0 V and permanently disables the display.
* 2

  Capture a Verified Backup & Observe Flash Boundaries

  Remove all batteries before connecting wires and capture two identical full-flash backups (before-1.bin == before-2.bin) before erasing anything. On 350EQ-HN (1 MiB, eb6014), never write at or above 0x078000, because 0x0F8000..0x0FAFFF stores the 12 KiB external display waveform table, 0x0FE000 holds the 231-byte factory block, and 0x0FF000 stores the per-unit 24 MHz RF crystal trim. All ZBee350 code, NV, MAC, and OTA slots reside below 0x078000.

  On Stellar-XL-3N@ E31PA (512 KiB), preserve 0x5E000..0x7FFFF (radio calibration at 0x77000), never run chip erase (ea), and erase only the MAC (0x76000) and Zigbee NV sectors (0x34000 and 0x7A000). On Stellar Pro 420R-N D5LW (1 MiB, eb6014), preserve calibration at 0xFE000 while clearing multicast stock bytes at 0xFF000 and stock data at 0x34000 and 0x7A000 using the --erase-mac --erase-nv flags in tools/flash\_zbee.py.
* 3

  Wire & Flash (USB-UART or RP2040-Zero SWire)

  For Stellar-XL-3N@ (green HSEL5104\_2M\_69\_01 PCB), wire a 3.3 V CH340 or CP2102 USB-UART adapter (3.3V to VCC, GND to GND, TX through a 1 kOhm resistor to SWS, RX directly to SWS, RTS to RESET) and run TLSR825xComFlasher.py:

  ```
  python3 TLSR825xComFlasher.py -p /dev/ttyUSB0 -t 500 rf 0 0x80000 backup_xl3n_512k.bin
  python3 TLSR825xComFlasher.py -p /dev/ttyUSB0 -t 500 es 0x76000 0x1000
  python3 TLSR825xComFlasher.py -p /dev/ttyUSB0 -t 500 es 0x34000 0xc000
  python3 TLSR825xComFlasher.py -p /dev/ttyUSB0 -t 500 es 0x7a000 0x6000
  python3 TLSR825xComFlasher.py -p /dev/ttyUSB0 -t 500 wf 0 Zbee420-XL3N-<version>.bin 
  ```

  If a deep-sleeping XL-3N@ rejects UART writes or has SR2/CMP flash protection locked, run unlock\_wipe.py on a Raspberry Pi Pico as documented in ZBee420/docs/RECOVERY.md.

  For Stellar Pro 420R-N (black HSEL5\_04\_20M\_33 PCB) and Polaris Pro 350EQ-HN, flash an RP2040-Zero or Raspberry Pi Pico with hanshow-rp2040-programmer v1.6 UF2 and wire GP0 via 1 kOhm to SWS, GP1 directly to SWS, GP2 to NRST, 3V3 to VCC, and GND to GND. On 420R-N, run tools/flash\_zbee.py:

  ```
  cd ~/hanshow-rp2040-programmer
  sudo .venv/bin/python ~/ZBee420/tools/flash_zbee.py -p /dev/ttyACM0 --dump backup_420rn.bin --erase-mac --erase-nv ~/Downloads/ZBee420RN-<version>.bin
  ```

  On 350EQ-HN, run tools/nebular\_debug\_350.py (plan / install) to validate 0x0F8000 waveform CRC-16, block writes >= 0x78000, verify the written 1 MiB image, and roll back automatically on mismatch. If an unprovisioned 350EQ-HN has a blank 0x0F8000 LUT slot, transplant the 12 KiB table from a donor backup using restore\_wf\_350.py. Always disconnect SWS (PA7) and NRST completely before inserting batteries, because PA7 is shared with the active-low blue LED.
* 4

  Pair & Integrate with Home Assistant

  Reinstall the CR2450-2P3.0V battery pack(s). Factory-new tags enter Zigbee pairing automatically on power-up (XL-3N@ also supports reed-switch triggering on PC5, while 420R-N and 350EQ-HN reset via 5x power cycling). Until zigbee-herdsman-converters PR #14238 lands in your Zigbee2MQTT add-on release, place zbee350.mjs or zbee420.mjs inside data/external\_converters/ and restart Zigbee2MQTT, or load the custom ZHA quirks and included Home Assistant Blueprints. Note that NFC phone taps blink the green LED twice on ZBee350 and the blue LED twice on ZBee420 while emitting a Zigbee On/Off toggle event. Subsequent updates run wirelessly via Zigbee OTA (IMAGE\_TYPE 0x8350, 0x8420, and 0x8421).