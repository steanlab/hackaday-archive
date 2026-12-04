[← К проекту](README.md)

# Zbee154 — Build Instructions

[Close](javascript:void(0); "Close")

# [Zbee154](https://hackaday.io/project/207483-zbee154)

Open Zigbee 3.0 firmware for Hanshow Nebular 154 e-paper tags: 5 layouts, on-device QR/charts, NFC toggle, OTA, Z2M & Home Assistant

[![siarhei-besarab](https://cdn.hackaday.io/images/resize/24x24/9917201794737289560.jpg)Siarhei Besarab](https://hackaday.io/steanlab)

* 1

  Open the tag and locate the programming pads

  Remove the coin-cell battery first to prevent parasitic powering through the debug pin during flashing. Open the Hanshow Nebular 154 enclosure and locate the four exposed PCB test pads: VCC (3.3 V), GND, SWS, and NRST.
* 2

  Connect a 3.3 V USB-to-UART adapter

  Wire the tag pads to your 3.3 V USB-to-UART adapter as follows:

  • SWS -> TXD  
  • NRST -> DTR  
  • GND -> GND  
  • VCC -> 3.3 V (only while the coin-cell battery is removed)

  > Tip: If you leave wires attached during testing, place a 470–1000 ohm resistor in series on TXD -> SWS. The SWS pin (PA7) is shared with the active-low blue LED, so a direct idle-high TXD line can short to GND when the LED flashes.
* 3

  Flash the initial ZBee154 firmware binary

  Download the latest ZBee154 release binary (.bin) from the [GitHub repository](https://github.com/steanlab/ZBee154/releases).

  Open the [WebSerial flasher](https://atc1441.github.io/ATC_BLE_OEPL_Image_Upload.html) in Chrome or Edge, then flash ZBee154.bin using Write Firmware only. Do NOT run Erase All, because upper flash sectors store factory e-paper calibration and MAC data.

  Disconnect the SWS wire and reinsert the coin-cell battery. On first boot, the e-paper screen will display the ZBee154 Waiting splash screen.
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

# Become a Hackaday.io Member

Create an account to leave a comment.
Already have an account?
[Log In](https://hackaday.io/signin).

[Sign up with Github](https://hackaday.io/auth/github)
[Sign up with X](https://hackaday.io/auth/twitter)
OR

[About Us](https://hackaday.com/about/)
[Contact Hackaday.io](mailto:projects-contact@hackaday.com)
[Give Feedback](https://hackaday.io/project/37)
[Terms of Use](https://hackaday.io/tos)
[Privacy Policy](https://supplyframe.com/company/privacy)
[Hackaday API](https://dev.hackaday.io/)
[Do not sell or share my personal information](#)

[© 2026 Hackaday](https://hackaday.io/)

![](//analytics.supplyframe.com/trackingservlet/impression?action=pageImpression&zone=HIO_instructions&extra=logged%3Dfalse%7ChaveAccountCookie%3D0%7C&ab=undefined)