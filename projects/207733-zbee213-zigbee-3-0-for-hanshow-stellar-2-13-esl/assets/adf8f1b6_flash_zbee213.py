#!/usr/bin/env python3
"""Back up, auto-detect display variant, and flash ZBee213 firmware via RP2040 bridge v1.6."""
import argparse
import hashlib
import importlib.util
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

PROGRAMMER_REPO = "https://github.com/gerard780/hanshow-rp2040-programmer.git"
PROGRAMMER_COMMIT = "6a044d631763308db7dfca55a9e2ec87ba63513b"
REQUIRED_FILES = (
    "tools/speed/benchmark_readback.py",
    "tools/speed/flash_backend.py",
    "tools/speed/write_validation.py",
    "vendor/TLSR825xComFlasher.py",
)

FLASH_SIZE = 0x80000
APP_LIMIT = 0x2E000
FACTORY_START = 0x78000
SECTOR = 4096
JEDEC_KNOWN = ("eb6013", "681013", "856013", "c86013", "5e6013", "0b4013")

# Stock Hanshow/OEPL regions that ZBee213 uses for A/B image slots, NV_1, OTA, CFG, and NV_2.
# Strictly < 0x78000 so factory calibration/config (0x7A000..0x7FFFF) is never modified.
WIPE_RANGES = (
    (0x2E000, 0x34000),  # Custom image A/B slots (0x2E000..0x30FFF and 0x31000..0x33FFF)
    (0x34000, 0x42000),  # NV_1 (0x34000..0x3FFFF) + OTA start (0x40000..0x41FFF)
    (0x6E000, 0x78000),  # CFG_PRE_INSTALL_CODE, CFG_FACTORY_RST_CNT, NV_2, MAC, F_Cfg
)

VARIANTS = {
    "jd79656": ("ZBee213-Pro-JD79656.bin", "0x8213", "JD79656 BWR (PB7 enable, PA1 busy active-low)"),
    "ssd1680": ("ZBee213-SSD1680.bin",     "0x8214", "SSD1680 BWR (PC5+PB7 enable, PA1 busy active-high)"),
    "uc":      ("ZBee213-UC.bin",          "0x8215", "UC8151/UC8252 BWR (PC5 enable, PA1 busy active-low)"),
}


def sha256_hex(data):
    return hashlib.sha256(data).hexdigest()


def fix_ownership(path):
    if not path.exists():
        return
    uid = os.environ.get("SUDO_UID")
    gid = os.environ.get("SUDO_GID")
    if uid is not None and gid is not None and hasattr(os, "geteuid") and os.geteuid() == 0:
        u, g = int(uid), int(gid)
        try:
            targets = [path, *path.rglob("*")] if path.is_dir() else [path]
            for p in targets:
                os.chown(p, u, g)
        except OSError:
            pass


