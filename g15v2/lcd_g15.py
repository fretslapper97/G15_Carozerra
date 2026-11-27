import hid
from g15v2.frame_adapter import LCD_W, LCD_H

VENDOR_ID = 0x046D
PRODUCT_ID = 0xC227
LCD_REPORT_ID = 0x03
REPORT_LEN = 992


def mono_buffer_to_g15_report(mono_buf: bytes) -> bytes:
    """Pack a 160x43 (6,880-byte) lit/unlit buffer into a 992-byte G15 v2 HID report."""
    if len(mono_buf) != LCD_W * LCD_H:
        raise ValueError(f"Expected {LCD_W * LCD_H} bytes, got {len(mono_buf)}")

    payload = bytearray(REPORT_LEN - 1)
    out_idx = 0
    for stripe in range(6):
        y_base = stripe * 8
        for x in range(LCD_W):
            byte_val = 0
            for bit in range(8):
                y = y_base + bit
                if y < LCD_H and mono_buf[y * LCD_W + x]:
                    byte_val |= (1 << bit)
            if out_idx < len(payload):
                payload[out_idx] = byte_val
                out_idx += 1

    return bytes([LCD_REPORT_ID]) + bytes(payload)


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
