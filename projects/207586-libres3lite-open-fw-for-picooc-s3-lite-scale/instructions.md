[← К проекту](README.md)

# LibreS3Lite: Open FW for Picooc S3 Lite Scale — Build Instructions

# [LibreS3Lite: Open FW for Picooc S3 Lite Scale](https://hackaday.io/project/207586-libres3lite-open-fw-for-picooc-s3-lite-scale)

Open-source local Wi-Fi firmware & offline BIA stack for Picooc S3 Lite (ESP8266EX) scales with HA MQTT Discovery, Webhooks, and OTA.

[Siarhei Besarab](https://hackaday.io/steanlab)

* 1

  Open the Scale Housing

  Remove all 4 x AAA batteries before opening the scale. The glass platform is attached to the plastic housing at two points.

  The first attachment consists of four plastic retaining clips that hold the load-cell mounting plates. These clips use snap-fit hooks and are made of relatively flexible plastic, so they can be released without much force. Use a thin, rigid metal tool, such as a putty knife or metal spatula, to gently release the clips.

  ![](./assets/b49c4f63_4727151796729763108.jpg)

  The second attachment is a circular piece of double-sided adhesive tape located on the raised section of the battery compartment, bonding it to the underside of the glass platform.

  ![](./assets/6c79a436_8397301796729917505.jpg)

  Before attempting to separate the platform, use a hair dryer to warm the approximate area of the glass directly above the battery compartment. This will soften the adhesive.

  Carefully insert the metal tool between the glass platform and the plastic housing. Gently lift the edge, working your way around the four load-cell mounting points one at a time. You should hear a distinct clicking sound as each load-cell mounting plate disengages from its retaining clips. Work slowly and avoid applying excessive force or twisting the glass. Once all four snap-fit connections are released, carefully separate the remaining adhesive bond.
* 2

  Back Up Stock 4 MB Flash (Mandatory)

  With the scale open and the batteries removed, locate the onboard ESP8266EX pads. Supply a clean 3.3 V power rail (>= 500 mA) rather than relying on weak 3.3 V regulators on cheap USB-UART adapters. Wire USB-UART TX to GPIO3 (U0RXD), RX to GPIO1 (U0TXD), GND to GND, and tie GPIO0 to GND to enter UART bootloader mode.

  ![](./assets/68fceec6_2627341796730873825.jpg)

  Read the full 4 MB flash twice and verify matching SHA-256 hashes before modifying anything:

  ```
  esptool.py --port /dev/ttyUSB0 --baud 230400 read_flash 0x00000 0x400000 scale_backup_1.bin
  esptool.py --port /dev/ttyUSB0 --baud 230400 read_flash 0x00000 0x400000 scale_backup_2.bin
  sha256sum scale_backup_1.bin scale_backup_2.bin
  ```

  Keep this backup safe and private, as it contains your previously stored Wi-Fi credentials.
* 3

  Erase Flash and Write Custom Firmware

  With GPIO0 still tied to GND, erase the old SDK flash layout and flash the pre-built firmware.bin in safe DOUT mode:

  ```
  esptool.py --port /dev/ttyUSB0 --baud 230400 erase_flash
  esptool.py --port /dev/ttyUSB0 --baud 230400 write_flash -fm dout 0x00000 firmware.bin
  ```

  After flashing completes, disconnect power, remove the GPIO0 to GND jumper so the chip boots normally from flash, and optionally connect only your USB-UART RX pin to GPIO2 (115200 8N1) to watch live debug output.
* 4

  First-Time Wi-Fi, MQTT & Unit Configuration

  Power on the scale (or hold the scale's factory reset button to trigger UART command 0x5C). On first boot with blank settings, the ESP8266EX launches an open Wi-Fi access point named S3LiteScale-Setup. Connect from a phone or laptop and open <http://192.168.4.1> in a browser. Enter your home Wi-Fi SSID and password, assign a static IP outside your router's DHCP range (recommended for ~1.2 s wake-to-sleep turnaround), configure your MQTT broker IP/port/credentials or HTTP Webhook URL, choose Metric (0=kg) or Imperial (1=lb) units for Home Assistant Discovery, and click Save & Reboot. Future firmware updates can be uploaded wirelessly via <http://192.168.4.1>/update while holding the scale's reset button.
* 5

  Home Assistant & Zigbee2MQTT Host Setup

  If you already run Home Assistant alongside Zigbee2MQTT on a Linux laptop, Raspberry Pi, or mini-PC, do not pair the scale inside Zigbee2MQTT. Instead, point the scale to your existing Mosquitto MQTT broker over Wi-Fi. Ensure Mosquitto binds to all interfaces (listener 1883 0.0.0.0) rather than localhost only, allow TCP port 1883 through your firewall (sudo ufw allow 1883/tcp), and assign your host a static LAN IP via router DHCP reservation. Step on the scale once and the "Picooc S3 Lite" device will appear automatically in Home Assistant under Settings -> Devices & Services -> MQTT.
* 6

  Enable Full 10-Metric BIA & Household Profiles

  For multi-user households, run mqtt\_bia\_bridge.py alongside picooc\_bia.py on your host, edit the generated profiles.json with each person's sex, age, height (cm or ft-in like 5'9"), unit\_system, and approximate weight, and let it automatically match weigh-ins and publish per-user Home Assistant Discovery sensors. Alternatively, for a single active profile with no external Python process, drop home\_assistant\_package.yaml into your Home Assistant packages folder.
* 7

  Sync to Android Health Connect / Google Fit & Apple Health

  On Android, install openScale and openScale sync (Google Play or F-Droid), create your profile in openScale, enable Health Connect (Export only) and MQTT (Import only) inside openScale sync, and match the openscale\_topic in profiles.json to your openScale sync MQTT prefix. Enable Health Connect syncing inside Google Fit to see weight and body fat in your daily summary. On iOS, use the Home Assistant Companion App with Apple Shortcuts to pull weight and body fat entities into Apple Health.