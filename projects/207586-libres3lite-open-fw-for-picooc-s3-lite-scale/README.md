[← Все проекты](../../index.md)

# LibreS3Lite: Open FW for Picooc S3 Lite Scale

![LibreS3Lite: Open FW for Picooc S3 Lite Scale](./assets/5a1ab9e6_1754781796643955604.jpg)

- **Original URL**: https://hackaday.io/project/207586-libres3lite-open-fw-for-picooc-s3-lite-scale
- **Summary**: LibreS3Lite rescues Picooc S3 Lite Wi-Fi scales (ESP8266EX revision) from proprietary cloud lock-in and turns them into a fast, 100% local open-source smart scale. Unlike BLE scales needing a nearby phone or proxy, the built-in ESP8266EX talks directly to your network over Wi-Fi in ~1.2 seconds on 4 x AAA batteries using static IP and channel caching. Inside, a Holtek-class LQFP48 weighing MCU samples the load cells and 50 kHz BIA electrodes, then sends raw weight (0.1 kg) and raw impedance (1 Ohm) to the ESP8266EX over 9600 8N1 UART0 (0xAA frames, ~sum checksum, status=6 upload ACK). Includes all recovered BIA formulas (Body Fat, Muscle, Skeletal Muscle, Water, Bone, Protein, Visceral Fat, BMR, Metabolic Age, Ideal Weight) verified against the official app. Supports Home Assistant MQTT Auto-Discovery, multi-user profile matching, JSON Webhooks, openScale sync / Health Connect / Google Fit, Apple Health, CRC-protected LittleFS offline buffering, Captive Portal setup, and LAN/web OTA
- **Tags**: `MISC`, `ongoing project`, `ESP8266`, `ESP8266EX`, `smart scale`, `picooc`, `home assistant`, `mqtt`, `iot`, `reverse engineering`, `bioelectrical impedance`, `bia`, `BMI`, `body composition`, `Health connect`, `google fit`, `openscale`, `Open Source Hardware`, `de cloud`, `E-WASTE`, `UART`, `HOLTEK`

## Links

