[← К проекту](README.md)

# Open1603: Polimaster PM1603 IrDA Web App — Build Instructions

# [Open1603: Polimaster PM1603 IrDA Web App](https://hackaday.io/project/207682-open1603-polimaster-pm1603-irda-web-app)

Control the Polimaster PM1603 dosimeter watch via IrDA from Android or desktop Chrome using WebUSB and a SigmaTel STIr4200 adapter.

[Siarhei Besarab](https://hackaday.io/steanlab)

* 1

  Prepare the SigmaTel STIr4200 IrDA Adapter

  Connect your SigmaTel STIr4200 USB-to-IrDA adapter (VID 0x066F, PID 0x4200, such as the WBT-3052 Rev:2) to an Android smartphone using a USB-OTG cable or USB-C hub. Android Chrome accesses the adapter directly through WebUSB without installing extra drivers. If using Windows, bind the device to the WinUSB driver using Zadig. Avoid generic microcontroller clones based on Cypress CY7C63723, WD969, or KS969 chips, as they do not maintain valid IrDA SIR timing.
* 2

  Host or Open the Open1603 Web App Over HTTPS

  Download index.html from the GitHub repository or open the hosted GitHub Pages link in Chrome (HTTPS or localhost is required by WebUSB). Select your preferred UI language (EN US or RU) and display units (uSv, mSv, mrem, or mR) in the top bar.
* 3

  Put the PM1603 Watch Into PC IR Mode

  Press the left MODE button on the PM1603 watch repeatedly until PC IR exchange mode is selected, then briefly press the right SET button to wake the internal IR transceiver. Aim the IR window of the watch 5 to 15 cm directly in front of the adapter optical lenses. Because the watch exits IR standby after roughly one minute if idle, press SET right before clicking Connect.
* 4

  Connect, Configure, and Export History

  Click Connect Adapter & Find Watch in Chrome and approve the USB permission prompt. The page initializes the STIr4200 at 9600 bps, discovers the watch via XID, negotiates TinyTP up to 115.2 kbps, and loads live telemetry and settings. From the dashboard and settings tabs you can view battery percentage and thresholds, sync the UTC clock, reset accumulated dose, switch watch LCD units, adjust alarms and logging intervals, toggle visible menu screens (bit 3 for PC mode stays locked on automatically), and download all 1000 history records with a dose-rate chart and CSV export. Hold the left MODE button on the watch to exit IR mode manually when finished.
* 5

  Optional: Microcontroller or Flipper Zero Integration

  Built-in 38 kHz Consumer IR receivers cannot receive unmodulated IrDA SIR pulses. To build a standalone microcontroller or Flipper Zero client instead of using the WebUSB app, wire an IrDA SIR transceiver such as a Vishay TFBS4711 or TFDU4101 to an IrDA SIR UART ENDEC (for example USART1 on Flipper Zero GPIO pins 13 and 14, 3.3 V on pin 9, and GND). Follow PROTOCOL.md in the repository to implement 6-slot XID discovery, IrLAP with min turnaround and retransmission, IAS GetValueByClass for IrDA:TinyTP:LsapSel, TinyTP streaming, and the 0x83/0x82 binary register protocol.