# Polimaster PM1603 IrDA Protocol Specification

This document specifies the infrared communication protocol, transport layer, state machine, data encodings, register map, and history record format for the Polimaster PM1603 radiation dosimeter watch. All packet structures and telemetry behaviors below are verified on firmware `PM1603F_v4.972`.

Note that different hardware revisions of the PM1603 (such as A, B, and F) use different internal microcontrollers and mutually incompatible firmware builds, so a higher firmware version on another revision does not guarantee identical feature sets.

## Physical and IrDA Transport Layer

In PC exchange mode, the PM1603 responds to standard 6-slot IrLAP XID discovery frames at 9600 bps and negotiates link speeds up to 115.2 kbps (IrDA SIR). During XID discovery, the watch broadcasts an ASCII `DeviceName` containing the model and firmware version (for example, `PM1603F_v4.972`) with hint bits `0x8001` (`Telephony`).

The watch does not use IrCOMM serial emulation. Host clients must open a standard IrLMP/TinyTP stream connection (`AF_IRDA` `SOCK_STREAM` on Windows or custom TinyTP over IrLAP on embedded/WebUSB hosts) and resolve the target LSAP via IAS `GetValueByClass` using the watch broadcast `DeviceName` as the IAS class name and `"IrDA:TinyTP:LsapSel"` as the attribute name. Frame integrity is handled entirely by the IrLAP 16-bit CRC (`0x8408` polynomial, `0xF0B8` good FCS residue), with no extra application-layer checksum.

## Binary Packet Format and State Machine

Every host request starts with an operation byte (`0x83` for read, `0x82` for write or command), followed by a 2-byte big-endian packet length (`0x00, len`), the register access subcommand `0xB1`, and a 1-byte register address or command code. Write requests include a data type tag before the payload (`0xB2` for 1 byte, `0x72 0x00 0x05` for a 2-byte little-endian word, or `0xF2` for a 4-byte float or timestamp).

Watch responses start with `0xA0` for a completed single or final packet, `0x90` when more history chunks follow, or `0xC0 00 03` when an address is unsupported or blocked. In `0x72` variable-length responses, byte 5 (`resp[5]`) equals `len - 3` (such as `0x05` for 2-byte words, `0x09` for 6-byte blocks, `0x33` for 54-byte history chunks, and `0x23` for 38-byte final chunks).

Two protocol state rules apply during communication. First, initiating a history transfer (`83 00 05 B1 40`) places the watch into history-streaming mode where regular `0xB1` register reads return `C0 00 03` until the final `0xA0` history chunk is read or the IrDA link resets. Second, `SendCommand` actions (`0x39` dose reset and `0x42` history erase) transmit a 5-byte frame whose length field is `0x0A` (`82 00 0A B1 <cmd>`), while `82 00 05 B1 42` is the standard 5-byte form for erasing history.

| Direction | Operation | Hex Frame | Notes |
| :--- | :--- | :--- | :--- |
| Host to Watch | Read Byte / Word / Float / ID / Time | `83 00 05 B1 <addr>` | Reads register `<addr>` |
| Host to Watch | Read History (first chunk) | `83 00 05 B1 40` | Address `0x40` (64), starts history stream |
| Host to Watch | Read History (next chunk) | `83 00 03` | Sent while previous response byte 0 is `0x90` |
| Host to Watch | Write Byte | `82 00 07 B1 <addr> B2 <val>` | Writes 1-byte `<val>` |
| Host to Watch | Write Word | `82 00 0A B1 <addr> 72 00 05 <lo> <hi>` | Writes 16-bit little-endian word |
| Host to Watch | Write Float | `82 00 0A B1 <addr> F2 <b0> <b1> <b2> <b3>` | Writes 4-byte custom float |
| Host to Watch | Write Time (UTC) | `82 00 0A B1 11 F2 <t0> <t1> <t2> <t3>` | Writes 32-bit LE seconds since 2000-01-01 UTC |
| Host to Watch | Execute Command | `82 00 0A B1 <cmd>` | Commands: `0x39` clear dose, `0x42` clear history |
| Watch to Host | Write / Command ACK | `A0 00 03` | Returned on successful write or command |
| Watch to Host | Error / Blocked Read | `C0 00 03` | Returned on invalid address or during history stream |
| Watch to Host | Read Byte Response | `A0 00 05 B2 <val>` | Value at `resp[4]` |
| Watch to Host | Read Word Response | `A0 00 08 72 00 05 <lo> <hi>` | Little-endian uint16 at `resp[6..7]` |
| Watch to Host | Read Float / Time Response | `A0 00 08 F2 <b0> <b1> <b2> <b3>` | 4-byte value at `resp[4..7]` |
| Watch to Host | Read 6-Byte Block (`0x01`, `0x80`, `0x81`) | `A0 00 0C 72 00 09 <b6..b11>` | 6-byte block starting at `resp[6]` |
| Watch to Host | History Chunk Response | `90 00 <len> 72 00 <len-3> <records...>` | `0x90` means more chunks, `0xA0` means final chunk |

