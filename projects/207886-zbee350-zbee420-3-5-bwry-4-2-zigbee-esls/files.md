[← К проекту](README.md)

# Файлы и медиа — ZBee350 & ZBee420: 3.5" BWRY & 4.2" Zigbee ESLs

## Файлы проекта (раздел Files)

| Файл | Описание | Метаданные | Размер |
|---|---|---|---|
| [polaris_420q_all_plate.stl](assets/c881a2ba_polaris_420q_all_plate.stl) | Combined print plate containing the main cradle and all four interchangeable inserts oriented flat on the bed for single-job slicing Standard Tesselated Geometry - 826.84 kB - 12/29/2026 at 18:30 | — | 826.8 KB |
| [polaris_420q_insert_slot.stl](assets/cf018b14_polaris_420q_insert_slot.stl) | Optional single-slot routing template for cutting one 3.2 mm wide access window across the pad row instead of drilling four separate holes Standard Tesselated Geometry - 90.12 kB - 12/29/2026 at 18:30 | — | 90.1 KB |
| [polaris_420q_insert_pogo.stl](assets/45af43a9_polaris_420q_insert_pogo.stl) | Four-pin programming insert aligned to NRST, SWS, VCC, and GND, sized at 11.0 mm total height for standard 16.5 mm P50 or P75 pogo pins. Standard Tesselated Geometry - 151.45 kB - 12/29/2026 at 18:30 | — | 151.4 KB |
| [polaris_420q_insert_drill_b.stl](assets/8e9e269d_polaris_420q_insert_drill_b.stl) | Second keyed drilling insert holding two metal guide bushings spaced 4.5 mm apart for the SWS and GND pads. Standard Tesselated Geometry - 184.65 kB - 12/29/2026 at 18:30 | — | 184.7 KB |
| [polaris_420q_insert_drill_a.stl](assets/85ba3e2e_polaris_420q_insert_drill_a.stl) | First keyed drilling insert holding two metal guide bushings spaced 9.0 mm apart for the NRST and VCC pads. Standard Tesselated Geometry - 145.98 kB - 12/29/2026 at 18:30 | — | 146.0 KB |
| [diag_350.py](assets/bf7e5a03_diag_350.py) | Safe non-destructive SWire diagnostic tool for 3.5&quot; Polaris Pro 350EQ-HN (HSEL4Q_03_50M_46) to detect cracked-glass pin shorts (PA1/PB6/PB7 via areg 0xBD) and verify JD7966x SPI responses (0x70, 0x71, 0x40). x-python - 7.83 kB - 12/22/2026 at 19:44 | — | 7.8 KB |
| [restore_wf_350.py](assets/c62a1bee_restore_wf_350.py) | Donor 12 KiB external waveform (0x0F8000..0x0FAFFF) transplant utility for unprovisioned 350EQ-HN tags with a windowed SPI firewall protecting factory sectors. x-python - 8.58 kB - 12/22/2026 at 19:40 | — | 8.6 KB |
| [unlock_wipe.py](assets/33f7df00_unlock_wipe.py) | Raspberry Pi Pico MicroPython UART-SWire recovery script to wake flash (0xAB), clear 16-bit SR1/SR2 protection, and erase all three KNLT BootROM slots (0x00000, 0x20000, 0x40000) without touching calibration. x-python - 2.21 kB - 12/22/2026 at 19:31 | — | 2.2 KB |
| [nebular_debug_350.py](assets/98d315c6_nebular_debug_350.py) | RP2040-Zero 1 MiB SWire flasher and dual-snapshot backup tool for 3.5&quot; Polaris Pro 350EQ-HN enforcing a strict &lt; 0x78000 SPI write guard and automatic rollback. x-python - 35.75 kB - 12/22/2026 at 19:22 | — | 35.8 KB |
| [flash_zbee.py](assets/ff3a056d_flash_zbee.py) | RP2040-Zero SWire programmer for 4.2&quot; Hanshow 420R-N (1 MiB eb6014) and XL-3N@ (512 KiB) handling DTR+RTS reset, 0xAB wake, PIO MSPI 0x0d=0x0a reads, 16-bit 0x407C unlock, and SHA-256 verification. x-python - 12.11 kB - 12/22/2026 at 19:22 | — | 12.1 KB |
| [pico_epd_scan.py](assets/94f99bea_pico_epd_scan.py) | MicroPython script for Raspberry Pi Pico to test RAM 0x24/0x27, read 0x2E/0x2D/0x2F/0x1B/0x35, and perform the 0x00..0xFF PULL_UP/PULL_DOWN register scan. x-python - 3.92 kB - 12/22/2026 at 14:46 | — | 3.9 KB |

