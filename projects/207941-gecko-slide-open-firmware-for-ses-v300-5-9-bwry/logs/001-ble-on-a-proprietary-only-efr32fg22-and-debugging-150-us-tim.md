[← К проекту](../README.md)

# BLE on a "Proprietary-Only" EFR32FG22 and Debugging 150 us Timings Without an Ellisys

Since publishing Gecko Slide, two technical questions have kept coming up in the embedded threads. One is about how Bluetooth Low Energy works at all on a chip listed strictly as proprietary, and the other is how the connection timings and encryption were handled without soldering on a different MCU or using a commercial protocol analyzer.

## EFR32FG22 and the Missing Official BLE Stack

> FG22 shouldn’t be BLE capable. AFAIK it’s proprietary only and you should need a BG22 for BLE. I’m not sure why this even works

On Silicon Labs product pages and datasheets, the EFR32FG22 is indeed listed under Proprietary wireless only, while the official Bluetooth SDK is locked to the BG22 and MG22 parts. However, the FG22, BG22, and MG22 all belong to the same EFR32xG22 Series 2 silicon family and share the exact same 2.4 GHz radio peripheral with a 1 Mbps GFSK physical layer.

Crucially, Silicon Labs' low-level RAIL library still runs its BLE PHY helper functions on the FG22, and RAIL\_SupportsProtocolBLE returns true on real hardware. Calling RAIL\_BLE\_Init, RAIL\_BLE\_ConfigPhy1MbpsViterbi, and RAIL\_BLE\_ConfigChannelRadioParams lets the radio accelerator handle whitening, CRC generation, and channel frequency mapping. Everything above the physical packet level had to be written from scratch in bare-metal C inside ble\_ll.c and ble\_att.c, covering advertising, CONNECT\_IND parsing, channel hopping, connection window anchoring, SN and NESN acknowledgment tracking, link-layer control PDUs, L2CAP framing, and the ATT/GATT server.

## Why Not Swap a BG22, Skipping Encryption, and Catching 150 us Timings Without an Ellisys

> A simpler solution for the BLE stack is to have just bought a BG22 fora few $ which is a drop-in replacement for the FG22 and is BLE capable. Nice project. I'm curious how much trouble you had to go through (even with A) getting a BLE stack set up on proprietary. BLE timing is pretty tough to get right and radio RX/TX transition times can be quite significant. You would have also had to manage BLE encryption yourself too. Catching an unencrypted advertising packet is one thing, maintaining a connection is quite a task though. Without something like an Ellisys I'm surprised you got it working.

Swapping in a pin-compatible QFN40 BG22 makes total sense on a custom board, yet it defeats the main goal of Gecko Slide, which is a zero-soldering, software-only workflow for sealed retail tags using a 3D-printable pogo-pin fixture. As for link-layer encryption and SMP, I intentionally left them out to keep the bare-metal stack minimal within the 32 KB SRAM budget. Instead, physical security lives out-of-band on the onboard NXP NTAG I2C plus chip, meaning you have to physically tap the tag with a phone to wake BLE from EM2 sleep and authorize sensitive actions such as OTA updates.

On the timing side, a live BLE connection demands answering the master within a 150 microsecond RX-to-TX turnaround window and landing reliably on the next hopped channel every 18.75 ms. In Gecko Slide, the 150 microsecond turnaround runs in hardware through RAIL\_SetRxTransitions and RAIL\_SetStateTiming. The firmware measures actual RX-end to TX-start timestamps and self-tunes rxToTx, locking the on-air turnaround consistently between 150 and 152 microseconds.

Debugging the connection state machine without a commercial BLE analyzer was tricky because pausing the Cortex-M33 with breakpoints drops the link immediately. Instead, I added a diagnostic struct (g\_diag, framed in SRAM by magic words BLE2 and 2END) and wrote a host script, tools/ble\_probe.py, that connects over SWD through pyOCD in non-halting attach mode every two seconds. While the tag keeps talking to nRF Connect on a phone, the script dumps all 32 KB of RAM without halting the CPU. Inside g\_diag, a 24-slot circular ring buffer (evlog) timestamps radio interrupts such as SYNC1, RX\_PKT, TX\_STARTED, TX\_SENT, and RX\_TIMEOUT to the microsecond, alongside a 32-entry packet exchange trace and anchor drift bounds. Before touching real hardware, the SN and NESN state machine was also verified in a Python simulator (tools/ll\_sim.py) with up to 60 percent packet loss in both directions.