## Data Encodings

### 32-bit Floating Point (Swapped Microchip AN575)

Measurements and thresholds use a 32-bit Microchip AN575 format with the two 16-bit halves byte-swapped. Given 4 wire bytes `b0, b1, b2, b3`, `b1` holds the biased exponent (bias 128), `b0` holds the sign bit in bit 7 (`0x80`) plus the upper 7 mantissa bits, `b3` holds the middle 8 mantissa bits, and `b2` holds the lowest 8 mantissa bits.

All float values inside the watch are stored in Sieverts (`Sv`) or Sieverts per hour (`Sv/h`). Multiply by `1000000.0` for `uSv`, by `1000.0` for `mSv`, or by `100000.0` for `mR` (or `mrem` for photon radiation).

```python
def decode_pm1603_float(buf):
    b0, b1, b2, b3 = buf[0], buf[1], buf[2], buf[3]
    if b0 == 0 and b1 == 0 and b2 == 0 and b3 == 0:
        return 0.0
    mantissa = 1.0 + ((b0 & 0x7F) + b3 / 256.0 + b2 / 65536.0) / 128.0
    value = mantissa * (2.0 ** (b1 - 128)) if b1 != 0 else mantissa
    if b0 > 128:
        value = -value
    return round(value, 14)

def encode_pm1603_float(value):
    if value == 0.0:
        return bytes([0, 0, 0, 0])
    sign = 0x80 if value < 0.0 else 0x00
    num = abs(value)
    is_frac = num <= 1.0
    exp = 0
    while num >= 2.0:
        exp += 1
        num /= 2.0
    while num < 1.0:
        exp += 1
        num *= 2.0
    num -= 1.0
    mant = [0, 0, 0]
    bit_val, mask, byte_idx = 1.0, 0x80, 0
    for _ in range(24):
        if num >= bit_val:
            mant[byte_idx] |= mask
            num -= bit_val
            if num == 0.0:
                break
        mask >>= 1
        bit_val /= 2.0
        if mask == 0:
            mask = 0x80
            byte_idx += 1
    b1 = (128 - exp) if is_frac else (0x80 | exp)
    return bytes([mant[0] | sign, b1, mant[2], mant[1]])
```

### Timestamps and BCD Device Info

Timestamps are 32-bit unsigned little-endian integers counting seconds elapsed since `2000-01-01 00:00:00 UTC`. The `GetDeviceID` response (`A0 00 0C 72 00 09 <b6..b11>`) encodes the serial number and manufacturing date using packed BCD digits (`bcd(x) = ((x >> 4) * 10) + (x & 0x0F)`).

```python
def decode_device_id(resp):
    bcd = lambda x: ((x & 0xF0) >> 4) * 10 + (x & 0x0F)
    serial = bcd(resp[7]) + bcd(resp[6]) * 100 + bcd(resp[9]) * 10000
    year = 2000 + bcd(resp[8])
    month = bcd(resp[10])
    return serial, year, month
```

## Register and Command Map

Avoid issuing `0x82` write requests to read-only or factory calibration addresses (`0x03`, `0x04`, `0x24`, `0x25`, `0x50`, `0x80`, `0x81`, `0x96`, `0x9C`, `0xA4`, `0xA6`, `0xAA`, `0xAB`, `0xAC`, `0xAF`) to preserve calibration constants and battery protection limits.

