[← К проекту](README.md)

# Moonlight: ESPHome Firmware for Yeelight W4L — Build Instructions

[Close](javascript:void(0); "Close")

# [Moonlight: ESPHome Firmware for Yeelight W4L](https://hackaday.io/project/207503-moonlight-esphome-firmware-for-yeelight-w4l)

Cloud-free ESPHome firmware for Yeelight W4L (ESP32): factory color matrix, circadian adaptive light, BLE lux, and encrypted UDP sync.

[![siarhei-besarab](https://cdn.hackaday.io/images/resize/24x24/9917201794737289560.jpg)Siarhei Besarab](https://hackaday.io/steanlab)

* 1

  Disassemble the Bulb and Check Safety

  1. Remove the plastic diffuser dome from the Yeelight W4L bulb and carefully lift out the circular LED board (A60EUA2-W-8W V2.0) and the driver PCB.

  2. Inspect the top and bottom of the driver PCB. Note that the lower section with the N and L wires and bridge rectifier BD1 is directly connected to AC mains.

  > SAFETY WARNING: The power supply is NOT isolated from mains. Keep the bulb completely unplugged from AC mains whenever the enclosure is open or serial wires are attached. Power the board strictly from the 3V3 and GND pads on the bench.
* 2

  Wire UART and Back Up Stock Flash and eFuses

  Connect a 3.3 V USB-UART serial adapter (never 5 V) to the bottom-side test pads of the driver PCB:

  Adapter GND -> Bulb GND  
  Adapter 3V3 -> Bulb 3V3  
  Adapter RX  -> Bulb TX (GPIO1)  
  Adapter TX  -> Bulb RX (GPIO3)  
  Bulb IO0    -> Bulb GND (connect before powering on to enter download mode)

  ![]()

  Verify communication with esptool (v5 hyphenated syntax):

  ```
  esptool --port /dev/ttyUSB0 flash-id
  ```

  Expected answer: 4 MB flash (Manufacturer: 68, Device: 4016).

  Before erasing anything, read the full 4 MB stock flash twice and compare SHA-256 hashes (the dump holds factory calibration and is the only way back to stock):

  ```
  esptool --port /dev/ttyUSB0 --baud 460800 read-flash 0x0 0x400000 stock-a.bin
  esptool --port /dev/ttyUSB0 --baud 460800 read-flash 0x0 0x400000 stock-b.bin
  sha256sum stock-a.bin stock-b.bin  
  ```

  Also save a read-only eFuse summary (do not burn any eFuses):

  ```
  python3 -m espefuse --port /dev/ttyUSB0 summary > efuse-summary.txt
  ```

  Keep these backups strictly private, as the stock partitions contain device credentials and HomeKit/Wi-Fi tokens.
* 3

  Configure Secrets and Build the Firmware

  Clone or fork <https://github.com/steanlab/moonlight-w4l>

  Option A — GitHub Actions CI (recommended):  
  Set repository secrets: WIFI\_SSID, WIFI\_PASSWORD, optional WIFI\_SSID\_2 and WIFI\_PASSWORD\_2, API\_KEY, OTA\_PASSWORD, and FLORA\_MAC (leave empty if unused). Trigger the Build firmware workflow (.github/workflows/build.yml) to compile yeelight-w4l-1 (leader) and yeelight-w4l-2 (follower) and download the factory.bin and ota.bin artifacts.

  Option B — Local ESPHome compile:  
  Create secrets.yaml next to yeelight-w4l-1.yaml with keys wifi\_ssid, wifi\_password, wifi\_ssid\_2, wifi\_password\_2, api\_key, ota\_password, and flora\_mac (use "00:00:00:00:00:00" if you have no Mi Flora sensor), then run:

  ```
  esphome compile yeelight-w4l-1.yaml
  esphome compile yeelight-w4l-2.yaml
  ```
* 4

  Initial Wired Flash and eFuse Verification

  With IO0 connected to GND at power-up, erase the stock layout and write the full factory image (factory.bin) at address 0x0:

  ```
  esptool --port /dev/ttyUSB0 erase-flash
  esptool --port /dev/ttyUSB0 --baud 460800 write-flash 0x0 yeelight-w4l-1-factory.bin
  ```

  If writing fails or resets mid-flash, use shorter wires, drop to --baud 115200, or power the board from a stronger external 3.3 V regulator (the ESP32 draws current spikes during Wi-Fi startup).

  Verify that no eFuses were modified:

  ```
  python3 -m espefuse --port /dev/ttyUSB0 summary > efuse-after.txt
  diff <(grep -v Connecting efuse-summary.txt) <(grep -v Connecting efuse-after.txt)
  ```

  Remove the IO0-to-GND jumper and all serial wires, safely reassemble the housing, and power-cycle the bulb.
* 5

  First Boot, Setup, and Future OTA Updates

  1. On power-up, the bulb lights white for ~1 second before firmware boot (hardware driver pin state), then applies the default state (4000 K, 100%) and connects to Wi-Fi.

  2. If no configured Wi-Fi network is reachable within ~90 seconds, the lamp opens a fallback access point (yeelight-w4l-1-fallback, password = OTA\_PASSWORD) with a captive portal at <http://192.168.4.1/>

  3. Open http://<bulb-ip>/ in your browser (username: admin, password: OTA\_PASSWORD), choose your Location for sunrise/adaptive solar calculations, and verify light controls and Status = OK.

  4. For a two-lamp pair, enable Follow partner on yeelight-w4l-2 and test Identify partner from the leader (the follower should flash cyan 5 times).

  5. Future firmware updates can be uploaded wirelessly via the web UI OTA Update form using the ota.bin file (not factory.bin), or over ESPHome OTA.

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