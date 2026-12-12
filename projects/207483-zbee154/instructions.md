[← К проекту](README.md)

# Zbee154 — Build Instructions

# [Zbee154](https://hackaday.io/project/207483-zbee154)

Zigbee 3.0 firmware for Hanshow Nebular, Stellar & Polaris 160SQ e-paper tags: 5 layouts, QR/charts, NFC, OTA, Z2M & HA

[Siarhei Besarab](https://hackaday.io/steanlab)

* 1

  Open the tag and locate the programming pads

  Locate the 4 programming pads: VCC, GND, SWS, and NRST (accessible under the battery cover on Stellar Pro-154R-N, or inside the enclosure on Nebular 154, Nebular 154R-N, and Polaris Pro-160SQ-NP). Remove the coin-cell battery before connecting any wires.
* 2

  Connect a 3.3 V USB-to-UART adapter

  Option A (Recommended, required for Stellar Pro-154R-N, Polaris Pro-160SQ-NP, Nebular 154R-N, and locked 0xEB6013 flash):   
    
  Wire an RP2040-Zero flashed with <https://github.com/gerard780/hanshow-rp2040-programmer> v1.6:  
    
  - GP0 (via 1 kOhm resistor) -> SWS  
  - GP1 (direct, tag side of resistor) -> SWS  
  - GP2 -> NRST  
  - 3V3 -> VCC (never 5V, battery removed)  
  - GND -> GND

  Option B (Older unlocked Nebular 154 tags via 3.3 V USB-UART):  
    
  - TXD (via 470-1000 Ohm resistor) -> SWS  
  - DTR -> NRST  
  - GND -> GND  
  - 3.3V -> VCC
* 3

  Flash the initial ZBee154 firmware binary

  Back up the stock flash first, and pick the .bin matching your hardware (ZBee154-Nebular154-v\*.bin, ZBee154-StellarPro154R-v\*.bin, ZBee154-PolarisPro160SQ-v\*.bin, or ZBee154-Nebular154R-v\*.bin). Never run "Erase All" (factory calibration/MAC data is in upper flash sectors).

  - Recommended (Option A): run "sudo .venv/bin/python tools/flash\_zbee.py -p /dev/ttyACM0 <firmware>.bin" (wakes flash, clears SR1+SR2 lock, and verifies SHA-256).  
  - Browser WebSerial (Option B, older Nebular only): flash via [ATC\_BLE\_OEPL\_Image\_Upload.html](https://atc1441.github.io/ATC_BLE_OEPL_Image_Upload.html) ("Write Firmware" only). Note: WebSerial is TX-only and silently reports "Done" without writing on newer locked tags, so use Option A if the tag does not boot.

  Disconnect SWS and 3.3V before inserting a fresh 3.0 V battery (~25 s first boot splash).
* 4

  Optional: Unlock or recover a sleeping tag with a Raspberry Pi Pico (MicroPython fallback)

  Because sleepy Zigbee firmware powers down SWS rapidly after boot and some chips ship with SPI flash Deep Power-Down and SR1+SR2 write-protection enabled, unidirectional web flashers can miss the wake window or fail silently.

  For locked 0xEB6013 boards (Stellar Pro-154R-N, Polaris Pro-160SQ-NP, and Nebular 154R-N), the recommended path is the bidirectional RP2040 SWire programmer with flash\_zbee.py shown in Step 2 (Option A). If you only have a bare Raspberry Pi Pico running MicroPython, you can use this fallback unlock flow instead. Remove the coin-cell battery and wire the Pico to the tag:

  • GP0 (UART0 TX) -> SWS  
  • GP3 -> NRST  
  • 3V3(OUT) -> VCC  
  • GND -> GND

  Run the unlock\_wipe.py helper script (available in docs/RECOVERY.md and the Files section of this project). It halts the CPU immediately out of reset, wakes SPI flash (0xAB), clears SR1/SR2 locks, and erases only the three Telink boot slots (0x00000, 0x20000, 0x40000) while preserving upper-flash factory calibration. Power-cycle VCC, then flash normally using flash\_zbee.py (or a 3.3 V USB-UART adapter at 921600 baud with Write Firmware only on older unlocked Nebular 154 tags).
* 5

  Pair with Zigbee2MQTT and Home Assistant

  Copy [zbee154.mjs](https://github.com/steanlab/ZBee154/blob/main/z2m/zbee154.mjs) from the repository into Zigbee2MQTT's external\_converters folder, enable external JS converters in configuration.yaml (advanced: enable\_external\_js: true), and restart Zigbee2MQTT. For ZHA, install [quirk\_zbee154.py](https://github.com/steanlab/ZBee154/blob/main/zha/quirk_zbee154.py) in your custom quirks directory instead.

  Enable Permit Join in Zigbee2MQTT and tap the tag with an NFC-enabled phone, or power-cycle the battery, to pair. Once joined, you can control layouts, text, QR codes, sparkline charts, display rotation, and RGB LED alerts from the Exposes tab or with the included Home Assistant Blueprints. All future firmware updates can be delivered wirelessly over Zigbee OTA using ota\_index.json and the .zigbee file matching your tag hardware.