| Address (Hex / Dec) | Access | Type | Description |
| :--- | :--- | :--- | :--- |
| `0x01` (1) | Read | Block (6B) | BCD serial number and manufacturing year and month |
| `0x02` (2) | Read | Word | Live battery voltage raw ADC reading (for example `14496` fresh, `14394` cooled) |
| `0x03` (3) | Read | Word | Critical low-battery reset threshold (`12175` on `PM1603F`) |
| `0x04` (4) | Read | Word | Low-battery warning threshold (`12615` on `PM1603F`, triggers type `14` events) |
| `0x05` (5) | Read / Write | Word | `StatusWord` configuration bitmask (see table below) |
| `0x11` (17) | Read / Write | Time | Watch RTC in UTC seconds since 2000-01-01 |
| `0x21` (33) | Read / Write | Float | Dose rate threshold 1 (in `Sv/h`) |
| `0x22` (34) | Read / Write | Float | Dose rate threshold 2 (in `Sv/h`) |
| `0x24` (36) | Read | Float | Upper overload / range constant (`13.0` Sv/h on `PM1603F`) |
| `0x25` (37) | Read | Float | Range / calibration constant (`0.02` on `PM1603F`) |
| `0x32` (50) | Read / Write | Float | Accumulated dose threshold 1 (in `Sv`) |
| `0x33` (51) | Read / Write | Float | Accumulated dose threshold 2 (in `Sv`) |
| `0x37` (55) | Read | Float | Live accumulated dose (in `Sv`) |
| `0x39` (57) | Command | Action | Reset accumulated dose |
| `0x40` (64) | Read | History | Start reading history log (continue with `83 00 03` until `0xA0`) |
| `0x42` (66) | Command | Action | Erase history log |
| `0x50` (80) | Read | Word | Battery hysteresis threshold (`13400` on `PM1603F`) |
| `0x80` (128) | Read | Block (6B) | Mirror of `0x01` (`GetDeviceID`) |
| `0x81` (129) | Read | Block (6B) | Factory calibration block (bytes `0..1` mirror `0x9C`) |
| `0x96` (150) | Read | Float | Extended rate constant (`4.0 uSv/h` on `PM1603F`) |
| `0x97` (151) | Read / Write | Byte | Enabled watch screens and modes bitmask |
| `0x98` (152) | Read / Write | Word | History logging interval in seconds (recommended range `60` to `86400`, i.e., 1 to 1440 min) |
| `0x99` (153) | Read / Write | Byte | Dose rate (DER) sub-display options bitmask |
| `0x9C` (156) | Read | Word | Factory calibration word (`26668` on `PM1603F`, matches `0x81[0..1]`) |
| `0xA3` (163) | Read | Float | Current dose rate (in `Sv/h`, note some revisions freeze at `0.25 uSv/h` during IR standby) |
| `0xA4` (164) | Read | Byte | Rate status byte (`0x13` on `PM1603F`) |
| `0xA6` (166) | Read | Float | Extended rate parameter (`0.01575 uSv/h` on `PM1603F`) |
| `0xA7` (167) | Read / Write | Byte | Accumulated dose (DE) sub-display options bitmask |
| `0xA8` (168) | Read / Write | Byte | Extra line in DER screen (radio selection written as raw byte) |
| `0xA9` (169) | Read / Write | Byte | Extra line in DE screen (radio selection written as raw byte) |
| `0xAA` (170) | Read | Byte | Extended flag mask (`0xEF` on `PM1603F`) |
| `0xAB` (171) | Read | Float | Factory constant (`3.0` on `PM1603F`) |
| `0xAC` (172) | Read | Float | Auxiliary float register (`0.0` on `PM1603F`) |
| `0xAF` (175) | Read | Byte | Status / error byte (`0x00` on `PM1603F`) |

### StatusWord Bitmask (`0x05`, 16-bit Word)

Always perform a read-modify-write on `0x05` to preserve bit 14 (`0x4000`) and any reserved firmware flags.

| Bit | Mask | Setting | Behavior |
| :---: | :---: | :--- | :--- |
| 0 | `0x0001` | `SoundRateAlarm` | `1` enables dose rate alarm sound, `0` disables |
| 1 | `0x0002` | `SoundDoseAlarm` | `1` enables accumulated dose alarm sound, `0` disables |
| 3 | `0x0008` | `EnableResetDose` | `1` allows resetting dose from watch buttons, `0` locks reset |
| 7 | `0x0080` | `Units` | `1` displays `mR` / `mR/h`, `0` displays `mSv` / `mSv/h` |
| 8 | `0x0100` | `HistoryWriteRate` | `1` logs dose rate samples into history |
| 9 | `0x0200` | `HistoryWriteDose` | `1` logs accumulated dose samples into history |
| 10 | `0x0400` | `HistoryType` | `0` selects cyclic (ring) buffer, `1` selects linear buffer |
| 14 | `0x4000` | Firmware flag | Observed set to `1` (`0x4101`), preserve during writes |

### Display and Indication Registers (`0x97`, `0x99`, `0xA7`, `0xA8`, `0xA9`)

Perform read-modify-write updates on `0x97`, `0x99`, and `0xA7`. Bit 0 of both `0x99` and `0xA7` should remain `1`. Crucially, **never clear bit 3 (`0x08`) of `0x97`**, because it enables the PC IR exchange mode in the watch `MODE` button cycle and clearing it can disable IR pairing access from the watch menu. Registers `0xA8` and `0xA9` accept a single radio-button byte value.

