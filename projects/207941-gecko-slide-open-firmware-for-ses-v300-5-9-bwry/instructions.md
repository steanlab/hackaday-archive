[← К проекту](README.md)

# Gecko Slide: Open Firmware for SES V300 5.9" BWRY — Build Instructions

# [Gecko Slide: Open Firmware for SES V300 5.9" BWRY](https://hackaday.io/project/207941-gecko-slide-open-firmware-for-ses-v300-59-bwry)

Turn the SES-imagotag V300 5.9" 4-color e-paper ESL into a standalone BLE slideshow frame controlled from your browser.

[Siarhei Besarab](https://hackaday.io/steanlab)

* 1

  Check and unlock a factory tag

  Check debug lock and unlock the EFR32FG22 via SWD DCI

  Connect SWCLK, SWDIO, GND, nRESET, and 3V supply to the tag's SWD pads.

  ![](./assets/ebf551c4_6367681798311287268.png)

  Download the SiliconLabs.GeckoPlatform\_EFR32FG22\_DFP pack and install pyocd. Run:

  ```
  python tools/v300_unlock.py --pack ./SiliconLabs.GeckoPlatform_EFR32FG22_DFP.2025.12.1.pack
  ```

  If debug lock is applied, erase the main flash and unlock the chip (this permanently deletes the factory firmware while preserving UserData and external SPI NOR flash):

  ```
  python tools/v300_unlock.py --pack ./SiliconLabs.GeckoPlatform_EFR32FG22_DFP.2025.12.1.pack --unlock
  ```

  Power-cycle the tag for 5 seconds and re-run the status check to verify "debug lock: none".
* 2

  Build or download firmware

  Build with GitHub Actions (Gecko SDK 4.4.1)  
    
  Push to the repository or trigger the GitHub Actions build workflow. It builds both the 16 KiB A/B OTA bootloader and the 112 KiB application inside the Silicon Labs builder container with Gecko SDK 4.4.1, producing gecko-slide-boot-v\*.bin, gecko-slide-v\*.bin (OTA), and gecko-slide-full-v\*.bin (combined SWD image).
* 3

  Flash the initial combined image

  Flash bootloader + firmware over SWD

  Flash the combined image starting at address 0x00000 (do not flash the OTA-only .bin over SWD, as the application is linked at 0x06000):

  ```
  python ble_probe.py --pack ./SiliconLabs.GeckoPlatform_EFR32FG22_DFP.2025.12.1.pack --flash gecko-slide-full-v2.0.x.bin --watch
  ```

  On boot, the tag draws the 4-color Gecko Slide splash screen and opens its BLE advertising window for 180 seconds.

  ![](./assets/e7f943fb_9988711798298045263.png)
* 4

  Upload images and control over Web Bluetooth

  Connect from the browser PWA and update slides or OTA firmware  
    
  Open <https://steanlab.github.io/gecko-slide/> in Chrome (desktop or Android) or Bluefy (iOS). Tap your phone to the NFC chip to wake the tag and open a 90-second BLE window, then click Connect and select Gecko-XXXX. Convert any image to 720x256 4-color BWRY with dot-gain dithering, upload to any of the 10 flash slots, configure slideshow intervals and EM2 deep sleep, write NFC NDEF records, or perform wireless OTA updates using gecko-slide-v\*.bin after an NFC tap.