Here is the core non-halting SWD reader and microsecond event decoder from tools/ble\_probe.py:

```
def find_struct(target):
    ram = bytes(target.read_memory_block8(0x20000000, 0x8000))
    pos = ram.find(struct.pack('<I', MAGIC))
    while pos >= 0:
        size = struct.unpack_from('<I', ram, pos + 4)[0]
        if 128 <= size <= 2048 and ram[pos + size - 4:pos + size] == b'2END':
            return 0x20000000 + pos, size
        pos = ram.find(struct.pack('<I', MAGIC), pos + 4)
    return None, None

# Inside main(): connect with c (no CPU halt), then decode evlog:
n = min(d['evlog_pos'], EVLOG_N)
first = d['evlog_pos'] - n
prev = None
t0 = None
for k in range(n):
    t, lo, hi = d['evlog'][(first + k) % EVLOG_N]
    if t0 is None:
        t0 = t
    print('   %9d %s  %s' % (
        (t - t0) & 0xFFFFFFFF if t >= t0 else t - t0,
        '       ' if prev is None else '+%-6d' % ((t - prev) & 0xFFFFFFFF),
        ev_names(lo, hi)
    ))
    prev = t
```

 That live microsecond trace paid off right away. Early connections kept dying around 59 ms just before sending a reply, looking at first like a turnaround failure. Inspecting the dumped timestamps uncovered an unsigned integer wrap whenever the main loop subtracted a fresh RX timestamp written inside the radio interrupt, turning a tiny negative offset into a four-billion-microsecond supervision timeout. Switching that delta to signed arithmetic stabilized connections immediately, yielding clean microsecond traces like this while talking to nRF Connect (where TX\_STARTED fires as the transmitter begins ramping and RAIL hardware timestamps verify the 150 to 152 us on-air gap):

```
mode: ScheduleRx | events with master heard but no answer sent (rx_no_tx): 0 | anchors rejected 0 | windows skipped (catch-up) 0
connection age 27 ms at last end, silence before end 0 ms | anchor error vs estimate: min 1252 max 1252 us
last RAIL events (oldest first):
           0          SCHED_RX_START
        1638 +1638    SYNC1
        1751 +113     RX_PKT
        1861 +110     TX_STARTED
        1962 +101     TX_SENT
        2819 +857     RX_TIMEOUT
       19997 +17178   SCHED_RX_START
       20385 +388     SYNC1
       20450 +65      RX_PKT
```

 After fixing the signed timestamp comparison, the very same monitor showed active channel hopping, connection parameter updates, a 150 to 152 us turnaround, and steady event cycles with zero TX failures:

```
RAIL 2.16.1   state: CONNECTED   firmware running
parameters: interval 18.75 ms, timeout 5000 ms, latency 0, hop 5, AA 0xaf9a9ddb, CRCinit 0x73eb67, channel map 1fffffffff
events: armed 199, master heard in 195, missed 4 | event counter 198 | updates applied 2, channel maps 0
packets: received 324 good, 23 bad, 6 repeated | our TX 195 sent, 0 failed | rx timeouts 198 | FIFO overflow 0 | our packets acked 188, not acked 4
LL control received 5, answers 2, last: CONNECTION_UPDATE_IND  00 03 02 00 27 00 00 00 f4 01 c9 00
last exchanges (newest first): TX ch33 hdr 01 len  2 A=188 | RX ch33 hdr 01 len  0 A=188 | TX ch28 hdr 01 len  2 A=187 | RX ch28 hdr 0d len  0 A=187 | TX ch23 hdr 01 len  2 A=186 | RX ch23 hdr 03 len 12 A=186
main loop: 836379 polls, longest gap between polls 148 us | late polled starts 0 | sync words seen 196 | radio state now 0x1
last RAIL events (oldest first):
           0          RX_PKT
         117 +117     TX_STARTED
         219 +102     TX_SENT
        1078 +859     RX_TIMEOUT
       48594 +47516   SYNC1
       48748 +154     RX_PKT
       48865 +117     TX_STARTED
       48967 +102     TX_SENT
       49825 +858     RX_TIMEOUT
       97343 +47518   SYNC1
       97497 +154     RX_PKT
       97614 +117     TX_STARTED
       97716 +102     TX_SENT
       98574 +858     RX_TIMEOUT
```

 Adding a writable runtime flag (knob\_sched) inside the same RAM structure even allowed switching between polled StartRx and scheduled ScheduleRx over SWD without reflashing, and the same live telemetry struct later scaled to debug SPI flash erasing, display refresh stages, and NFC field polling.