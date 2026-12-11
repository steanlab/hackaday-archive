# Open1603: Polimaster PM1603 IrDA Protocol & Web Companion

Open1603 provides an open IrDA protocol reference and a standalone browser-based WebUSB application for reading data and configuring the Polimaster PM1603 radiation dosimeter watch. For background on Polimaster watch hardware and its infrared design, see the Russian review on [Habr](https://habr.com/ru/articles/467661/).

## Why This Project Exists

The Polimaster PM1603 is an unusual piece of hardware: a compact wristwatch that stays on your arm all day while housing a silicone-potted, IP67-rated dosimeter running for months on a standard coin cell. Unlike pocket gadgets, it measures from background levels up to 5 or 10 Sv/h (depending on hardware revision) and keeps a 1000-event log of dose rates, threshold alarms, and battery voltage.

While the watch hardware itself is built to last for decades, its only interface is 2000s-era IrDA, and the official desktop software (Personal Dose Tracker) creates several practical obstacles on modern systems:

| Limitation in Legacy Software | Practical Impact |
| :--- | :--- |
| Windows-only .NET 4.0 desktop app | No support for Android, Linux, or macOS |
| Mandatory MySQL Server and `rdt` database | Requires setting up a local SQL server with `admin` credentials just to read logs or change a threshold |
| Legacy `AF_IRDA` kernel stack | Built-in IrDA was removed or hidden in modern Windows 10 and 11 builds, often forcing users onto old Windows 7 VMs |
| Discontinued recommended dongle | Official support suggests the scarce ACTiSYS ACT-IR4002US adapter |
| Heavy multi-device bundle | Ships large reporting frameworks and drivers for unrelated instruments to manage one watch |

Open1603 removes that bottleneck with a clean specification in [PROTOCOL.md](PROTOCOL.md) and a single-file `index.html` WebUSB tool that works directly in Chrome on Android (via USB-OTG) or desktop browsers.

## Live Web App (GitHub Pages)

Open the hosted `index.html` page in Chrome on Android with a USB-OTG cable or in desktop Chrome/Edge. Because the page communicates directly over **WebUSB**, it targets **SigmaTel STIr4200** USB-to-IrDA bridges (`VID: 0x066F`, `PID: 0x4200`, such as the `WBT-3052 Rev:2`). Android Chrome accesses the bridge directly without extra drivers, while Windows requires binding the adapter to `WinUSB`.

The web interface supports multi-unit conversion (`uSv`, `mSv`, `mrem`, `mR`) independently of the watch LCD unit setting, real-time battery percentage and threshold status, local/UTC clock synchronization, full alarm and watch menu configuration, 1000-record history graphing, CSV export, and a bilingual English/Russian UI.

## Watch Pairing Instructions

Press the left `MODE` button repeatedly until the watch selects PC IR exchange mode, then briefly press the right `SET` button to wake the IR transceiver. Position the watch IR window 5 to 15 cm in front of the IrDA adapter. The watch leaves IR standby automatically after roughly one minute of inactivity, or you can hold the left `MODE` button to exit manually.

## Compatible IrDA Hardware

PM1603 watches communicate over standard IrDA SIR (9600 bps XID discovery, negotiating up to 115.2 kbps) using IrLMP and TinyTP without IrCOMM. Bridges built on the chipsets below offer reliable IrDA 1.3 and Linux support (and also work with Polar watches and trackers).

| Interface | Chipset | Known Compatible Adapters |
| :--- | :--- | :--- |
| USB to IrDA | KC Technologies IRXpress KC82C180 | Tekram iRmate IR-410U, ACTiSYS ACT-IR200U |
| USB to IrDA | Sigmatel STIr4116 / STIr4200 / STIr4210 / STIr4220 | Deltron U2 IrDA, ACTiSYS ACT-IR2000UL, ACT-IR4000US, ACT-IR4002US, ACT-IR4010U, ACT-IR4020U |
| USB to IrDA | Moschip MCS7780 / MCS7781 / MCS7784 | ACTiSYS MosChip FR01U |
| RS232 to IrDA | HP HSDL-7000, Vishay TOIM3232 / TOIM4232, ACTiSYS ACT IR220VACF | ACTiSYS ACT-IR220L+ |

Avoid inexpensive microcontroller-based USB-IrDA clones built around `Cypress CY7C63723`, `WD969`, or `KS969` chips, which fail SIR timing requirements or lack stable drivers. Fake dongles can often be spotted by a sparse PCB carrying only a generic MCU, a crystal oscillator, and an IR receiver. Note that the Linux kernel removed built-in `AF_IRDA` sockets in kernel 4.17, so modern Linux and embedded setups require a userspace IrDA stack or a microcontroller implementation.

## Embedded and Flipper Zero Notes

Consumer IR receivers (38 kHz demodulators such as the `TSOP-75338TR` inside the Flipper Zero) cannot receive unmodulated IrDA pulses. Microcontroller integrations require an IrDA SIR transceiver such as a Vishay `TFBS4711` or `TFDU4101` connected to an IrDA SIR UART ENDEC (for example, `USART1` on the Flipper Zero STM32WB55 via GPIO pins 13 and 14) with a software IrLAP, IrLMP, IAS, and TinyTP stack.

## License and Disclaimer

This project is licensed under the **GNU General Public License v3.0** (see [LICENSE](LICENSE)).

Open1603 is an independent community project provided as is for educational and interoperability purposes. It is not certified for life-safety or regulatory radiation protection applications. Always verify critical alarm thresholds and device settings directly on the watch screen.