| Register | Bit / Byte | Setting | Description |
| :---: | :---: | :--- | :--- |
| `0x97` | Bit 0 (`0x01`) | `IndicationDER` | Enable Dose Equivalent Rate (DER) screen |
| `0x97` | Bit 1 (`0x02`) | `IndicationDE` | Enable Accumulated Dose (DE) screen |
| `0x97` | Bit 2 (`0x04`) | `IndicationSN` | Enable serial number screen |
| `0x97` | Bit 3 (`0x08`) | `PC IR Mode` | Enables PC exchange mode in `MODE` cycle (must stay `1`) |
| `0x97` | Bit 4 (`0x10`) | `IndicationAlarmClock` | Enable alarm clock mode |
| `0x97` | Bit 5 (`0x20`) | `IndicationTimer` | Enable countdown timer mode |
| `0x97` | Bit 6 (`0x40`) | `IndicationStopWatch` | Enable stopwatch mode |
| `0x97` | Bit 7 (`0x80`) | `IndicationCalendar` | Enable calendar screen |
| `0x99` | Bit 0 (`0x01`) | `DERIndicationValue` | Show DER value (keep `1`) |
| `0x99` | Bit 1 (`0x02`) | `DERIndicationTh1` | Show DER threshold 1 in DER sub-menu |
| `0x99` | Bit 2 (`0x04`) | `DERIndicationTh2` | Show DER threshold 2 in DER sub-menu |
| `0xA8` | Byte `0x01` | `DERIndicationStat` | Extra DER display shows statistical error |
| `0xA8` | Byte `0x02` | `DERIndicationOff` | Extra DER display turned off |
| `0xA8` | Byte `0x04` | `DERIndicationTime` | Extra DER display shows current time |
| `0xA7` | Bit 0 (`0x01`) | `DEIndicationValue` | Show DE value (keep `1`) |
| `0xA7` | Bit 1 (`0x02`) | `DEIndicationTh1` | Show DE threshold 1 in DE sub-menu |
| `0xA7` | Bit 2 (`0x04`) | `DEIndicationTh2` | Show DE threshold 2 in DE sub-menu |
| `0xA7` | Bit 3 (`0x08`) | `DEIndicationReset` | Show manual dose reset option in DE sub-menu |
| `0xA9` | Byte `0x01` | `DEIndicationAccTime` | Extra DE display shows dose accumulation time |
| `0xA9` | Byte `0x04` | `DEIndicationOff` | Extra DE display turned off |
| `0xA9` | Byte `0x08` | `DEIndicationTime` | Extra DE display shows current time |

## History Log Format

Sending `83 00 05 B1 40` begins a multi-packet dump formatted as `[0x90 or 0xA0] [0x00] [len] [0x72] [0x00] [len-3] [records...]`. While byte 0 equals `0x90`, send `83 00 03` to fetch the next chunk until the final `0xA0` chunk arrives. On `PM1603F`, history capacity is **1000 records** (166 chunks of 6 records at `len = 54` plus 1 final chunk of 4 records at `len = 38`).

Records start at byte offset `6` and advance in 8-byte steps up to `len`. Byte 0 is the event type, bytes 1 through 3 hold the lower 24 bits of the UTC timestamp, and bytes 4 through 7 hold the payload. Record type `3` sets the upper 8 bits (`dt = record[7]`) of the 32-bit timestamp for all subsequent records until the next type `3` marker. Ignore any records preceding the first type `3` header.

| Record Type | Event | Payload (`record[4..7]`) | Notes |
| :---: | :--- | :--- | :--- |
| `1` | Dose rate sample | 4-byte float (`Sv/h`) | Periodic rate log |
| `2` | Accumulated dose sample | 4-byte float (`Sv`) | Cumulative dose (subtract previous sample for interval delta) |
| `3` | Timestamp high-byte marker | `record[7]` = `time_hi` | Sets bits 24 to 31 of subsequent timestamps |
| `4` | Dose rate overload start | 4-byte float (`Sv/h`) | Rate exceeded upper range |
| `5` | Dose rate overload end | 4-byte float (`Sv/h`) | Rate returned within range |
| `6` | Dose rate threshold 1 exceeded | 4-byte float (`Sv/h`) | Alarm 1 trigger |
| `7` | Dose rate threshold 2 exceeded | 4-byte float (`Sv/h`) | Alarm 2 trigger |
| `8` | Dose rate fell below threshold 1 | 4-byte float (`Sv/h`) | Alarm 1 cleared |
| `9` | Dose rate fell below threshold 2 | 4-byte float (`Sv/h`) | Alarm 2 cleared |
| `10` | Dose threshold 1 exceeded | 4-byte float (`Sv`) | Cumulative dose threshold 1 |
| `11` | Dose threshold 2 exceeded | 4-byte float (`Sv`) | Cumulative dose threshold 2 |
| `12` | Manual dose reset | 4-byte float (`Sv`) | Dose reset via watch or host |
| `13` | Device error | `record[4]` = error byte | Hardware or measurement fault code |
| `14` | Low battery voltage | `record[4..5]` = uint16 LE | Matches register `0x02` ADC units |
| `15` | Device reset | Timestamp echo (`record[4..7]`) | Power cycle or brownout reset |