def durable_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    with tmp.open("wb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def _find_reader_file(root_dir):
    direct = root_dir / "vendor/TLSR825xComFlasher.py"
    if direct.exists():
        return direct
    matches = list(root_dir.rglob("TLSR825xComFlasher.py"))
    return matches[0] if matches else None


def _is_valid_prog_dir(cand):
    return (
        (cand / "tools/speed/benchmark_readback.py").exists()
        and (cand / "tools/speed/flash_backend.py").exists()
        and (cand / "tools/speed/write_validation.py").exists()
        and _find_reader_file(cand) is not None
    )


def _fetch_via_git(repo_dir):
    git_bin = shutil.which("git")
    if not git_bin:
        return False
    try:
        if not (repo_dir / ".git").exists():
            repo_dir.mkdir(parents=True, exist_ok=True)
            subprocess.run([git_bin, "init", "-q"], cwd=repo_dir, stdin=subprocess.DEVNULL, check=True)
            subprocess.run([git_bin, "remote", "add", "origin", PROGRAMMER_REPO], cwd=repo_dir, stdin=subprocess.DEVNULL, check=True)
        subprocess.run(
            [git_bin, "fetch", "-q", "--depth", "1", "origin", PROGRAMMER_COMMIT],
            cwd=repo_dir,
            stdin=subprocess.DEVNULL,
            check=True,
            timeout=90,
        )
        subprocess.run([git_bin, "checkout", "-q", "-f", PROGRAMMER_COMMIT], cwd=repo_dir, stdin=subprocess.DEVNULL, check=True)
        return _is_valid_prog_dir(repo_dir)
    except Exception:
        return False


def _fetch_via_https(raw_dir):
    raw_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = raw_dir / "manifest.json"
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
    base = f"https://raw.githubusercontent.com/gerard780/hanshow-rp2040-programmer/{PROGRAMMER_COMMIT}/"

    if manifest.get("commit") != PROGRAMMER_COMMIT:
        manifest = {"commit": PROGRAMMER_COMMIT, "files": {}}

    changed = False
    for rel in REQUIRED_FILES:
        dst = raw_dir / rel
        expected = manifest["files"].get(rel)
        if dst.exists() and expected:
            data = dst.read_bytes()
            if sha256_hex(data) == expected:
                continue
        print(f"Downloading {Path(rel).name}...", flush=True)
        req = urllib.request.Request(base + rel, headers={"User-Agent": "ZBee213-flasher/1"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = resp.read(2 * 1024 * 1024 + 1)
        compile(data.decode("utf-8"), rel, "exec")
        durable_write(dst, data)
        manifest["files"][rel] = sha256_hex(data)
        changed = True

    if changed or not manifest_path.exists():
        durable_write(manifest_path, (json.dumps(manifest, indent=2) + "\n").encode("utf-8"))
    return _is_valid_prog_dir(raw_dir)


def resolve_tools(cache_dir, programmer_dir=None):
    prog_root = None
    if programmer_dir is not None:
        if not _is_valid_prog_dir(programmer_dir):
            raise FileNotFoundError(f"Programmer directory invalid: {programmer_dir}")
        prog_root = programmer_dir
    else:
        for cand in (
            Path.cwd(),
            Path(__file__).resolve().parent,
            Path(__file__).resolve().parent.parent,
            Path.home() / "hanshow-rp2040-programmer",
            cache_dir / "hanshow-rp2040-programmer",
            cache_dir / "raw",
        ):
            if _is_valid_prog_dir(cand):
                prog_root = cand
                break

        if prog_root is None:
            cache_dir.mkdir(parents=True, exist_ok=True)
            git_dir = cache_dir / "hanshow-rp2040-programmer"
            raw_dir = cache_dir / "raw"
            if _fetch_via_git(git_dir):
                prog_root = git_dir
            elif _fetch_via_https(raw_dir):
                prog_root = raw_dir
            else:
                raise RuntimeError("Could not obtain hanshow-rp2040-programmer tools")
            fix_ownership(cache_dir)

    sys.path.insert(0, str(prog_root))
    sys.path.insert(0, str(prog_root / "tools/speed"))
    reader_path = _find_reader_file(prog_root)

    import benchmark_readback as bench
    import flash_backend as fb
    from write_validation import ConservativeFlash

    fb.APPLICATION_LIMIT = FACTORY_START
    orig_spi = fb.Flash.spi

    def guarded_spi(self, command, count=0):
        cmd = bytes(command)
        if cmd:
            if cmd[0] in (0x60, 0xC7):
                raise PermissionError("Chip erase (0x60/0xC7) is strictly forbidden!")
            if cmd[0] in (0x02, 0x20, 0x52, 0xD8) and len(cmd) >= 4:
                addr = int.from_bytes(cmd[1:4], "big")
                end = addr + max(0, len(cmd) - 4) if cmd[0] == 0x02 else addr + 1
                if addr >= FACTORY_START or end > FACTORY_START:
                    raise PermissionError(f"REFUSED write/erase at 0x{addr:06X} (>= 0x{FACTORY_START:06X})!")
        return orig_spi(self, cmd, count)

    fb.Flash.spi = guarded_spi

    spec = importlib.util.spec_from_file_location("zbee213_sws_reader", reader_path)
    reader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reader)
    return bench, ConservativeFlash, reader


def _tmovs_r0_set(buf):
    return {buf[i] for i in range(0, len(buf) - 1, 2) if buf[i + 1] in (0xA0, 0xA1)}


def _has_u16_le(buf, val):
    pat = struct.pack("<H", val)
    return any(buf[i : i + 2] == pat for i in range(0, len(buf) - 1, 2))


def identify_firmware_variant(fw_bytes, fw_path=None):
    """Identify which ZBee213 target a compiled .bin belongs to."""
    if b"ZBEE213_TARGET=JD79656" in fw_bytes:
        return "jd79656", "binary marker (ZBEE213_TARGET=JD79656)"
    if b"ZBEE213_TARGET=SSD1680" in fw_bytes:
        return "ssd1680", "binary marker (ZBEE213_TARGET=SSD1680)"
    if b"ZBEE213_TARGET=UC8151" in fw_bytes:
        return "uc", "binary marker (ZBEE213_TARGET=UC8151)"
    if b"\x8b\x9c\x96\x0f" in fw_bytes:
        return "ssd1680", "binary rodata (SSD1680 booster 8B 9C 96 0F)"
    if b"ZBee213" in fw_bytes:
        imms = _tmovs_r0_set(fw_bytes)
        if {0x4D, 0xF3, 0xAA, 0xA8}.issubset(imms):
            return "jd79656", "binary opcodes (JD79656 4D/F3/AA/A8)"
        if b"\x80\x00\xfa" in fw_bytes:
            return "uc", "binary rodata (UC resolution 80 00 FA)"
    if fw_path is not None:
        nm = Path(fw_path).name.lower()
        if "jd79656" in nm:
            return "jd79656", "filename"
        if "ssd" in nm:
            return "ssd1680", "filename"
        if "uc" in nm:
            return "uc", "filename"
    return "unknown", "unrecognized"


def detect_tag_variant(before):
    """Inspect mandatory 512 KiB backup to identify panel controller & compatibility."""
    if len(before) != FLASH_SIZE:
        raise RuntimeError(f"Expected {FLASH_SIZE} B dump, got {len(before)} B")

    notes = []
    if before[0x7A000:0x7A010] != b"\xff" * 16:
        ptype = before[0x7A025]
        h, w, code = struct.unpack_from("<HHH", before, 0x7A028)
        notes.append(f"0x7A000 config: type=0x{ptype:02x} {w}x{h} (code={code})")
        if (w, h) == (104, 212):
            return dict(variant="incompatible_212x104", confidence="high", source="0x7A000", notes=notes, already_zbee=False)
    if before[0x7E000:0x7E010] != b"\xff" * 16:
        w, h = struct.unpack_from("<HH", before, 0x7E012)
        notes.append(f"0x7E000 record: {w}x{h}")
        if (w, h) == (104, 212):
            return dict(variant="incompatible_212x104", confidence="high", source="0x7E000", notes=notes, already_zbee=False)

    if b"ZBee213" in before[:APP_LIMIT]:
        v, src = identify_firmware_variant(before[:APP_LIMIT])
        notes.append(f"Existing ZBee213 firmware detected ({src})")
        return dict(variant=v, confidence="high", source="existing_zbee213", notes=notes, already_zbee=True)

    has_script_ptr = b"\x00\xf4\x03\x00" in before[0x0D000:0x2E000]
    plugin = before[0x3D000:0x3E000]
    plugin_active = plugin[:64] not in (b"\xff" * 64, b"\x00" * 64)
    if has_script_ptr or plugin_active:
        imms = _tmovs_r0_set(plugin)
        jd_hits = imms & {0x4D, 0xF3, 0xE3, 0xF8, 0xB3, 0xB4, 0xAA, 0xA8, 0xE9, 0xB6}
        ssd_hits = imms & {0x44, 0x45, 0x4E, 0x4F, 0x24, 0x26, 0x22, 0xF9}
        uc_hits = imms & {0x61, 0x80, 0xFA, 0x50, 0x77, 0x10, 0x13, 0x12}
        has_pb7 = _has_u16_le(plugin, 0x0180)
        has_pc5 = _has_u16_le(plugin, 0x0220)
        notes.append(
            f"0x3D000 plugin: JD={len(jd_hits)}/10 SSD={len(ssd_hits)}/8 UC={len(uc_hits)}/8 PB7={has_pb7} PC5={has_pc5}"
        )
        if len(jd_hits) >= 4:
            return dict(variant="jd79656", confidence="high", source="0x3D000_plugin", notes=notes, already_zbee=False)
        if len(ssd_hits) >= 5:
            return dict(variant="ssd1680", confidence="high", source="0x3D000_plugin", notes=notes, already_zbee=False)
        if len(uc_hits) >= 5:
            return dict(variant="uc", confidence="high", source="0x3D000_plugin", notes=notes, already_zbee=False)

    app = before[:0x40000]
    if any(p in app for p in (b"\x01\xf9\x00", b"\x44\x00\x0f", b"\x45\xf9\x00", b"\x8b\x9c\x96\x0f")):
        notes.append("Found SSD1680 250x122 raw command signature in 0x00000..0x3FFFF")
        return dict(variant="ssd1680", confidence="high", source="raw_signature", notes=notes, already_zbee=False)
    if any(p in app for p in (b"\x61\x80\x00\xfa", b"\x61\x7a\x00\xfa")):
        notes.append("Found UC 250x122 raw resolution signature in 0x00000..0x3FFFF")
        return dict(variant="uc", confidence="high", source="raw_signature", notes=notes, already_zbee=False)

    for base in range(0, len(app) - 0x160, 0x40):
        win = app[base : base + 0x160]
        imms = _tmovs_r0_set(win)
        if len(imms & {0x4D, 0xF3, 0xAA, 0xA8, 0xB3, 0xB4}) >= 4:
            notes.append(f"Heuristic JD79656 opcode window at 0x{base:05x}")
            return dict(variant="jd79656", confidence="medium", source="opcode_window", notes=notes, already_zbee=False)
        if len(imms & {0x44, 0x45, 0x4E, 0x4F, 0x24, 0x26, 0x22, 0xF9}) >= 6 and (imms & {0x24, 0x26}) and (imms & {0x44, 0x45}):
            notes.append(f"Heuristic SSD1680 opcode window at 0x{base:05x}")
            return dict(variant="ssd1680", confidence="medium", source="opcode_window", notes=notes, already_zbee=False)
        if len(imms & {0x61, 0x80, 0xFA, 0x50, 0x10, 0x13, 0x12}) >= 6:
            notes.append(f"Heuristic UC opcode window at 0x{base:05x}")
            return dict(variant="uc", confidence="medium", source="opcode_window", notes=notes, already_zbee=False)

    notes.append("No decisive EPD signature found in dump")
    return dict(variant="unknown", confidence="low", source="none", notes=notes, already_zbee=False)


def find_sws_port_and_device(explicit_port=None, bridge_serial=None):
    import serial.tools.list_ports
    import usb.backend.libusb1
    import usb.core

    try:
        import libusb_package
        backend = usb.backend.libusb1.get_backend(find_library=libusb_package.find_library)
    except ImportError:
        backend = usb.backend.libusb1.get_backend()
    if backend is None:
        raise RuntimeError("No libusb backend found (install pyusb and libusb-package)")

    ports = [p for p in serial.tools.list_ports.comports() if (p.vid, p.pid) == (0xCAFE, 0x4012)]
    if bridge_serial:
        ports = [p for p in ports if p.serial_number == bridge_serial]

    if explicit_port:
        resolved = str(Path(explicit_port).resolve())
        matches = [p for p in ports if str(Path(p.device).resolve()) == resolved]
        if len(matches) != 1:
            raise RuntimeError(f"Expected 1 RP2040-Zero bridge for {explicit_port}, found {len(matches)}")
        sws_port = matches[0]
    else:
        sws_matches = [
            p for p in ports
            if re.search(r"SWS|MI_00|if00|:1\.0(?:\b|$)",
                         " ".join(str(getattr(p, f, "") or "") for f in ("interface", "hwid", "description")), re.I)
        ]
        if len(sws_matches) != 1:
            raise RuntimeError("Cannot auto-select SWS port (pass -p /dev/ttyACM0 or COMx)")
        sws_port = sws_matches[0]

    devs = [
        d for d in usb.core.find(find_all=True, idVendor=0xCAFE, idProduct=0x4012, backend=backend)
        if d.serial_number == sws_port.serial_number
    ]
    if len(devs) != 1:
        raise RuntimeError(f"USB device for bridge serial {sws_port.serial_number} not found (use sudo or udev rule on Linux)")
    return sws_port.device, sws_port.serial_number, devs[0]


def raw_mspi_cmd(reader, port, cmd_bytes):
    reader.rd_sws_wr_addr_usbcom(port, 0x0D, bytearray([0x00]))
    reader.rd_sws_fifo_wr_usbcom(port, 0x0C, bytearray(cmd_bytes))
    reader.rd_sws_wr_addr_usbcom(port, 0x0D, bytearray([0x01]))


def make_flash213_class(base_cls):
    class Flash213(base_cls):
        def __init__(self, reader, port, usb_dev, allow_writes=False):
            super().__init__(reader, port, usb_dev, allow_writes=allow_writes)
            self._zbee_reader = reader
            self._zbee_port = port

        def wake_213(self):
            raw_mspi_cmd(self._zbee_reader, self._zbee_port, (0xAB,))

        def unlock_213(self):
            if not self.allow_writes:
                raise PermissionError("Flash writes disabled")
            self.wake_213()
            time.sleep(0.005)
            st = self.status()
            if st not in (0x00, 0x2C, 0x3800, 0x382C):
                print(f"WARNING: clearing non-standard flash protection 0x{st:04x}", flush=True)
            if st & 0x40FC:
                for cmd in ([0x01, 0x00, 0x00], [0x01, 0x00], [0x31, 0x00]):
                    self.spi([0x06])
                    try:
                        self.spi(cmd)
                    except ValueError:
                        raw_mspi_cmd(self._zbee_reader, self._zbee_port, cmd)
                    self.ready()
                    if not (self.status() & 0x40FC):
                        break
            after = self.status()
            if after & 0x40FC:
                raise RuntimeError(f"Failed to clear flash protection: status=0x{after:04x}")
            self.protection = ((after & 0x3800) | 0x2C) if (st & 0x7C) else (after & 0x3800)
            self.unlocked = True
            return st, after
    return Flash213


def sws_write_reg(reader, port, addr, data):
    fn = getattr(reader, "rd_sws_wr_addr_usbcom", None) or getattr(reader, "sws_wr_addr_usbcom", None)
    if fn is not None:
        return fn(port, addr, data)
    return reader.rd_wr_usbcom_blk(port, reader.sws_wr_addr(addr, data))


def activate_and_halt(reader, bench, port, usb_dev, tact_ms):
    for attempt in range(1, 3):
        port.dtr = True
        print(f"Activating SWire ({tact_ms} ms, attempt {attempt}/2)...")
        reader.activate(port, tact_ms)
        port.dtr = False
        if reader.set_sws_auto_speed(port):
            break
        if attempt == 2:
            raise RuntimeError(
                "SWS calibration failed (check GP0/GP1/GP2 wiring, remove battery, "
                "try -b 460800 or tap RST to GND during Activate)"
            )

    sws_write_reg(reader, port, 0x0602, [0x05])
    uart_halt = bytes(reader.sws_read_data(port, 0x0602, 1))
    if uart_halt != b"\x05":
        raise RuntimeError(
            f"CPU halt did not verify over UART-SWS: 0x0602=0x{uart_halt.hex() or 'empty'} "
            "(check GP2 -> NRST or tap RST to GND during Activate)"
        )

    pio_halt = bench.block_read(reader, port, usb_dev, 0x602, 1)
    if pio_halt != b"\x05":
        if reader.set_sws_speed(port, 24000000):
            sws_write_reg(reader, port, 0x0602, [0x05])
            pio_halt = bench.block_read(reader, port, usb_dev, 0x602, 1)
        if pio_halt != b"\x05":
            raise RuntimeError(
                f"CPU halt PIO mismatch (uart=0x05, pio=0x{pio_halt.hex() or 'empty'}; try -b 460800)"
            )


def snapshot_512k(flash, out_path):
    data = bytearray()
    with out_path.open("xb") as f:
        for off in range(0, FLASH_SIZE, SECTOR):
            sec = flash.read_sector(off)
            if len(sec) != SECTOR:
                raise RuntimeError(f"Short read at 0x{off:05x}")
            f.write(sec)
            data.extend(sec)
            if ((off // SECTOR) + 1) % 16 == 0:
                print(f"  Read {len(data) // 1024}/512 KiB...", flush=True)
        f.flush()
        os.fsync(f.fileno())
    return bytes(data)


def validate_binary(fw_path, allow_non_zbee=False):
    raw = fw_path.read_bytes()
    if len(raw) < 0x28 or raw[8:12] != b"KNLT" or struct.unpack_from("<I", raw, 24)[0] != len(raw):
        raise SystemExit(f"Invalid Telink KNLT firmware binary: {fw_path}")
    if len(raw) > APP_LIMIT:
        raise SystemExit(f"Firmware too large ({len(raw)} B > {APP_LIMIT} B 0x2E000 limit)")
    if not allow_non_zbee and b"ZBee213" not in raw:
        raise SystemExit("Binary missing 'ZBee213' signature (pass --allow-non-zbee to override)")
    return raw


def build_plan(before, firmware, wipe_nv=True, preserve_rf_cal=True):
    padded = firmware + b"\xff" * (-len(firmware) % SECTOR)
    buf = bytearray(before)
    buf[: len(padded)] = padded
    if wipe_nv:
        for start, end in WIPE_RANGES:
            if end > FACTORY_START:
                raise RuntimeError("Wipe range crosses 0x78000 factory boundary")
            buf[start:end] = b"\xff" * (end - start)
    if preserve_rf_cal and (wipe_nv or before[0x77000] == 0xFF):
        cal = before[0x7F000]
        if 0x20 <= cal <= 0xCF:
            buf[0x77000] = cal
    expected = bytes(buf)
    if expected[FACTORY_START:] != before[FACTORY_START:]:
        raise RuntimeError("Factory area (>= 0x78000) would be modified!")
    sectors = list(range(SECTOR, FACTORY_START, SECTOR)) + [0]
    order = [off for off in sectors if before[off : off + SECTOR] != expected[off : off + SECTOR]]
    return padded, expected, order


def print_detection(det):
    print("=== Auto-Detection Summary ===")
    for n in det["notes"]:
        print(f"  * {n}")
    v = det["variant"]
    if v in VARIANTS:
        fname, img_t, desc = VARIANTS[v]
        if det["confidence"] == "high":
            print(f"  => CONFIRMED controller : {v.upper()} (via {det['source']})")
            print(f"  => Recommended binary   : {fname} (IMAGE_TYPE {img_t} - {desc})")
        else:
            print(f"  => PROBABLE controller  : {v.upper()} (heuristic via {det['source']} — NOT confirmed)")
            print(f"  => Candidate binary     : {fname} (IMAGE_TYPE {img_t} - {desc})")
            print("  => NOTE: Verify hardware PCB/display revision manually; heuristic matches are not guaranteed.")
    elif v == "incompatible_212x104":
        print("  => CONFIRMED 212x104 PANEL (Stellar-MFN@)! NOT compatible with 250x122 ZBee213!")
    else:
        print("  => UNKNOWN controller from dump. Verify PCB revision manually before selecting binary.")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("firmware", nargs="?", type=Path, help="Path to ZBee213-*.bin")
    ap.add_argument("-p", "--port", help="RP2040-Zero SWS serial port (if00, auto-detected if omitted)")
    ap.add_argument("--bridge-serial", help="Specific RP2040 bridge serial number")
    ap.add_argument("-b", "--baud", type=int, default=921600, choices=(460800, 921600, 1500000, 2000000))
    ap.add_argument("-t", "--tact", type=int, default=5000, help="SWire activation window in ms")
    ap.add_argument("--apply", action="store_true", help="Write firmware to flash (without --apply, backup & detect only)")
    ap.add_argument("--no-wipe-nv", action="store_true", help="Preserve custom image & Zigbee NV (for ZBee213 upgrades)")
    ap.add_argument("--no-rf-cal", action="store_true", help="Do not copy 0x7F000 crystal cap byte to 0x77000")
    ap.add_argument("--allow-non-zbee", action="store_true", help="Allow restoring stock/non-ZBee213 binary <= 184 KiB")
    ap.add_argument("--force", action="store_true", help="Flash even if detected tag variant does not match binary")
    ap.add_argument("--no-relock", action="store_true", help="Do not restore SR1 0x2C block protection after write")
    ap.add_argument("--run", action="store_true", help="Reset CPU after verified write")
    ap.add_argument("--analyze-file", type=Path, help="Offline mode: detect variant from an existing 512 KiB .bin dump")
    ap.add_argument("--programmer-dir", type=Path, help="Local hanshow-rp2040-programmer directory")
    ap.add_argument("--cache", type=Path, default=Path("zbee213-cache"))
    ap.add_argument("--output", type=Path, help="Backup directory")
    args = ap.parse_args()

    if args.analyze_file:
        raw_dump = args.analyze_file.read_bytes()
        det = detect_tag_variant(raw_dump)
        print_detection(det)
        if args.firmware:
            fw = validate_binary(args.firmware, args.allow_non_zbee)
            fv, fsrc = identify_firmware_variant(fw, args.firmware)
            print(f"Selected binary variant: {fv.upper()} ({fsrc})")
            if det["variant"] in VARIANTS and fv != "unknown" and fv != det["variant"]:
                print("MISMATCH: Selected binary does NOT match this dump!")
                return 2
        return 0

    if args.apply and not args.firmware:
        ap.error("--apply requires a firmware .bin path")

    firmware = None
    fw_variant = "unknown"
    if args.firmware:
        firmware = validate_binary(args.firmware, args.allow_non_zbee)
        fw_variant, fw_src = identify_firmware_variant(firmware, args.firmware)
        print(f"Firmware: {args.firmware.name} ({len(firmware)} B, variant={fw_variant.upper()} via {fw_src})")

    import serial
    bench, ConservativeFlash, reader = resolve_tools(args.cache, args.programmer_dir)
    port_dev, bridge_sn, usb_dev = find_sws_port_and_device(args.port, args.bridge_serial)
    info = bench.bridge_status(usb_dev)
    print(f"Bridge serial={bridge_sn} version={info['version']} port={port_dev}")
    bench.select_825x_width(usb_dev)

    out_dir = args.output or Path("zbee213-backup-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"))

    Flash213 = make_flash213_class(ConservativeFlash)
    conn = serial.Serial(port=None, baudrate=args.baud, timeout=0.1, write_timeout=3, exclusive=True)
    conn.dtr, conn.rts = False, False
    conn.port = port_dev

    with conn as port:
        flash = Flash213(reader, port, usb_dev, allow_writes=args.apply)
        activate_and_halt(reader, bench, port, usb_dev, args.tact)

        chip_id = bytes(reader.sws_read_data(port, 0x7D, 3)).hex()
        if chip_id != "026255":
            raise RuntimeError(f"Unexpected Telink chip ID: {chip_id} (expected 026255)")

        flash.wake_213()
        time.sleep(0.005)
        jedec = flash.spi([0x9F], 3).hex()
        uid = flash.spi([0x4B, 0, 0, 0, 0], 16)
        if uid in (bytes(16), b"\xff" * 16) or uid != flash.spi([0x4B, 0, 0, 0, 0], 16):
            raise RuntimeError("Flash UID read unstable")
        st_now = flash.status()
        print(f"Chip={chip_id} JEDEC={jedec} ({'known' if jedec in JEDEC_KNOWN else 'unlisted'}) status=0x{st_now:04x}")

        out_dir.mkdir(parents=True, exist_ok=False)
        try:
            print("Taking mandatory 512 KiB backup #1...")
            before1 = snapshot_512k(flash, out_dir / "before-1.bin")
            print("Verifying 512 KiB backup #2...")
            before2 = snapshot_512k(flash, out_dir / "before-2.bin")
            if before1 != before2:
                raise RuntimeError("Backup #1 and #2 differ! Aborting without writing.")
            print(f"Verified 512 KiB backup saved to {out_dir}/before-1.bin (SHA-256={sha256_hex(before1)})")

            det = detect_tag_variant(before1)
            print_detection(det)
            (out_dir / "identity.json").write_text(
                json.dumps(dict(chip_id=chip_id, jedec=jedec, uid=uid.hex(), status=hex(st_now),
                                backup_sha256=sha256_hex(before1), detection=det), indent=2) + "\n"
            )

            if det["variant"] == "incompatible_212x104" and not args.force:
                raise RuntimeError("Refusing to flash 250x122 firmware onto a 212x104 panel!")

            if args.apply and det["variant"] in VARIANTS and fw_variant != "unknown" and fw_variant != det["variant"]:
                rec_name = VARIANTS[det["variant"]][0]
                if det["confidence"] == "high" and not args.force:
                    raise RuntimeError(
                        f"VARIANT MISMATCH: Tag detected as {det['variant'].upper()} (use {rec_name}), "
                        f"but you passed {args.firmware.name} ({fw_variant.upper()}). Pass --force to override."
                    )
                if det["confidence"] != "high":
                    print(
                        f"WARNING: Heuristic suggested {det['variant'].upper()} ({det['confidence']} confidence); "
                        f"proceeding with {args.firmware.name} ({fw_variant.upper()})."
                    )

            if not args.apply:
                print("Backup-only mode complete (no flash writes performed). Re-run with --apply to flash.")
                return 0

            if det["already_zbee"] and not args.no_wipe_nv:
                print("Note: Tag already runs ZBee213; clearing NV as requested (use --no-wipe-nv next time to keep Zigbee pairing).")

            wipe_nv = not args.no_wipe_nv
            _, expected, order = build_plan(
                before1, firmware, wipe_nv=wipe_nv, preserve_rf_cal=not args.no_rf_cal
            )
            if wipe_nv and not args.no_rf_cal and expected[0x77000] != 0xFF:
                print(f"Preserving crystal RF calibration byte: 0x{expected[0x77000]:02x} (0x7F000 -> 0x77000)")
            print(f"Write plan: {len(order)} sectors to update (wipe_nv={wipe_nv}, protected >= 0x{FACTORY_START:05x})")

            if order:
                if port.baudrate > 921600:
                    usb_dev.ctrl_transfer(0x40, 0x12, 0, 0, b"", timeout=2000)
                    time.sleep(0.06)
                    port.reset_input_buffer()
                    reader.rd_wr_usbcom_blk(port, reader.sws_code_end())
                    port.baudrate = 921600
                    if not reader.set_sws_auto_speed(port):
                        reader.set_sws_speed(port, 24000000)

                st_before, st_unlocked = flash.unlock_213()
                print(f"Flash status unlocked: 0x{st_before:04x} -> 0x{st_unlocked:04x}")
                if args.no_relock:
                    flash.protection = None

                touched = []
                try:
                    for idx, off in enumerate(order, 1):
                        if bench.block_read(reader, port, usb_dev, 0x602, 1) != b"\x05":
                            raise RuntimeError("CPU exited halt mid-write")
                        touched.append(off)
                        flash.rewrite_sector(off, expected[off : off + SECTOR], expected_before=before1[off : off + SECTOR])
                        print(f"  [{idx}/{len(order)}] 0x{off:05x} OK", flush=True)

                    print("Verifying full 512 KiB post-write readback...")
                    after = snapshot_512k(flash, out_dir / "after.bin")
                    if after != expected:
                        raise RuntimeError("Post-write 512 KiB verification mismatch!")
                    if after[FACTORY_START:] != before1[FACTORY_START:]:
                        raise RuntimeError("Factory region >= 0x78000 changed! Rolling back!")
                    print(f"Verified OK! Full flash matches expected image (SHA-256={sha256_hex(after)})")
                except BaseException as err:
                    print(f"ERROR during write/verify ({err}); rolling back touched sectors from before-1.bin...", flush=True)
                    rb_order = sorted(set(touched) - {0}) + ([0] if 0 in touched else [])
                    for off in rb_order:
                        flash.rewrite_sector(off, before1[off : off + SECTOR], flash.read_sector(off))
                    for off in rb_order:
                        if flash.read_sector(off) != before1[off : off + SECTOR]:
                            raise RuntimeError(f"Rollback verification failed at 0x{off:05x}!")
                    print("Rollback verified OK.")
                    raise
                finally:
                    if flash.protection is not None:
                        flash.restore_protection()
                        print(f"Protection restored: 0x{flash.status():04x}")
            else:
                print("All target sectors already match expected bytes.")

            if args.run:
                usb_dev.ctrl_transfer(0x40, 0x12, 0, 0, b"", timeout=2000)
                time.sleep(0.06)
                port.reset_input_buffer()
                reader.rd_wr_usbcom_blk(port, reader.sws_code_end())
                flash.checked(0x0D, [1])
                flash.checked(0xB3, [0])
                flash.checked(0x6F, [0x20])
                print("CPU soft-reset sent. Disconnect SWS/VCC and power tag via battery.")
            else:
                print("Done! Disconnect SWS/VCC and insert a 3.0 V battery.")
        finally:
            fix_ownership(out_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())