- [Public Repo](https://github.com/steanlab/LibreS3Lite)
- [Reddit Discussion (r/homeassistant)](https://www.reddit.com/r/homeassistant/comments/1yfusr3/my_clouddead_picooc_s3_lite_scale_now_reports/)
- [New Firmware Keeps A Smart Scale Off The Cloud](https://www.electronicsforu.com/news/new-firmware-keeps-a-smart-scale-off-the-cloud)
- [Home Assistant Community - Share your Projects](https://community.home-assistant.io/t/libres3lite-cloud-free-esp8266-firmware-local-bia-math-for-picooc-s3-lite-scales-mqtt-yaml/1038477)
- [LibreS3Lite Evicts the Cloud From Picooc S3 Lite S](https://lockergnome.com/libres3lite-evicts-cloud-picooc-s3-lite-smart-scales/)
- [Open-Source Firmware Brings Local Control To Picoo](https://www.opensourceforu.com/2026/12/open-source-firmware-brings-local-control-to-picooc-smart-scales/)

**Разделы**: [Инструкции по сборке](instructions.md) | [Компоненты (BOM)](bom.md) | [Файлы и медиа](files.md)

## Details

# Project Details

For [LibreS3Lite: Open FW for Picooc S3 Lite Scale](https://hackaday.io/project/207586)

Open-source local Wi-Fi firmware & offline BIA stack for Picooc S3 Lite (ESP8266EX) scales with HA MQTT Discovery, Webhooks, and OTA.

[Siarhei Besarab](https://hackaday.io/steanlab)

## WHY THIS PROJECT EXISTS

Several years ago, I started looking for a smart scale that could measure more than just weight, including BMI and body composition via through-glass ITO electrodes, and save every measurement into a database automatically. My main requirement was zero friction: step on the scale, let it upload the data on its own, and walk away without opening an app or holding a smartphone. After comparing options, I chose the Picooc S3 Lite (2016 Wi-Fi generation running on 4 x AAA batteries).

At first everything worked smoothly, but over the years the official app became increasingly unreliable. Measurements intermittently failed to reach sock999.picooc.us on port 999, and the final straw was broken Google Fit and Fitbit synchronization, where the sync toggle stayed enabled while the app threw errors every single time. Instead of letting perfectly good weighing hardware end up in a landfill, I decided to free the scale from Picooc's servers.

In smart home hardware, load cells, ITO-coated glass, and dedicated weighing microcontrollers easily last 10 to 15 years, while proprietary cloud services rot or shut down. S3LiteScale gives this 2016 scale a second life as a 100% local, open-source (MIT) device that is faster and more durable than the manufacturer intended. In terms of privacy, integration, and flexibility, this reflashed scale actually outperforms most 2025-2026 consumer scales, which either lock users into vendor clouds or rely on BLE and require a nearby phone or an extra ESP32 Bluetooth proxy. With static IP and cached router channel support, the built-in ESP8266EX completes a weigh-in in roughly 1 to 1.5 seconds on 4 x AAA batteries. The only gap compared to modern flagship scales is physical sensors not present on the 2016 board, specifically multi-frequency (5/250 kHz) water splitting, 8-electrode handles, and foot pulse sensing. Everything the classic 50 kHz platform can measure now works locally without limits.

## HARDWARE ARCHITECTURE

Opening the scale reveals a clean dual-MCU design built to save battery power while keeping Wi-Fi connectivity:

1. Main Measurement MCU: An LQFP48 microcontroller (OEM laser marking B851K008EG2 / A1) paired with a 4-pin GND / PA0 / PA2 / VDD Holtek ICP programming footprint (Holtek BH67F525x / BH67F276x smart-scale SoC class).

![](./assets/c056e0a9_2805691796644462360.jpg)

It wakes on platform load, samples the four half-bridge strain gauges via an integrated 24-bit Delta-Sigma ADC, drives the 50 kHz BIA circuit across the ITO glass electrodes, runs the through-glass LED matrix, handles the reset button, and gates power to the Wi-Fi module. Its internal EEPROM holds factory load-cell calibration, so this chip is left completely untouched.

2. Wi-Fi Module: An ESP8266EX (26 MHz crystal, 4 MB EON EN25Q32 SPI flash, no BLE hardware).

![](./assets/14df55d0_6992171796644834860.jpg)

Firmware analysis confirms zero direct GPIO connections between the ESP8266EX and the scale sensors, display, or buttons. Everything flows strictly over UART0. Because the ESP8266EX sits behind a 3.3 V regulator, its internal ADC\_VCC reading remains flat at ~3.3 V until the 4 x AAA batteries are nearly dead, while low-battery "Lo" warnings are handled natively on-screen by the Holtek MCU.

INTER-MCU PROTOCOL (UART0 AT 9600 8N1)

The Holtek MCU and ESP8266EX communicate over standard UART0 pins (GPIO1 TX, GPIO3 RX) at 9600 8N1, while ESP8266 debug console output runs on GPIO2 (UART1) at 115200 8N1. Every frame uses Big-Endian integers and follows one consistent layout:

Frame format: [0xAA] [total\_len] [cmd or 0xF1] [payload ...] [checksum]  
Checksum: bitwise NOT of the 8-bit sum of all preceding bytes, (~sum(bytes[0 .. total\_len-2])) & 0xFF

On incoming frames from the scale MCU, Byte 2 is the command code. On outgoing replies from the ESP8266, Byte 2 is always 0xF1 and the echoed command byte sits at payload[0].

Key commands:

0x54 (New Measurement): Delivers 4-byte UTC timestamp, 2-byte raw Weight in 0.1 kg units (e.g. 700 = 70.0 kg), 2-byte raw 50 kHz Impedance in 1 Ohm units (e.g. 450 = 450 Ohm), and 1-byte RTS\_S counter. ESP replies with 0xAA 0x05 0xF1 0x54 0xB0.  
0x55 (Time Sync): Requests 4-byte UTC time from ESP8266 (replies with 0x55 + 4B BE UTC if synced).  
0x56 (RTC Offset): Sends clock difference data (replies with 0x56 ACK).  
0x5A (Status Poll): Polled repeatedly by the scale MCU to update the screen Wi-Fi icon and determine when to cut ESP8266 power. Key status bytes returned in [0x5A, status]: 0/1 = disconnected, 3 = Wi-Fi GOT\_IP, 4 = upload in progress, 6 = upload ACK succeeded, 7 = saved offline after 30 s upload timeout, 8 = Wi-Fi reset / setup mode active.  
0x5B (Session Reset): Clears active measurement state (replies 0x5B, 0x01).  
0x5C (Reset Button): Sent when holding the scale button, used by custom firmware to launch a SoftAP Wi-Fi setup portal and OTA interface (replies 0x5C, 0x08).  
0x5D / 0x5E (Offline Buffer): Checks offline state and stores 12-byte measurement records when Wi-Fi is unavailable.

## BODY COMPOSITION (BIA) CALCULATIONS

A key finding of this project is that the scale hardware transmits ONLY raw weight (0.1 kg) and raw single-frequency 50 kHz impedance (1 Ohm). All body composition math was recovered from the official PICOOC Android library so local integrations match the original app 1-to-1.

Notation: W = weight in kg, H = height in cm, R = impedance rounded to nearest 10 Ohm (int(raw\_imp / 10 + 0.5) \* 10), A = age in years, S = sex (1 = Male, 0 = Female), Wa = integer anchor weight in kg (initialized to int(W) and kept while round(W\*10) stays within [Wa-1, Wa+2)\*10).

1. BMI:  
BMI = W / (H / 100)²

2. Reference Body Fat % (used to select the c\_R tuning factor for adults):  
For age <= 15: FFM = 0.406·(H²/R) + 0.0558·H + 0.36·W + (-5.92 if Male else -6.48).  
For age 16..50: fat\_ratio = c\_base + (c\_1 - 0.0767·H + 0.0635·A)/Wa - c\_2·H²/(R·W) + 1.732e-5·R - 0.01·R/W, where Male uses (0.7335, 9.28, 0.495) and Female uses (0.7785, 10.985, 0.515), giving FFM\_adult = (1 - fat\_ratio)·W.  
For age > 60: Male FFM\_old = 0.499·(H²/R) + 0.134·W + 15.229, Female FFM\_old = 0.45954·(H²/R) + 0.204·W + 0.05113·H + 0.00667·R - 0.04233·A - 2.66775.  
For age 51..60: FFM blends linearly between FFM\_adult and FFM\_old, and Fat\_ref% = (W - FFM) / W × 100.

3. Main Body Fat % (age >= 16):  
Fat% = 100 × (c\_base + (c\_1 - 0.0767·H + 0.0635·A)/Wa - c\_2·H²/(R·W) + 1.732e-5·R - (c\_R / 1e8)·R²)  
Here c\_R (between 19 and 41) is selected from a lookup table based on age <= 50 vs > 50, sex, whether Fat\_ref >= 29%, whether BMI > 24.9, and resistance buckets (700, 650, 600, 550, 500, 400 Ohm). Final Fat% is clamped to [2.4%, 62.2%] for males and [3.6%, 68.7%] for females. Fat-Free Mass is FFM = W × (1 - Fat% / 100).

4. Total Body Water %:  
For age < 16: Water% = (100 - Fat%) × (0.83 if Male else 0.79).  
For age >= 16: TBW\_kg = 0.3674·(H²/R) + 0.17531·W - 0.11·A + 2.83·S + 6.53, then Water% = min((TBW\_kg / W) × 100, cap) where cap is 73.8% (Male) or 72.8% (Female).

5. Bone Mass, Muscle %, and Protein %:  
Bone\_kg = 0.05·FFM + 0.00237·W (Male) or 0.0868·FFM - 0.02085·W (Female).  
Bone% = (Bone\_kg / W) × 100.  
Muscle% = 100 - Fat% - Bone%.  
Protein% = 100 - Fat% - Water% - Bone%.

6. Skeletal Muscle % (age >= 18):  
Male SMM\_kg = 0.3315·(H²/R) + 0.119·W - 0.0355·A + 4.4509 (clamped to 20.1% - 70.1%).  
Female SMM\_kg = 0.3475·(H²/R) + 0.0778·W - 0.0355·A + 3.1369 (clamped to 15.1% - 68.1%).  
SkeletalMuscle% = (SMM\_kg / W) × 100.

7. Visceral Fat Index (1..30):  
raw = int((9400·BMI + 31·R + 1049·A - 210772) / 1000), clamped to [0, 65535].  
VisceralFat = min(raw // 10, 29) + 1.

8. Basal Metabolic Rate (BMR, kcal/day):  
Averages a piecewise age/sex Schofield-style equation (BMR1) and a BMI-stratified FFM/Fat-Mass kJ-to-kcal equation (BMR2, divided by 4.184), then takes max(round((BMR1 + BMR2) / 2), round(21.6·FFM + 370)).

9. Ideal BMR, Metabolic Age, Ideal Weight, and BodyScore:  
Ideal BMR scales linearly with weight by age/sex (for example 22.176·W for males aged 35-54 up to 83.1 kg, or 11.6·W + 879 above 83.1 kg), and Metabolic Age shifts chronological age by -3 to +9 years based on actual BMR vs Ideal BMR.  
Ideal Weight (ages 16-60): (H - 152.4)·1.01 + 48.9 (Male) or (H - 152.4)·0.956 + 45.4 (Female). Above age 60: 0.59·H - 44.3 (Male) or 0.51·H - 30.4 (Female).  
The 100-point BodyScore weights Weight (29), Body Fat (29), Muscle (24), Water (10), and Bone Mass (8).

10. Multi-User Auto-Matching:  
Households are matched automatically within ±3.0 kg (±1.5 kg for children <= 30 kg), narrowing to ±1.5 kg and ±20-50 Ohm impedance when multiple profiles overlap.

## REAL-WORLD VERIFICATION

Tested live against official PICOOC app outputs for an anonymized adult reference profile (35-year-old male, 175 cm, smoothed impedance 520 Ohm, with live UART capture confirming 0x5A status polling and checksums at 9600/115200):

60.5 kg reading (App vs S3LiteScale formulas):  
BMI: 19.8 vs 19.8  
Body Fat: 14.7% vs 14.7%  
Body Muscle: 80.8% vs 80.8%  
Water: 61.1% vs 61.1%  
Bone Mass: 2.7 kg vs 2.7 kg  
Protein: 19.7% vs 19.7%  
Skeletal Muscle: 49.1% vs 49.1%  
Visceral Fat: 4 vs 4  
BMR: 1534 kcal vs 1534 kcal  
Metabolic Age: 33 vs 33

60.4 kg reading (App vs S3LiteScale formulas):  
BMI: 19.7 vs 19.7  
Body Fat: 14.6% vs 14.6%  
Body Muscle: 80.9% vs 80.9%  
Water: 61.2% vs 61.2%  
Bone Mass: 2.7 kg vs 2.7 kg  
Protein: 19.7% vs 19.7%  
Skeletal Muscle: 49.1% vs 49.1%  
Visceral Fat: 4 vs 4  
BMR: 1533 kcal vs 1533 kcal  
Metabolic Age: 33 vs 33

## OPEN-SOURCE INTEGRATIONS & ECOSYSTEM

Because this hardware has native Wi-Fi and open local protocols, integration matches or beats modern smart scales without touching proprietary clouds:

Home Assistant (MQTT Auto-Discovery) & Zigbee2MQTT Coexistence: The scale publishes raw weight, impedance, Wi-Fi signal, and upload duration directly into Home Assistant as native sensors compatible with standard dashboards and Lovelace cards (such as body-miscale-card). If you already run Zigbee2MQTT and Home Assistant on a laptop, Raspberry Pi, or mini-PC, the scale connects straight to your existing Mosquitto MQTT broker over Wi-Fi without needing Zigbee pairing or a BLE proxy. For multi-user households, the included Python MQTT BIA bridge (also ready for Docker Compose) supports birth-date age tracking, disk-backed unassigned queues, and automatic Home Assistant select controls ("Next Weigh-In Profile" and "Assign Pending Weigh-In") via MQTT Discovery with zero manual YAML required, plus optional two-way Home Assistant Companion App Actionable Notifications (iOS & Android) via picooc/s3lite/assign.

Universal JSON Webhooks & Unit Switching: An optional HTTP POST Webhook (plain http://) feeds Node-RED, openHAB, Domoticz, InfluxDB + Grafana, or any custom REST endpoint, with independent MQTT and Webhook delivery tracking so neither destination loses data. Both Metric (kg, cm) and Imperial (lb, ft-in like 5'9") workflows are supported across the setup portal, standalone Python BIA calculator, multi-user MQTT bridge, and Home Assistant templates (including metabolic age, status grading, and optional waist-to-hip ratio tracking). Weight-only measurements (such as stepping on with socks) skip synthetic BIA guesses, and a configurable minimum weight filter (3.0 kg default) ignores accidental taps.

Mobile Health Sync (Android Health Connect / Google Fit & Apple Health): On Android, open-source openScale and openScale sync bridge MQTT topics directly into Android Health Connect (updating Google Fit automatically) as well as Wger and InfluxDB. On iOS, Apple Shortcuts can pull measurements from Home Assistant straight into Apple Health.

Offline Resilience & Maintenance: If Wi-Fi or the host server goes offline, up to 64 CRC-8 protected measurements buffer in LittleFS and flush atomically on the next wake cycle. Holding the scale's factory reset button (UART command 0x5C) opens a WPA2-protected Captive Portal (LibreS3Lite-Setup at 192.168.4.1, Wi-Fi password libres3lite, default admin login admin / libres3lite) featuring a 2.4 GHz Wi-Fi scanner, live connection tester with one-click DHCP-to-Static IP fill, queue JSON export, system diagnostics, and web OTA (/update). Subsequent firmware updates can also be triggered over your home LAN without disassembling or flipping the scale by sending a retained "1" to <mqttTopic>/ota.

Requirements & Caveats: Only the ESP8266EX hardware revision is supported (later WinnerMicro revisions are incompatible). The scale uses 2.4 GHz Wi-Fi only (disable router AP Isolation), plain TCP without TLS (no HTTPS or MQTTS, static IP strongly recommended for 1.2 s battery wake cycles), and requires a local MQTT broker or HTTP receiver on your network since there is no Bluetooth or standalone phone-only mode. Note that holding the hardware reset button preserves a custom portal password, and returning to stock Picooc firmware requires your pre-flash 4 MB SPI backup.

## Gallery

![](./assets/5a1ab9e6_1754781796643955604.jpg)
![](./assets/68fceec6_2627341796730873825.jpg)
![](./assets/c056e0a9_2805691796644462360.jpg)
![](./assets/b49c4f63_4727151796729763108.jpg)
![](./assets/14df55d0_6992171796644834860.jpg)
![](./assets/f32bb290_738941796645345226.jpg)
![](./assets/429a8a5e_7568141796644183583.jpg)
![](./assets/6c79a436_8397301796729917505.jpg)
![](./assets/b5e1048d_9319461796645208198.jpg)
