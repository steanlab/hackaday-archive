[← К проекту](README.md)

# Zbee154 — Build Instructions

# [Zbee154](https://hackaday.io/project/207483-zbee154)

Zigbee 3.0 firmware for Hanshow Nebular, Stellar & Polaris 160SQ e-paper tags: 5 layouts, QR/charts, NFC, OTA, Z2M & HA

[Siarhei Besarab](https://hackaday.io/steanlab)

* 1

  Open the tag and locate the programming pads

  Locate the 4 programming pads: VCC, GND, SWS, and NRST (accessible under the battery cover on Stellar Pro-154R-N, or inside the enclosure on Nebular 154 / Polaris Pro-160SQ-NP). Remove the coin-cell battery before connecting any wires.
* 2

  Connect a 3.3 V USB-to-UART adapter

  Option A (Recommended — required for Stellar Pro-154R-N, Polaris Pro-160SQ-NP, and locked 0xEB6013 flash): Wire an RP2040-Zero flashed with <https://github.com/gerard780/hanshow-rp2040-programmer> v1.6:  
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

  Back up the stock flash first, and pick the .bin matching your hardware (ZBee154-Nebular154-v\*.bin, ZBee154-StellarPro154R-v\*.bin, or ZBee154-PolarisPro160SQ-v\*.bin). Never run "Erase All" (factory calibration/MAC data is in upper flash sectors).

  - Recommended (Option A): run "sudo .venv/bin/python tools/flash\_zbee.py -p /dev/ttyACM0 <firmware>.bin" (wakes flash, clears SR1+SR2 lock, and verifies SHA-256).  
  - Browser WebSerial (Option B, older Nebular only): flash via ATC\_BLE\_OEPL\_Image\_Upload.html ("Write Firmware" only). Note: WebSerial is TX-only and silently reports "Done" without writing on newer locked tags — use Option A if the tag does not boot.

  Disconnect SWS and 3.3V before inserting a fresh 3.0 V battery (~25 s first boot splash).
* 4

  Optional: Unlock or recover a sleeping tag with a Raspberry Pi Pico

  Because sleepy Zigbee firmware powers down SWS rapidly after boot and some chips ship with SPI flash write-protection (SR2) enabled, unidirectional web flashers can occasionally miss the wake window.

  If flashing fails, remove the coin-cell battery and wire a Raspberry Pi Pico running MicroPython to the tag:

  • GP0 (UART0 TX) -> SWS  
  • GP3 -> NRST  
  • 3V3(OUT) -> VCC  
  • GND -> GND

  Run the unlock\_wipe.py helper script (available in the Files section of this project. It halts the CPU immediately out of reset, clears SR1/SR2 flash locks, and erases only the three Telink boot slots (0x00000, 0x20000, 0x40000) while preserving upper-flash factory calibration. Power-cycle VCC, then flash normally with your USB-UART adapter at 921600 baud (Write Firmware only).
* 5

  Pair with Zigbee2MQTT and Home Assistant

  Copy zbee154.mjs from the repository into Zigbee2MQTT's external\_converters folder, enable external JS converters in configuration.yaml (advanced: enable\_external\_js: true), and restart Zigbee2MQTT. (For ZHA, install quirk\_zbee154.py in your custom quirks directory instead.)

  Enable Permit Join in Zigbee2MQTT and tap the tag with an NFC-enabled phone—or power-cycle the battery—to pair. Once joined, you can control layouts, text, QR codes, sparkline charts, and RGB LED alerts from the Exposes tab or with the included Home Assistant Blueprints. All future firmware updates can be delivered wirelessly over Zigbee OTA using the .zigbee file.