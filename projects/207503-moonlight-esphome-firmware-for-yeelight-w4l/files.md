[← К проекту](README.md)

# Файлы и медиа — Moonlight: ESPHome Firmware for Yeelight W4L

## Файлы проекта (раздел Files)

| Файл | Описание | Метаданные | Размер |
|---|---|---|---|
| [w4l-efuse-summary-lamp2-redacted.txt](assets/1ff3ee98_w4l-efuse-summary-lamp2-redacted.txt) | Read-only eFuse summary of the second bulb. DISABLE_APP_CPU is set, so the chip is single core, and the stored MAC CRC (0x95) differs from the calculated one (0xaa). The MAC and the factory data bytes are hidden. Nothing was burned. plain - 7.67 kB - 12/01/2026 at 16:56 | — | 7.7 KB |
| [w4l-mac-crc-bootloop-log.txt](assets/ac0905fa_w4l-mac-crc-bootloop-log.txt) | UART log of the ESPHome build crashing in a boot loop on the W4L bulb. The factory MAC checksum in eFuse is invalid, so ESP-IDF 5.5 aborts in esp_phy_load_cal_and_init. This is the problem that the MAC CRC bypass option solves plain - 11.17 kB - 12/01/2026 at 16:55 | — | 11.2 KB |
| [w4l-esptool-chip-info.txt](assets/b39b6c07_w4l-esptool-chip-info.txt) | esptool output for the ESP32 in the bulb: revision v1.0, single core, 240 MHz, 40 MHz crystal. The MAC address is hidden plain - 502.00 bytes - 12/01/2026 at 16:55 | — | 0.5 KB |
| [secrets.yaml.example](assets/3f78ddb2_secrets.yaml.example) | Template of the secrets file for a local build. Every key is explained, including how to make the API key. example - 1.04 kB - 12/01/2026 at 16:23 | — | 1.0 KB |
| [w4l_light-component.zip](assets/953db124_w4l_light-component.zip) | The ESPHome light component for the W4L bulb. It holds the colour temperature table, the RGB to LED matrix, the minimum brightness handling and the pure blue mode. The maths in w4l_math.h has no ESPHome dependency and is easy to reuse in other firmware. x-zip-compressed - 4.70 kB - 12/01/2026 at 16:22 | — | 4.7 KB |
| [uart-log-example.txt](assets/16834660_uart-log-example.txt) | UART boot log of the stock Yeelight firmware at 115200 baud with the esptool chip and flash info. Device id and MAC address are hidden. This is the stock firmware, not the ESPHome build. plain - 1.64 kB - 12/01/2026 at 15:51 | — | 1.6 KB |

## Изображения из описания, галереи и логов

| Файл | Размер | Хранилище |
|---|---|---|
| [5052111796141587571.jpg](assets/7b44e2cb_5052111796141587571.jpg) | 638.7 KB | `git` |
| [6498081796138699526.jpg](assets/d046eb82_6498081796138699526.jpg) | 499.8 KB | `git` |
| [9717411796139102331.jpg](assets/22e2db22_9717411796139102331.jpg) | 443.0 KB | `git` |
| [5052111796141587571.jpg](assets/17a3dc8c_5052111796141587571.jpg) | 638.7 KB | `git` |