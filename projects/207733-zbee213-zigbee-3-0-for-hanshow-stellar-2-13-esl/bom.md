[← К проекту](README.md)

# BOM — ZBee213: Zigbee 3.0 for Hanshow Stellar 2.13 ESL

| component |
|---|
| 1 \| × \| Hanshow Stellar Pro-213R-N-E4LW or Stellar-M3N-E31HA ESL Tag \| 2.13-inch (250x122) black-white-red e-paper shelf label based on Telink TLSR8359 with 512 KiB SPI flash, RGB LED, and NFC tag IC (JD79656, SSD1680, and UC8151/UC8252 glass revisions). |
| 1 \| × \| Waveshare RP2040-Zero (or Raspberry Pi Pico) \| Bidirectional USB-to-SWire programmer running hanshow_pio_bridge.uf2 v1.6. Required for verified 512 KiB backups, 16-bit SPI status unlocking, and full readback verification. |
| 1 \| × \| 1 kOhm Through-Hole or SMD Resistor \| Connected in series between RP2040-Zero GP0 and the tag SWS pad for bidirectional SWire signaling alongside GP1 directly on SWS. |
| 1 \| × \| 3.0 V Lithium Coin Cell (CR2450 or CR2430) \| Powers the tag in standalone operation. Always remove all batteries before connecting programmer wires to avoid back-feeding 3.3 V into primary cells. |
| 1 \| × \| Zigbee 3.0 Coordinator (Zigbee2MQTT 2.x or Home Assistant ZHA) \| Zigbee2MQTT 2.x (recommended for full custom image support) or Home Assistant ZHA. |