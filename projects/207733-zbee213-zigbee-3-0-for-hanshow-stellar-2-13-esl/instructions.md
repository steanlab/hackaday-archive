[← К проекту](README.md)

# ZBee213: Zigbee 3.0 for Hanshow Stellar 2.13 ESL — Build Instructions

# [ZBee213: Zigbee 3.0 for Hanshow Stellar 2.13 ESL](https://hackaday.io/project/207733-zbee213-zigbee-30-for-hanshow-stellar-213-esl)

Native Zigbee 3.0 firmware for Hanshow Stellar 2.13 e-paper tags (JD79656, SSD1680, UC) with dashboards, LZ4 images, and NFC tap.

[Siarhei Besarab](https://hackaday.io/steanlab)

* 1

  Prepare the RP2040-Zero Bidirectional SWire Programmer

  Download hanshow\_pio\_bridge.uf2 (v1.6 with ENABLE\_TAG\_RESET enabled) from the hanshow-rp2040-programmer repository. Hold BOOT on the RP2040-Zero, plug it into USB, and copy the UF2 file onto the RPI-RP2 drive. On your host computer, install Python dependencies (pip install pyserial pyusb libusb-package)
* 2

  Remove the Tag Battery and Wire the Programming Pads

  Remove the coin-cell batteries from the tag before touching any pads. o do this, press both plastic clips at the same time on the (+) side of the cover (marked on the cover) using tweezers or scissors. The cover will pop off with a click

  ![](./assets/a4ee99c2_5718461797351660008.jpg)

  Wire RP2040-Zero GND to tag GND, 3V3 to tag VCC (never 5 V), GP2 to NRST, GP1 directly to SWS, and GP0 through a 1 kOhm resistor to SWS.

  ![](./assets/87862088_4297611797352076142.jpg)Keep wires short for clean SWire signaling (add -b 460800 if jumper wires are noisy).
  > Solderless alternative: if you do not want to solder five fine wires directly to each tag, download zbee213\_pogo\_jig\_stl.zip from the Files section. Print the tray\_test and calib check pieces first in PETG (0.16 mm layers, no supports), insert five P75-E2 pogo pins bottom-up (tail first from the boss side, 2.5 mm tip protrusion), verify pad alignment with marker ink, then wire an RP2040-Zero into the final cap (SWS to GP0 via a 1 kOhm resistor plus direct GP1 on the pogo side, RST to GP2, GND to GND, VCC to 3V3, optional TX to GP5) and clamp with two rubber bands.
* 3

  Capture a 512 KiB Factory Backup and Auto-Detect the Panel Variant

  Run python3 tools/flash\_zbee213.py without --apply. The tool reads the entire 512 KiB SPI flash twice (~50 s per pass), verifies that both snapshots match, saves before-1.bin, and inspects the dump for JD79656 (ZBee213-Pro-JD79656.bin), SSD1680 (ZBee213-SSD1680.bin), or UC (ZBee213-UC.bin), while blocking incompatible 212x104 tags. Note that if a batch lacks an explicit driver plugin and only matches a medium-confidence heuristic, start with ZBee213-Pro-JD79656.bin first.
* 4

  Flash the Matched ZBee213 Firmware Safely

  Run python3 tools/flash\_zbee213.py --apply with the matched .bin file (allow ~6.5 minutes for dual backup, write, and full 512 KiB verification). The programmer wakes the flash from Deep Power-Down (0xAB), unlocks 16-bit SR1+SR2 protection, clears old stock data in 0x2E000..0x30FFF, 0x34000..0x41FFF, and 0x6E000..0x77FFF so Zigbee NV initializes cleanly, protects 0x78000..0x7FFFF factory calibration from modification, writes sector 0 last, and verifies full 512 KiB readback. If the green LED blinks twice on battery but the screen stays blank, re-flash the next controller variant with --apply --force.
* 5

  Disconnect SWire, Boot on Battery, and Pair with Zigbee

  Disconnect all programmer wires (especially SWS and 3V3, as PA7 is shared with the active-low blue LED) and insert fresh 3.0 V batteries. The green LED flashes twice within one second, and the ZBee213 Waiting boot screen appears in about 15 to 25 seconds. Copy z2m/zbee213.mjs into your Zigbee2MQTT external\_converters folder (with enable\_external\_js: true) or install zha/quirk\_zbee213.py in Home Assistant, enable Permit Join, and pair the tag (tap a phone's NFC near the tag anytime to wake Zigbee for 30 seconds).
* 6

  Configure Home Assistant Dashboards, Custom Images, and NFC Tap Actions

  Import the YAML blueprints from the ha folder to drive adaptive 4-tile dashboards, sensor hero widgets, alert banners, and NFC tap automations (listening to action: toggle). To upload custom 250x122 BWR graphics or test cards over Zigbee2MQTT, convert any PNG/JPG using python3 tools/img\_to\_zbee213.py image.png | tail -n 1 (strip the # Compressed size header line) and publish the JSON payload to zigbee2mqtt/YOUR\_TAG/set. Future firmware updates can be delivered wirelessly via Zigbee OTA.