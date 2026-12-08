[← К проекту](README.md)

# Файлы и медиа — LibreS3Lite: Open Firmware for Picooc S3 Lite

## Файлы проекта (раздел Files)

| Файл | Описание | Метаданные | Размер |
|---|---|---|---|
| [LICENSE.txt](assets/19f45e12_LICENSE.txt) | Open-source MIT license text for all firmware, scripts, and documentation in this project. plain - 1.06 kB - 12/08/2026 at 10:56 | — | 1.1 KB |
| [home_assistant_package.yaml](assets/406ed4d9_home_assistant_package.yaml) | Drop-in Home Assistant YAML package computing all BIA metrics locally via Jinja2 templates, optional manual waist-to-hip ratio tracking, and two-way Companion App actionable notifications. yaml - 14.16 kB - 12/08/2026 at 10:56 | — | 14.2 KB |
| [mqtt_bia_bridge.py](assets/cccd5de8_mqtt_bia_bridge.py) | Multi-User MQTT BIA Bridge &amp; Auto-Matcher. Background service subscribing to raw scale readings, matching household profiles (+-3.0 / +-1.5 kg and impedance), publishing per-user Home Assistant MQTT Discovery devices, handling two-way assign commands, and forwarding to openScale sync. x-python - 10.73 kB - 12/08/2026 at 10:55 | — | 10.7 KB |
| [picooc_bia.py](assets/8a0350bf_picooc_bia.py) | Standalone Python 3 BIA Calculator. Offline 50 kHz single-frequency body composition engine computing BMI, Body Fat %, Muscle %, Skeletal Muscle %, Water %, Bone Mass, Protein %, Visceral Fat, BMR, Metabolic Age, and Ideal Weight in metric (kg/cm) or imperial (lb/ft-in). x-python - 17.22 kB - 12/08/2026 at 10:54 | — | 17.2 KB |
| [platformio.ini](assets/a19b6d71_platformio.ini) | PlatformIO Build Configuration. Build settings for the onboard ESP8266EX with 4 MB flash (DOUT mode), LittleFS filesystem, PubSubClient, and ArduinoJson dependencies ini - 293.00 bytes - 12/08/2026 at 10:53 | — | 0.3 KB |
| [main.cpp](assets/7be00040_main.cpp) | ESP8266EX Firmware Source Code. Complete Arduino/PlatformIO firmware implementing the dual-MCU UART0 protocol, fast channel-cached Wi-Fi, and web setup/OTA server. cpp - 19.84 kB - 12/08/2026 at 10:52 | — | 19.8 KB |
| [firmware.zip](assets/abe81ad2_firmware.zip) | Pre-built ESP8266EX Firmware Binary (v1.0.0) Ready-to-flash binary compiled in DOUT mode with 9600 8N1 UART0 support, fast static-IP Wi-Fi, LittleFS offline queue, MQTT Auto-Discovery, HTTP Webhook, and SoftAP/OTA portal. x-zip-compressed - 269.09 kB - 12/08/2026 at 10:51 | — | 269.1 KB |
| [BH67F5250_60_70v180.pdf](assets/1d81d27e_BH67F5250_60_70v180.pdf) | BH67F5250/BH67F5260/BH67F5270 Datasheet Adobe Portable Document Format - 3.56 MB - 12/07/2026 at 11:57 | — | 3642.7 KB |
| [Picooc.pdf](assets/82db62c3_Picooc.pdf) | S3 Smart Body Fat Scale Teardown Internal Photos - FCC ID 2ALE7-S3 (<a target="_blank" rel="noopener noreferrer" href="https://fccid.io/2ALE7-S3/Internal-Photos/INT-PHO-4823544">https://fccid.io/2ALE7-S3/Internal-Photos/INT-PHO-4823544</a>) Adobe Portable Document Format - 693.33 kB - 12/06/2026 at 14:06 | — | 693.3 KB |

## Изображения из описания, галереи и логов

| Файл | Размер | Хранилище |
|---|---|---|
| [1754781796643955604.jpg](assets/5a1ab9e6_1754781796643955604.jpg) | 178.2 KB | `git` |
| [2627341796730873825.jpg](assets/68fceec6_2627341796730873825.jpg) | 314.4 KB | `git` |
| [2805691796644462360.jpg](assets/c056e0a9_2805691796644462360.jpg) | 170.3 KB | `git` |
| [4727151796729763108.jpg](assets/b49c4f63_4727151796729763108.jpg) | 524.9 KB | `git` |
| [6992171796644834860.jpg](assets/14df55d0_6992171796644834860.jpg) | 79.8 KB | `git` |
| [738941796645345226.jpg](assets/f32bb290_738941796645345226.jpg) | 346.5 KB | `git` |
| [7568141796644183583.jpg](assets/429a8a5e_7568141796644183583.jpg) | 457.0 KB | `git` |
| [8397301796729917505.jpg](assets/6c79a436_8397301796729917505.jpg) | 483.3 KB | `git` |
| [9319461796645208198.jpg](assets/b5e1048d_9319461796645208198.jpg) | 1045.5 KB | `git` |