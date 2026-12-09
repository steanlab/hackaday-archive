[← К проекту](README.md)

# BOM — LibreS3Lite: Open FW for Picooc S3 Lite Scale

| component |
|---|
| 1 \| × \| Picooc S3 Lite Smart Wi-Fi Scale \| Description: Target hardware (first-generation ESP8266EX Wi-Fi revision, attendMode=6). Provides enclosure, ITO glass 50 kHz BIA electrodes, strain gauges, LED display, and main weighing board. |
| 1 \| × \| ESP8266EX Wi-Fi SoC (onboard) \| Description: Built-in 2.4 GHz Wi-Fi SoC (26 MHz crystal, no BLE) acting as network modem over 9600 8N1 UART0 (GPIO1 TX, GPIO3 RX) with debug console on GPIO2 (115200 8N1). |
| 1 \| × \| EON / cFeon EN25Q32 4 MB SPI Flash (onboard) \| Built-in 32 Mbit SPI flash (JEDEC ID 0x1c 0x3016, status 0x0002 unlocked). Stores custom firmware and LittleFS offline queue. Use DOUT flash mode when building. |
| 1 \| × \| Holtek BH67F525x / BH67F276x class MCU (onboard) \| Built-in LQFP48 main weighing MCU (laser marking B851K008EG2 / A1) with GND/PA0/PA2/VDD ICP header. Handles 24-bit load-cell ADC, 50 kHz BIA, display, and power gating. Leave untouched. |
| 4 \| × \| Half-Bridge Strain Gauges & ITO Glass Electrodes \| Four corner load cells wired as a Wheatstone bridge plus four through-glass ITO electrode pads for single-frequency 50 kHz foot-to-foot impedance sensing. |
| 4 \| × \| AAA 1.5 V Batteries \| Stock 6.0 V battery pack powering the main board and regulated 3.3 V rail for ESP8266EX. Custom static-IP firmware cuts Wi-Fi awake time to ~1.2 s per weigh-in. |
| 1 \| × \| 3.3 V USB-to-UART Serial Adapter \| Used once for initial 4 MB stock flash backup, live GPIO2 log capture, and flashing custom firmware via GPIO1/GPIO3 with GPIO0 pulled to GND. |