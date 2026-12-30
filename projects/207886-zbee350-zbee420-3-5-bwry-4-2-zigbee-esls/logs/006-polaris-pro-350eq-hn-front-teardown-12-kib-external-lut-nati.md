[← К проекту](../README.md)

# Polaris Pro 350EQ-HN: Front Teardown, 12 KiB External LUT & Native Z2M PR #14238

Bringing up ZBee350 on the 3.50-inch Hanshow Polaris Pro 350EQ-HN (HSEL40\_03\_50M\_46, HS-E3.5LE-V4.0) revealed two critical hardware constraints before a single pixel would draw cleanly. Unlike 4.2-inch tags that expose pads inside the battery bay, 350EQ-HN uses a monolithic ABS housing with a single CR2450-2P3.0V (1200 mAh) pack and zero rear access, because the PCB programming pads face the front glass.

![](../assets/d9c16037_5716421797965522626.jpg)

Reaching them requires slicing the polyurethane adhesive under the polycarbonate front lens and cutting around the glued latches (2 per long side) of the inner plastic cradle without cracking the fragile glass corner, where a hairline fracture shorts PB6, PB7, and PA1 directly to 0 V.

![](../assets/3f7ccdbc_913611797965558946.jpg)![](../assets/74ea03d3_1127641797965651280.jpg)

Second, bench testing across identical units showed that unprovisioned panels do not carry a usable 4-color internal OTP waveform. Driving standard OTP commands turned the whole screen solid dark burgundy, whereas preserving and reading the 12 KiB external CRC-16 waveform table at 0x0F8000..0x0FAFFF restored crisp 480x232 4-color BWRY rendering across all 8 temperature bands via two 2 bpp passes. To ensure neither the external LUT nor the per-unit 24 MHz crystal trim at 0x0FF000 is ever overwritten, both the firmware flash driver and tools/nebular\_debug\_350.py block all writes at or above 0x078000 and verify full 1 MiB before-1, before-2, and after snapshots.

Meanwhile, follow-up PR #14238 is open on Koenkk/zigbee-herdsman-converters to add native ZBee350 and ZBee420 support alongside the already-merged ZBee154, ZBee213, and ZBee437 (#14205 in 26.145.0).