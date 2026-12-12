[← К проекту](README.md)

# BOM — Zbee154

| component |
|---|
| 1 \| × \| Hanshow Nebular 154/154R-N, Stellar Pro-154R-N-E4HW, or Polaris Pro-160SQ-NP ESL Surplus 1.54-inch or 1.60-inch (BWRY or BWR) e- \| Surplus 1.54-inch four-color (BWRY) e-paper shelf label with Telink TLSR8359 SoC and NFC |
| 1 \| × \| USB-to-UART adapter \| 3.3 V USB-to-UART adapter (for older Nebular 154 tags, while locked Stellar/Polaris/Nebular 154R-N batches need the RP2040 programmer below) |
| 1 \| × \| Zigbee 3.0 Coordinator \| Any ZHA or Zigbee2MQTT coordinator (tested with an ESP32-C6 running busware firmware) |
| 1 \| × \| Raspberry Pi Pico (RP2040) (Optional) \| Recommended programmer (Waveshare RP2040-Zero / Raspberry Pi Pico) with <a target="_blank" rel="noopener noreferrer" href="https://github.com/gerard780/hanshow-rp2040-programmer">https://github.com/gerard780/hanshow-rp2040-programmer</a> v1.6 + tools/flash_zbee.py for locked 0xEB6013 tags, or MicroPython unlock_wipe.py recovery. |
| 1 \| × \| 470–1000 ohm Resistor (Optional) \| 1 kOhm resistor in series on GP0 -&gt; SWS for the bidirectional RP2040 programmer (also protects PA7 when the active-low blue LED turns on). |