## Изображения из описания, галереи и логов

| Файл | Размер | Хранилище |
|---|---|---|
| [1127641797965651280.jpg](assets/74ea03d3_1127641797965651280.jpg) | 147.9 KB | `git` |
| [1339331797964389576.jpg](assets/299d7f96_1339331797964389576.jpg) | 25.1 KB | `git` |
| [2025621797964410078.jpg](assets/a8def437_2025621797964410078.jpg) | 766.6 KB | `git` |
| [2840521797950720195.jpg](assets/51c408da_2840521797950720195.jpg) | 130.9 KB | `git` |
| [2903321797963513615.jpg](assets/c7c15050_2903321797963513615.jpg) | 27.2 KB | `git` |
| [3184511797960199578.jpg](assets/a99cac9e_3184511797960199578.jpg) | 365.5 KB | `git` |
| [3302261797961326426.jpg](assets/bd0eea83_3302261797961326426.jpg) | 147.9 KB | `git` |
| [3362251797961253997.jpg](assets/908efb7d_3362251797961253997.jpg) | 947.3 KB | `git` |
| [3516351797950770757.jpg](assets/4c94e542_3516351797950770757.jpg) | 622.6 KB | `git` |
| [473431797950777187.jpg](assets/301c008d_473431797950777187.jpg) | 475.8 KB | `git` |
| [4973461797964429001.jpg](assets/fe294ace_4973461797964429001.jpg) | 27.2 KB | `git` |
| [525771798569762924.jpg](assets/ba9a962c_525771798569762924.jpg) | 675.4 KB | `git` |
| [5716421797965522626.jpg](assets/d9c16037_5716421797965522626.jpg) | 1352.9 KB | `git` |
| [6604871797960239942.jpg](assets/5cf8a965_6604871797960239942.jpg) | 425.2 KB | `git` |
| [7246121798540917062.jpg](assets/8a71f4d5_7246121798540917062.jpg) | 411.6 KB | `git` |
| [7295751797964751310.jpg](assets/530a123f_7295751797964751310.jpg) | 732.4 KB | `git` |
| [7302581797965959737.jpg](assets/5f7d52f8_7302581797965959737.jpg) | 411.3 KB | `git` |
| [741961797962613419.jpg](assets/f14fb220_741961797962613419.jpg) | 1352.9 KB | `git` |
| [803961797963836416.jpg](assets/e83a322c_803961797963836416.jpg) | 766.6 KB | `git` |
| [8412411797961892155.jpg](assets/ada1465d_8412411797961892155.jpg) | 771.8 KB | `git` |
| [8472451798569505986.jpg](assets/7d30b331_8472451798569505986.jpg) | 89.9 KB | `git` |
| [8482581798570157099.jpg](assets/125e0405_8482581798570157099.jpg) | 390.8 KB | `git` |
| [8494101797950647394.png](assets/706e888e_8494101797950647394.png) | 1301.2 KB | `git` |
| [8658941797950663655.jpg](assets/5a69a6df_8658941797950663655.jpg) | 119.9 KB | `git` |
| [8817691797964208190.jpg](assets/42df837b_8817691797964208190.jpg) | 732.4 KB | `git` |
| [913611797965558946.jpg](assets/3f7ccdbc_913611797965558946.jpg) | 947.3 KB | `git` |
| [9903921797964715655.jpg](assets/4fb9507b_9903921797964715655.jpg) | 771.8 KB | `git` |