[← К проекту](README.md)

# Файлы и медиа — LibreS3Lite: Open FW for Picooc S3 Lite Scale

## Файлы проекта (раздел Files)

| Файл | Описание | Метаданные | Размер |
|---|---|---|---|
| [firmware.bin](assets/66b48549_firmware.bin) | Prebuilt LibreS3Lite v1.1.0 binary (firmware.bin) for ESP8266EX (4 MB flash, DOUT mode), ready for initial esptool flashing or web OTA updates via /update. octet-stream - 390.22 kB - 12/08/2026 at 23:31 | — | 390.2 KB |
| [home_assistant_bridge_automations.yaml](assets/cb3a5381_home_assistant_bridge_automations.yaml) | Optional Home Assistant Companion App push notification automations for the MQTT BIA bridge, allowing one-tap profile assignment or guest discard on ambiguous weigh-ins. yaml - 1.91 kB - 12/08/2026 at 23:30 | — | 1.9 KB |
| [home_assistant_package.yaml](assets/406ed4d9_home_assistant_package.yaml) | Standalone single-user Home Assistant YAML package computing full BIA body composition metrics, status grades, and metabolic age natively from raw scale MQTT data via Jinja2 templates. yaml - 22.14 kB - 12/08/2026 at 23:28 | — | 22.1 KB |
| [mqtt_bia_bridge.py](assets/cccd5de8_mqtt_bia_bridge.py) | Multi-user MQTT BIA bridge with weight/impedance profile matching, birth_date support, disk-backed unassigned queue, Home Assistant MQTT Discovery sensors and select controls, and openScale sync export. x-python - 18.99 kB - 12/08/2026 at 23:28 | — | 19.0 KB |
| [picooc_bia.py](assets/8a0350bf_picooc_bia.py) | Standalone Python 3 BIA calculator implementing the European/White algorithm branch, computing BMI, body fat, muscle, water, bone mass, visceral fat, BMR, metabolic age, and zone grades (metric and imperial). x-python - 19.55 kB - 12/08/2026 at 23:28 | — | 19.6 KB |
| [main.cpp](assets/7be00040_main.cpp) | ESP8266EX firmware (v1.1.0) handling the 9600 baud UART0 weighing MCU protocol, fast Wi-Fi, Captive Portal setup, LAN OTA via MQTT, CRC-checked LittleFS offline queue, HA MQTT Discovery, and HTTP webhooks. cpp - 39.87 kB - 12/08/2026 at 23:26 | — | 39.9 KB |
| [LICENSE.txt](assets/19f45e12_LICENSE.txt) | Open-source MIT license text for all firmware, scripts, and documentation in this project. plain - 1.06 kB - 12/08/2026 at 10:56 | — | 1.1 KB |
| [platformio.ini](assets/a19b6d71_platformio.ini) | PlatformIO Build Configuration. Build settings for the onboard ESP8266EX with 4 MB flash (DOUT mode), LittleFS filesystem, PubSubClient, and ArduinoJson dependencies ini - 293.00 bytes - 12/08/2026 at 10:53 | — | 0.3 KB |
| [BH67F5250_60_70v180.pdf](assets/1d81d27e_BH67F5250_60_70v180.pdf) | BH67F5250/BH67F5260/BH67F5270 Datasheet Adobe Portable Document Format - 3.56 MB - 12/07/2026 at 11:57 | — | 3642.7 KB |
| [Picooc.pdf](assets/82db62c3_Picooc.pdf) | S3 Smart Body Fat Scale Teardown Internal Photos (FCC ID 2ALE7-S3) Adobe Portable Document Format - 693.33 kB - 12/06/2026 at 14:06 | — | 693.3 KB |

## Изображения из описания, галереи и логов

| Файл | Размер | Хранилище |
|---|---|---|
| [1754781796643955604.jpg](assets/5a1ab9e6_1754781796643955604.jpg) | 203.2 KB | `git` |
| [2627341796730873825.jpg](assets/68fceec6_2627341796730873825.jpg) | 339.7 KB | `git` |
| [2805691796644462360.jpg](assets/c056e0a9_2805691796644462360.jpg) | 170.3 KB | `git` |
| [4727151796729763108.jpg](assets/b49c4f63_4727151796729763108.jpg) | 524.9 KB | `git` |
| [6992171796644834860.jpg](assets/14df55d0_6992171796644834860.jpg) | 79.8 KB | `git` |
| [738941796645345226.jpg](assets/f32bb290_738941796645345226.jpg) | 346.5 KB | `git` |
| [7568141796644183583.jpg](assets/429a8a5e_7568141796644183583.jpg) | 423.1 KB | `git` |
| [8397301796729917505.jpg](assets/6c79a436_8397301796729917505.jpg) | 483.3 KB | `git` |
| [9319461796645208198.jpg](assets/b5e1048d_9319461796645208198.jpg) | 1045.5 KB | `git` |