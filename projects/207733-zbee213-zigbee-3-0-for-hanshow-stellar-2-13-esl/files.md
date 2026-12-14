[← К проекту](README.md)

# Файлы и медиа — ZBee213: Zigbee 3.0 for Hanshow Stellar 2.13 ESL

## Файлы проекта (раздел Files)

| Файл | Описание | Метаданные | Размер |
|---|---|---|---|
| [ZBee213-v0.4.0-prebuilt.zip](assets/cc1433ea_ZBee213-v0.4.0-prebuilt.zip) | Prebuilt ZBee213 v0.4.0 firmware binaries (.bin for wired RP2040 flashing) and Zigbee OTA images (.zigbee) for all three 250x122 BWR variants: JD79656 (0x8213), SSD1680 (0x8214), and UC8151/UC8252 (0x8215), with SHA256SUMS.txt. Check GitHub Releases for newer builds. x-zip-compressed - 713.20 kB - 12/14/2026 at 13:06 | — | 713.2 KB |
| [zbee213_ha_blueprints.zip](assets/fdb2aa19_zbee213_ha_blueprints.zip) | Ready-to-import Home Assistant automation blueprints for ZBee213: adaptive 1-to-4 tile dashboard, smart sensor display with hysteresis, binary alert banner with LED flash, and NFC tap toggle handler. x-zip-compressed - 6.11 kB - 12/14/2026 at 13:05 | — | 6.1 KB |
| [quirk_zbee213.py](assets/dcbaaa92_quirk_zbee213.py) | Home Assistant ZHA custom quirk for ZBee213. Maps cluster 0xFC00 controls (layout, icon ID, accent, notify LED, invert, rotation), panel diagnostic sensors, and outgoing NFC toggle events. x-python - 4.42 kB - 12/14/2026 at 13:03 | — | 4.4 KB |
| [flash_zbee213.py](assets/adf8f1b6_flash_zbee213.py) | Bidirectional RP2040-Zero SWire backup, controller auto-detection, and verified flashing tool. Performs mandatory dual 512 KiB readback, wakes flash with 0xAB, unlocks 16-bit SR1+SR2 (0x407C), clears legacy NV regions, protects upper factory calibration (&gt;= 0x78000), and verifies full 512 KiB post-write readback. x-python - 31.01 kB - 12/14/2026 at 13:03 | — | 31.0 KB |
| [zbee213.mjs](assets/55000f4f_zbee213.mjs) | Zigbee2MQTT 2.x external converter for ZBee213. Exposes all 7 display layouts on cluster 0xFC00 (including adaptive dashboard and LZ4 custom_image upload), 0/90/180/270 rotation, 32 inline icons, RGB notify_led, battery reporting, NFC toggle action, and Zigbee OTA support. x-javascript - 19.33 kB - 12/14/2026 at 13:02 | — | 19.3 KB |
| [flashing_2.png](assets/65996095_flashing_2.png) | Verified ZBee213 flashing run (--apply): 0xAB Deep Power-Down wake, 16-bit SR1+SR2 unlock (0x002c -&gt; 0x0000), stale NV sector wipe below 0x78000, sector-0-last programming, and full 512 KiB post-write readback check (~6 min 30 s total). Portable Network Graphics (PNG) - 261.35 kB - 12/12/2026 at 17:16 | — | 261.3 KB |
| [flashing_1.jpg](assets/0f466610_flashing_1.jpg) | Mandatory dual 512 KiB factory backup and automatic controller detection via flash_zbee213.py (backup-only mode). Shows 0x7A000 panel geometry inspection, controller signature matching, and ~50 s read speed per 512 KiB pass over RP2040 SWire. JPEG Image - 485.75 kB - 12/12/2026 at 17:16 | — | 485.8 KB |
| [zbee213_wiring.png](assets/fddafb34_zbee213_wiring.png) | Wiring diagram between Waveshare RP2040-Zero (running hanshow_pio_bridge.uf2 v1.6) and the Hanshow 2.13-inch ESL programming pads, showing the 1 kOhm series resistor on GP0 to SWS, direct GP1 sense wire, GP2 reset, and 3.3 V power rules. Portable Network Graphics (PNG) - 31.68 kB - 12/12/2026 at 17:07 | — | 31.7 KB |

## Изображения из описания, галереи и логов

| Файл | Размер | Хранилище |
|---|---|---|
| [16781797095841730.jpg](assets/2182984e_16781797095841730.jpg) | 154.9 KB | `git` |
| [2473871797251789915.jpg](assets/c86174d6_2473871797251789915.jpg) | 677.3 KB | `git` |
| [3410111797095311673.png](assets/b338cde7_3410111797095311673.png) | 33.3 KB | `git` |
| [4792831797253116183.jpg](assets/fe3be8e4_4792831797253116183.jpg) | 219.7 KB | `git` |
| [5030321797252230606.jpg](assets/4f118519_5030321797252230606.jpg) | 771.4 KB | `git` |
| [8768471797252854097.jpg](assets/6bb23ca3_8768471797252854097.jpg) | 190.6 KB | `git` |