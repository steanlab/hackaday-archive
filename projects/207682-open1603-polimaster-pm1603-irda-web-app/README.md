[← Все проекты](../../index.md)

# Open1603: Polimaster PM1603 IrDA Web App

![Open1603: Polimaster PM1603 IrDA Web App](./assets/386ba3ef_7769951796918627347.jpg)

- **Original URL**: https://hackaday.io/project/207682-open1603-polimaster-pm1603-irda-web-app
- **Summary**: The Polimaster PM1603 is a silicone-potted, IP67-rated wristwatch dosimeter built to handle anything from background radiation up to 5 or 10 Sv/h while running for months on a coin cell. Its hardware refuses to age, yet its only interface is 2000s-era IrDA locked to legacy Windows software and a MySQL server. Open1603 replaces that legacy setup with a clean IrDA TinyTP protocol reference and a single-file WebUSB app that runs directly in Android Chrome over USB-OTG (or desktop Chrome/Edge) with SigmaTel STIr4200 adapters like the WBT-3052. Features include live dose and battery diagnostics, multi-unit conversion (uSv, mSv, mrem, mR), clock sync, alarm thresholds, watch menu toggles, and 1000-record history graphing with CSV export. Notes on compatible IrDA chips and microcontroller integration are also included.
- **Tags**: `Software`, `ongoing project`, `Open1603`, `Polimaster`, `PM1603`, `dosimeter`, `Geiger counter`, `radiation`, `irda`, `WEBUSB`, `STIr4200`, `TinyTP`, `Android`

## Links

- [Live Web App (GitHub Pages)](https://steanlab.github.io/open-pm1603/)
- [GitHub Repo & Protocol Spec](https://github.com/steanlab/open-pm1603)
- [Tech review (in Russian)](https://habr.com/ru/articles/467661/)
- [Reddit Discussion (r/Radiation)](https://www.reddit.com/r/Radiation/comments/1yhkme9/giving_a_20yearold_ip67_radiation_watch_a_second/)

**Разделы**: [Инструкции по сборке](instructions.md) | [Компоненты (BOM)](bom.md) | [Файлы и медиа](files.md)

## Details

# Project Details

For [Open1603: Polimaster PM1603 IrDA Web App](https://hackaday.io/project/207682)

Control the Polimaster PM1603 dosimeter watch via IrDA from Android or desktop Chrome using WebUSB and a SigmaTel STIr4200 adapter.

[Siarhei Besarab](https://hackaday.io/steanlab)

## THE PROBLEM

The Polimaster PM1603 is a rugged, silicone-potted IP67 wristwatch dosimeter capable of measuring from background levels up to 5 or 10 Sv/h while storing 1000 timestamped events on a single coin-cell battery. Because the watch has no wired ports, all log readout and configuration depend on standard IrDA SIR (9600 to 115200 bps) over TinyTP without IrCOMM.

On modern devices, talking to the watch was painfully inconvenient: legacy vendor software runs only on Windows, forces users to install a local MySQL server with an rdt database, and relies on the legacy AF\_IRDA stack removed from newer Windows and Linux kernels.

## THE SOLUTION: OPEN1603

Open1603 documents the binary IrDA protocol and provides a standalone single-file web application (index.html) that speaks directly to SigmaTel STIr4200 USB-to-IrDA adapters (VID 0x066F, PID 0x4200, tested with WBT-3052 Rev:2) over WebUSB. Plug the adapter into an Android phone with a USB-OTG cable, open the page in Chrome, and configure the watch without installing native apps, root, or databases.

## FEATURES

- Live telemetry: serial number, manufacturing date, firmware string, battery percentage and ADC thresholds, accumulated dose, dose rate, and local/UTC clock sync  
- Multi-unit display and input conversion: switch freely between uSv, mSv, mrem, and mR in the browser while independently setting watch LCD units  
- Full settings editor: dose and rate alarms, button dose-reset lock, logging interval (1 to 1440 min), cyclic vs. linear buffer, and watch menu screen visibility  
- History viewer: downloads all 1000 records, plots dose-rate history, filters events, and exports CSV

## WATCH PAIRING

1. Press the left MODE button until PC IR exchange mode is selected.  
2. Briefly press the right SET button to wake the transceiver.  
3. Hold the watch IR window 5 to 15 cm in front of the IrDA adapter.  
4. Click Connect in the browser (the watch times out after roughly 1 minute if idle).

## COMPATIBLE HARDWARE AND MCU NOTES

Verified IrDA adapters use KC82C180, SigmaTel STIr4116/4200/4210/4220, Moschip MCS7780/7781/7784, HP HSDL-7000, Vishay TOIM3232/4232, or ACTiSYS ACT IR220VACF chipsets. Avoid microcontroller clones using Cypress CY7C63723, WD969, or KS969 chips.

For Flipper Zero or microcontroller integrations, 38 kHz Consumer IR receivers cannot read IrDA pulses. Use a dedicated IrDA SIR transceiver (Vishay TFBS4711 or TFDU4101) wired to an IrDA-capable UART (such as STM32WB55 USART1 on Flipper Zero GPIO pins 13 and 14) with a TinyTP/IrLAP stack.

## LINKS

GitHub Repository: <https://github.com/steanlab/open-pm1603>  
Live Web App: [https://steanlab.github.io/open-pm1603/](https://YOUR_USER.github.io/open1603/)  
Background Hardware Review (RU): <https://habr.com/ru/articles/467661/>

## Gallery

![](./assets/6f73e853_4234811796919799241.jpg)
![](./assets/0ac18fda_5075441796914628112.jpg)
![](./assets/521f3415_6161591796918976679.jpg)
![](./assets/386ba3ef_7769951796918627347.jpg)
![](./assets/c42d2c6d_8043131796918984147.jpg)
