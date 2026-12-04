[← К проекту](README.md)

# BOM — Zbee154

| component |
|---|
| 1 \| × \| Hanshow Nebular 154 ESL (Pro 154Q-N, Plus 154Q-N, or 154R-N) \| Surplus 1.54-inch four-color (BWRY) e-paper shelf label with Telink TLSR8359 SoC and NFC |
| 1 \| × \| USB-to-UART adapter \| Used once for initial wired flashing via the SWS and NRST pads (later updates use Zigbee OTA) |
| 1 \| × \| Zigbee 3.0 Coordinator \| Any ZHA or Zigbee2MQTT coordinator (tested with an ESP32-C6 running busware firmware) |
| 1 \| × \| Raspberry Pi Pico (RP2040) (Optional) \| Optional recovery tool running MicroPython (unlock_wipe.py) to clear SPI flash locks or unbrick tags stuck in deep sleep. |
| 1 \| × \| 470–1000 ohm Resistor (Optional) \| Recommended in series on TXD -&gt; SWS during bench testing since PA7 is shared with the active-low blue LED |