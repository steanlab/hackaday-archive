[← К проекту](README.md)

# BOM — ZBee350 & ZBee420: 3.5" BWRY & 4.2" Zigbee ESLs

| component |
|---|
| 1 \| × \| Hanshow Polaris Pro 350EQ-HN (3.50" BWRY ESL) \| PCB HSEL4Q_03_50M_46, 480x232 4-color BWRY (HS-E3.5LE-V4.0), HS9118, 1 MiB (eb6014), FM11NT083V NFC, RGB LED. Front teardown needed. |
| 1 \| × \| Hanshow Stellar-XL-3N@ (E31PA) or Stellar Pro 420R-N (D5LW) \| 4.20&quot; 400x300 BWR ESL with battery-bay pad access (no teardown). E31PA: green HSEL5104_2M_69_01 PCB, TLSR8359 F512ET32, 10-pin NT082C NFC, PC5 reed, USB-UART. D5LW: black HSEL5_04_20M_33 PCB, single HS9118 IC (1 MiB), SSD1683, no reed, SWire. |
| 1 \| × \| RP2040-Zero or Raspberry Pi Pico (v1.6 Bridge) \| Used for wired SWire backup and flashing on Polaris Pro 350EQ-HN and Stellar Pro 420R-N (also supports MicroPython unlock_wipe.py recovery on E31PA). |
| 1 \| × \| USB-to-UART Adapter (3.3 V TTL) \| CH340 or CP2102 wired flasher for the green HSEL5104_2M_69_01 Stellar-XL-3N@ (E31PA) without needing an RP2040 bridge. |
| 1 \| × \| CR2450 3.0 V Lithium Coin Cells \| 350EQ-HN uses 1x CR2450-2P3.0V pack (2 cells in parallel, 1200 mAh). Both 4.2&quot; tags use 2x CR2450-2P3.0V battery bays (4 cells total in parallel pairs). |
| 1 \| × \| Zigbee 3.0 Coordinator \| Any Home Assistant compatible coordinator running Zigbee2MQTT or ZHA. |