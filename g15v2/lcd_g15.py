import hid
from g15v2.frame_adapter import LCD_W, LCD_H

try:
    import numpy as np
    HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False

VENDOR_ID = 0x046D
PRODUCT_ID = 0xC227
LCD_REPORT_ID = 0x03
REPORT_LEN = 992
HEADER_SIZE = 32

# Button bitmasks
BTN_L1 = 0x02
BTN_L2 = 0x04
BTN_L3 = 0x08
BTN_L4 = 0x10
BTN_LIGHT = 0x80

# Precompute byte offsets and bit masks for fast numpy packing
if HAS_NUMPY:
    _YY, _XX = np.mgrid[0:LCD_H, 0:LCD_W]
    # Offsets into framebuffer (not including HEADER_SIZE, since fb starts at 0)
    _BYTE_OFFSETS = ((_YY // 8) * LCD_W + _XX).ravel()
    _BIT_MASKS = (1 << (_YY % 8)).astype(np.uint8).ravel()


def mono_buffer_to_g15_report(mono_buf: bytes) -> bytes:
    """Pack a 160x43 (6,880-byte) lit/unlit buffer into a 992-byte G15 v2 HID report.
    
    Uses numpy if available for ~10x faster packing at high FPS; falls back to pure Python.
    
    Report format:
    - Byte 0: Report ID (0x03)
    - Bytes 1-32: Header (all zeros)
    - Bytes 33-991: Framebuffer (vertically packed, 8 pixels per byte)
    
    Pixel packing: Each byte contains 8 vertical pixels (LSB = top pixel).
    For pixel at (x,y): report[32 + (y//8)*160 + x] |= 1 << (y%8)
    """
    if len(mono_buf) != LCD_W * LCD_H:
        raise ValueError(f"Expected {LCD_W * LCD_H} bytes, got {len(mono_buf)}")

    if HAS_NUMPY:
        return _mono_buffer_to_g15_report_fast(mono_buf)
    else:
        return _mono_buffer_to_g15_report_python(mono_buf)


def _mono_buffer_to_g15_report_fast(mono_buf: bytes) -> bytes:
    """Fast numpy-based packing (~10x faster than pure Python)."""
    lit = np.frombuffer(mono_buf, dtype=np.uint8) != 0
    fb = np.zeros(REPORT_LEN - HEADER_SIZE, dtype=np.uint8)
    np.bitwise_or.at(fb, _BYTE_OFFSETS[lit], _BIT_MASKS[lit])

    out = bytearray(REPORT_LEN)
    out[0] = LCD_REPORT_ID
    out[HEADER_SIZE:] = fb.tobytes()
    return bytes(out)


def _mono_buffer_to_g15_report_python(mono_buf: bytes) -> bytes:
    """Pure Python fallback for systems without numpy."""
    report = bytearray(REPORT_LEN)
    report[0] = LCD_REPORT_ID
    # Bytes 1-32 are header (keep as zeros)
    
    # Pack pixels into framebuffer (bytes 33+)
    for y in range(LCD_H):
        for x in range(LCD_W):
            if mono_buf[y * LCD_W + x]:
                byte_idx = HEADER_SIZE + (y // 8) * LCD_W + x
                bit_pos = y % 8
                report[byte_idx] |= (1 << bit_pos)

    return bytes(report)


class G15Lcd:
    def __init__(self):
        self.dev = None

    def open(self):
        # Find the vendor-specific (0xff00) display interface, never the keyboard (0x0001)
        candidates = [
            d for d in hid.enumerate(VENDOR_ID, PRODUCT_ID)
            if d.get("usage_page") == 0xff00 and d.get("usage") == 0
        ]
        if not candidates:
            raise RuntimeError(
                "G15 v2 LCD display interface (046d:c227, usage_page 0xff00) not found. "
                "Close Logitech Gaming Software or G HUB if running."
            )
        self.dev = hid.device()
        self.dev.open_path(candidates[0]["path"])
        self.dev.set_nonblocking(True)

    def send_mono_buffer(self, mono_buf: bytes) -> int:
        if self.dev is None:
            raise RuntimeError("G15Lcd is not open.")
        report = mono_buffer_to_g15_report(mono_buf)
        return self.dev.write(report)

    def read_buttons(self) -> int:
        if self.dev is None:
            return 0
        data = self.dev.read(64)
        # Button bitmasks are in data[2], not data[1]
        # Actual bits: 0x02 (L1), 0x04 (L2), 0x08 (L3), 0x10 (L4), 0x80 (backlight)
        if data and len(data) >= 3 and data[0] == 0x02:
            return data[2]
        return 0

    def close(self):
        if self.dev is not None:
            self.dev.close()
            self.dev = None


class ButtonTracker:
    """Track button press/release edges and hold state without re-triggering each loop."""
    
    def __init__(self):
        self.state = 0
        self.prev = 0

    def update(self, lcd: 'G15Lcd'):
        """Update state from latest HID report. Only changes on new data."""
        raw = lcd.read_buttons()
        if raw:
            self.prev = self.state
            self.state = raw

    def pressed(self, mask: int) -> bool:
        """True only on the rising edge (button just pressed)."""
        return bool((self.state & mask) and not (self.prev & mask))

    def released(self, mask: int) -> bool:
        """True only on the falling edge (button just released)."""
        return bool(not (self.state & mask) and (self.prev & mask))

    def held(self, mask: int) -> bool:
        """True while button is currently held."""
        return bool(self.state & mask)
