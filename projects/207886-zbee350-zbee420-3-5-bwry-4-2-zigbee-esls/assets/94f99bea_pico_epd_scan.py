# Hanshow Stellar Pro 420R-N (D5LW) / PL0420R3S683004-V01 SPI Probe and Scanner
# PCB: HSEL5_04_20M_33 | Host: Raspberry Pi Pico (MicroPython)
# Wiring (4-wire SPI, BS1=GND, VDD_EPD=3.3V):
# GP18 -> CK, GP19 -> SDA, GP17 -> CS, GP20 -> DC, GP21 -> RST, GP22 -> BUSY

from machine import Pin, ADC
import time

ck = Pin(18, Pin.OUT, value=0)
sda = Pin(19, Pin.OUT, value=0)
cs = Pin(17, Pin.OUT, value=1)
dc = Pin(20, Pin.OUT, value=0)
rst = Pin(21, Pin.OUT, value=1)
busy = Pin(22, Pin.IN)
adc = ADC(Pin(26))

def write_bb(b):
    for i in range(7, -1, -1):
        ck(0)
        sda((b >> i) & 1)
        ck(1)
    ck(0)

def cmd(c, data=None):
    cs(0)
    dc(0)
    write_bb(c)
    if data is not None:
        dc(1)
        for b in data:
            write_bb(b)
    cs(1)

def read_reg(c, n=4, pull=Pin.PULL_UP):
    cs(0)
    dc(0)
    write_bb(c)
    dc(1)
    sda.init(Pin.IN, pull)
    res = []
    for _ in range(n):
        val = 0
        for _ in range(8):
            ck(0)
            time.sleep_us(10)
            ck(1)
            val = (val << 1) | sda.value()
            time.sleep_us(10)
        res.append(val)
    ck(0)
    cs(1)
    sda.init(Pin.OUT, value=0)
    return res

def wait_busy(ms=2000):
    t0 = time.ticks_ms()
    while busy.value() == 1 and time.ticks_diff(time.ticks_ms(), t0) < ms:
        time.sleep_ms(1)
    return time.ticks_diff(time.ticks_ms(), t0)

def hw_reset():
    rst(0)
    time.sleep_ms(10)
    rst(1)
    time.sleep_ms(10)

def reset_and_clock():
    rst(0)
    time.sleep_ms(5)
    rst(1)
    time.sleep_ms(5)
    cmd(0x12)
    wait_busy(100)
    cmd(0x22, [0x80])
    cmd(0x20)
    wait_busy(100)

def fmt_hex(arr):
    return [hex(x) for x in arr]

# 1. Hardware reset and BUSY polarity check
print("BUSY idle:", busy.value())
rst(0)
time.sleep_ms(20)
print("BUSY during RST=0:", busy.value())
rst(1)
time.sleep_ms(20)
print("BUSY after RST=1:", busy.value())
print("ADC GP26 (optional VDD probe):", round(adc.read_u16() * 3.3 / 65535, 2), "V")

# 2. Software reset timing
cmd(0x12)
t_us = time.ticks_us()
while busy.value() == 0 and time.ticks_diff(time.ticks_us(), t_us) < 5000:
    pass
t_sw = wait_busy(500)
print("0x12 SWRESET time:", t_sw, "ms")
print("0x2F Status (post-0x12):", fmt_hex(read_reg(0x2F, 1)))

# 3. RAM write/read test (0x24 -> 0x27)
reset_and_clock()
cmd(0x4E, [0x00])
cmd(0x4F, [0x00, 0x00])
cmd(0x24, [0xA5, 0x5A, 0x3C, 0xC3])
cmd(0x4E, [0x00])
cmd(0x4F, [0x00, 0x00])
print("0x27 RAM test (expect [dummy, 0xa5, 0x5a, 0x3c, 0xc3]):", fmt_hex(read_reg(0x27, 5)))

# 4. Standard Solomon Systech readouts
uid = read_reg(0x2E, 10)
uid_ascii = "".join(chr(x) if 32 <= x <= 126 else "." for x in uid)
print("0x2E User ID:", fmt_hex(uid), "| ASCII:", uid_ascii)
print("0x2D OTP (11 bytes):", fmt_hex(read_reg(0x2D, 11)))
print("0x35 CRC (2 bytes):", fmt_hex(read_reg(0x35, 2)))
print("0x1B Temp (default):", fmt_hex(read_reg(0x1B, 2)))

# 5. Internal temp sensor readout (0x18 = 0x80, 0x22 = 0xB1)
hw_reset()
cmd(0x12)
wait_busy(500)
cmd(0x18, [0x80])
cmd(0x22, [0xB1])
cmd(0x20)
t_b1 = wait_busy(2000)
print("0x1B Temp (after 0x18=0x80, 0x22=0xB1,", t_b1, "ms):", fmt_hex(read_reg(0x1B, 2)))

# 6. Analog enable + HV Ready and VCI check (0x22 = 0xC0, 0x14, 0x15)
hw_reset()
cmd(0x12)
wait_busy(500)
cmd(0x22, [0xC0])
cmd(0x20)
wait_busy(1000)
cmd(0x14, [0x00])
t_hv = wait_busy(2000)
cmd(0x15, [0x04])
wait_busy(1000)
st = read_reg(0x2F, 1)[0]
print("0x2F Status (after 0x14 HV / 0x15 VCI, HV time", t_hv, "ms):", hex(st))
print("0x2D OTP (with Analog ON):", fmt_hex(read_reg(0x2D, 11)))

# 7. Full 0x00..0xFF register scan (PULL_UP vs PULL_DOWN)
print("Scanning 0x00..0xFF (active SDA responses only)...")
skip = {0x07, 0x10, 0x12, 0x14, 0x15, 0x20, 0x22, 0x36, 0x37, 0x38}
for r in range(256):
    if r in skip:
        continue
    reset_and_clock()
    pu = read_reg(r, 4, Pin.PULL_UP)
    reset_and_clock()
    pd = read_reg(r, 4, Pin.PULL_DOWN)
    if pu == pd:
        print(hex(r), "->", fmt_hex(pu))

print("Scan complete.")